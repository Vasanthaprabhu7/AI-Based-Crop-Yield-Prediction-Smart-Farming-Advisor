"""Farm profile and agricultural field CRUD endpoints with strict ownership authorization."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.authentication.security import get_current_user
from backend.app.database.session import get_db
from backend.app.models.db_models import FarmProfile, Field, User
from backend.app.schemas.pydantic_schemas import FarmCreateRequest, FieldCreateRequest

router = APIRouter(prefix="/api/v1/farms", tags=["Farms & Fields"])


def _serialize_field(f: Field) -> dict:
    return {
        "id": f.id,
        "farm_id": f.farm_id,
        "field_name": f.field_name,
        "location_label": f.location_label,
        "district": f.district,
        "state": f.state,
        "latitude": f.latitude,
        "longitude": f.longitude,
        "land_area_hectares": f.land_area_hectares,
        "soil_type": f.soil_type,
        "soil_ph": f.soil_ph,
        "nitrogen": f.nitrogen,
        "phosphorus": f.phosphorus,
        "potassium": f.potassium,
        "organic_carbon": f.organic_carbon,
        "irrigation_type": f.irrigation_type,
        "crop_history": f.crop_history,
    }


def _serialize_farm(farm: FarmProfile) -> dict:
    return {
        "id": farm.id,
        "owner_id": farm.owner_id,
        "farm_name": farm.farm_name,
        "state": farm.state,
        "district": farm.district,
        "latitude": farm.latitude,
        "longitude": farm.longitude,
        "fields": [_serialize_field(f) for f in farm.fields],
    }


@router.get("/")
def list_farms(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> list[dict]:
    query = db.query(FarmProfile)
    if current_user.role == "farmer":
        query = query.filter(FarmProfile.owner_id == current_user.id)
    farms = query.order_by(FarmProfile.id.desc()).all()
    return [_serialize_farm(f) for f in farms]


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_farm(payload: FarmCreateRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    farm = FarmProfile(
        owner_id=current_user.id,
        farm_name=payload.farm_name.strip(),
        state=payload.state.strip(),
        district=payload.district.strip(),
        latitude=payload.latitude,
        longitude=payload.longitude,
    )
    db.add(farm)
    db.commit()
    db.refresh(farm)
    return _serialize_farm(farm)


@router.post("/{farm_id}/fields", status_code=status.HTTP_201_CREATED)
def create_field(
    farm_id: int,
    payload: FieldCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    farm = db.query(FarmProfile).filter(FarmProfile.id == farm_id).first()
    if not farm:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Farm profile not found.")
    if farm.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to modify this farm.")

    field = Field(
        farm_id=farm.id,
        field_name=payload.field_name.strip(),
        location_label=payload.location_label.strip(),
        district=payload.district.strip(),
        state=payload.state.strip(),
        latitude=payload.latitude,
        longitude=payload.longitude,
        land_area_hectares=payload.land_area_hectares,
        soil_type=payload.soil_type.strip(),
        soil_ph=payload.soil_ph,
        nitrogen=payload.nitrogen,
        phosphorus=payload.phosphorus,
        potassium=payload.potassium,
        organic_carbon=payload.organic_carbon,
        irrigation_type=payload.irrigation_type.strip(),
        crop_history=payload.crop_history.strip(),
    )
    db.add(field)
    db.commit()
    db.refresh(field)
    return _serialize_field(field)


@router.delete("/fields/{field_id}")
def delete_field(field_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    field = db.query(Field).filter(Field.id == field_id).first()
    if not field:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Field not found.")
    if field.farm.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this field.")
    db.delete(field)
    db.commit()
    return {"status": "deleted", "field_id": field_id}
