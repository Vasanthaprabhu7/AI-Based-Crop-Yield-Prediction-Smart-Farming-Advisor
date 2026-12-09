"""Redis caching and Celery background task wiring with graceful local fallbacks."""

from __future__ import annotations

import json
import time
from typing import Any

from backend.app.config import CELERY_BROKER_URL, CELERY_RESULT_BACKEND, REDIS_URL

_LOCAL_CACHE: dict[str, tuple[float, str]] = {}


def _get_redis_client():
    if not REDIS_URL:
        return None
    try:
        import redis

        client = redis.Redis.from_url(REDIS_URL, socket_connect_timeout=1.5, decode_responses=True)
        client.ping()
        return client
    except Exception:
        return None


def cache_get(key: str) -> Any | None:
    """Read cached JSON payload from Redis when available, else in-process memory."""
    client = _get_redis_client()
    if client is not None:
        raw = client.get(key)
        return json.loads(raw) if raw else None

    entry = _LOCAL_CACHE.get(key)
    if not entry:
        return None
    expires_at, raw = entry
    if time.monotonic() > expires_at:
        _LOCAL_CACHE.pop(key, None)
        return None
    return json.loads(raw)


def cache_set(key: str, value: Any, ttl_seconds: int = 300) -> None:
    """Store JSON payload in Redis or local TTL cache."""
    raw = json.dumps(value, default=str)
    client = _get_redis_client()
    if client is not None:
        client.setex(key, ttl_seconds, raw)
        return
    _LOCAL_CACHE[key] = (time.monotonic() + ttl_seconds, raw)


try:
    from celery import Celery

    celery_app = Celery(
        "smart_farm_ai",
        broker=CELERY_BROKER_URL or "memory://",
        backend=CELERY_RESULT_BACKEND or "cache+memory://",
    )

    @celery_app.task(name="smart_farm_ai.retrain_models")
    def celery_retrain_task(run_optuna: bool = False, n_trials: int = 8, train_lstm: bool = True) -> dict[str, Any]:
        from backend.app.ml.train_pipeline import train_all_models

        bundle = train_all_models(run_optuna=run_optuna, n_trials=n_trials, train_lstm=train_lstm)
        return {
            "best_model_name": bundle["best_model_name"],
            "best_metrics": bundle["best_metrics"],
            "version_tag": bundle["version_tag"],
        }

except Exception:
    celery_app = None
