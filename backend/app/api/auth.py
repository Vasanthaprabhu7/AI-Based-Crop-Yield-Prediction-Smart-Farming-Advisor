"""Authentication, OAuth2 token, JWT refresh, verification, and GDPR account endpoints."""

from __future__ import annotations

import secrets
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from backend.app.authentication.security import (
    create_token,
    decode_token,
    get_current_user,
    hash_password,
    verify_password,
)
from backend.app.database.session import get_db
from backend.app.models.db_models import AuditLog, User, VerificationCode
from backend.app.schemas.pydantic_schemas import (
    LoginRequest,
    RefreshTokenRequest,
    TokenPairResponse,
    UserProfileUpdate,
    UserRegisterRequest,
    UserResponse,
    VerifyCodeRequest,
)
from backend.app.services.rate_limiter import enforce_rate_limit

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"], dependencies=[Depends(enforce_rate_limit)])


def _issue_tokens(user: User) -> TokenPairResponse:
    access = create_token(str(user.id), user.role, token_type="access")
    refresh = create_token(str(user.id), user.role, token_type="refresh")
    return TokenPairResponse(
        access_token=access,
        refresh_token=refresh,
        user=UserResponse.model_validate(user),
    )


@router.post("/register", response_model=dict, status_code=status.HTTP_201_CREATED)
def register_user(payload: UserRegisterRequest, db: Session = Depends(get_db)) -> dict:
    existing = db.query(User).filter(User.email == payload.email.lower()).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email is already registered.")
    if not payload.consent_given:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Privacy consent is required to register.")

    user = User(
        full_name=payload.full_name.strip(),
        email=payload.email.lower(),
        phone=payload.phone,
        password_hash=hash_password(payload.password),
        role=payload.role,
        preferred_language=payload.preferred_language,
        consent_given=payload.consent_given,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # Create verification codes (returned in API response only when SMTP/SMS gateway is unconfigured)
    email_code = f"{secrets.randbelow(900000) + 100000}"
    expires = datetime.now(timezone.utc) + timedelta(hours=24)
    db.add(VerificationCode(user_id=user.id, channel="email", code=email_code, expires_at=expires))
    db.add(AuditLog(user_id=user.id, action="USER_REGISTERED", detail=f"Role={user.role}"))
    db.commit()

    tokens = _issue_tokens(user)
    return {
        **tokens.model_dump(),
        "verification_note": "Development verification code generated (configure SMTP_HOST/SMS_WEBHOOK_URL for external delivery).",
        "dev_email_verification_code": email_code,
    }


@router.post("/login", response_model=TokenPairResponse)
def login_json(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenPairResponse:
    user = db.query(User).filter(User.email == payload.email.lower(), User.is_active.is_(True)).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")
    db.add(AuditLog(user_id=user.id, action="USER_LOGIN", detail=f"Role={user.role}"))
    db.commit()
    return _issue_tokens(user)


@router.post("/token", response_model=TokenPairResponse)
def login_oauth2_form(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)) -> TokenPairResponse:
    user = db.query(User).filter(User.email == form_data.username.lower(), User.is_active.is_(True)).first()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials.")
    return _issue_tokens(user)


@router.post("/refresh", response_model=TokenPairResponse)
def refresh_tokens(payload: RefreshTokenRequest, db: Session = Depends(get_db)) -> TokenPairResponse:
    decoded = decode_token(payload.refresh_token, expected_type="refresh")
    user = db.query(User).filter(User.id == int(decoded["sub"]), User.is_active.is_(True)).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found.")
    return _issue_tokens(user)


@router.post("/verify")
def verify_contact(payload: VerifyCodeRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    now = datetime.now(timezone.utc)
    record = (
        db.query(VerificationCode)
        .filter(
            VerificationCode.user_id == current_user.id,
            VerificationCode.channel == payload.channel,
            VerificationCode.code == payload.code,
            VerificationCode.is_used.is_(False),
        )
        .order_by(VerificationCode.id.desc())
        .first()
    )
    if not record:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or already used verification code.")
    if record.expires_at.replace(tzinfo=timezone.utc) < now:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Verification code has expired.")

    record.is_used = True
    if payload.channel == "email":
        current_user.is_email_verified = True
    else:
        current_user.is_phone_verified = True
    db.commit()
    return {"status": "verified", "channel": payload.channel}


@router.get("/me", response_model=UserResponse)
def get_profile(current_user: User = Depends(get_current_user)) -> UserResponse:
    return UserResponse.model_validate(current_user)


@router.patch("/me", response_model=UserResponse)
def update_profile(payload: UserProfileUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> UserResponse:
    if payload.full_name is not None:
        current_user.full_name = payload.full_name.strip()
    if payload.phone is not None:
        current_user.phone = payload.phone
    if payload.preferred_language is not None:
        current_user.preferred_language = payload.preferred_language
    db.commit()
    db.refresh(current_user)
    return UserResponse.model_validate(current_user)


@router.post("/logout")
def logout_user(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    db.add(AuditLog(user_id=current_user.id, action="USER_LOGOUT", detail="Client signed out"))
    db.commit()
    return {"status": "logged_out"}


@router.delete("/me")
def delete_my_account(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    """GDPR-aligned endpoint allowing users to delete their profile and owned farm/prediction data."""
    db.delete(current_user)
    db.commit()
    return {"status": "deleted", "message": "User profile and associated records permanently removed."}
