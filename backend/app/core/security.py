from __future__ import annotations

import base64
import hashlib
import hmac
import os
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml
from fastapi import Depends, Header, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from backend.app.core.cache import (
    delete_cache_key,
    get_cache_json,
    get_cache_value,
    list_cache_json,
    set_cache_json,
    set_cache_value,
)
from backend.app.core.config import get_settings
from backend.app.core.types import JsonObject
from backend.app.schemas.auth import UserInfo

settings = get_settings()
bearer_scheme = HTTPBearer(auto_error=False)
AuthTokenPayload = JsonObject
AuthUserRecord = JsonObject
SessionRecord = JsonObject


def _normalize_exp(exp: object) -> int | None:
    if isinstance(exp, int):
        return exp
    if isinstance(exp, float):
        return int(exp)
    return None


def _get_revocation_key(jti: str) -> str:
    return f"auth:revoked:{jti}"


def _get_session_key(username: str, session_id: str) -> str:
    return f"auth:sessions:{username}:{session_id}"


def _get_session_prefix(username: str) -> str:
    return f"auth:sessions:{username}:"


def _is_token_revoked(payload: AuthTokenPayload) -> bool:
    jti = payload.get("jti")
    if not isinstance(jti, str) or not jti:
        return False
    return get_cache_value(_get_revocation_key(jti)) is not None


def revoke_token_payload(payload: AuthTokenPayload) -> None:
    jti = payload.get("jti")
    exp = _normalize_exp(payload.get("exp"))
    if not isinstance(jti, str) or not jti or exp is None:
        return

    ttl_seconds = max(exp - int(datetime.now(timezone.utc).timestamp()), 1)
    set_cache_value(_get_revocation_key(jti), "1", ttl_seconds)


def _upsert_session(
    *,
    user: UserInfo,
    session_id: str,
    access_payload: AuthTokenPayload,
    refresh_payload: AuthTokenPayload,
    device_id: str | None = None,
    device_name: str | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None,
    created_at: str | None = None,
    last_seen_at: str | None = None,
) -> None:
    access_exp = _normalize_exp(access_payload.get("exp"))
    refresh_exp = _normalize_exp(refresh_payload.get("exp"))
    if access_exp is None or refresh_exp is None:
        return

    created_value = created_at or datetime.now(timezone.utc).isoformat()
    seen_value = last_seen_at or created_value
    ttl_seconds = max(refresh_exp - int(datetime.now(timezone.utc).timestamp()), 1)
    set_cache_json(
        _get_session_key(user.username, session_id),
        {
            "session_id": session_id,
            "username": user.username,
            "name": user.name,
            "role": user.role,
            "device_id": device_id,
            "device_name": device_name,
            "ip_address": ip_address,
            "user_agent": user_agent,
            "created_at": created_value,
            "last_seen_at": seen_value,
            "access_jti": access_payload.get("jti"),
            "refresh_jti": refresh_payload.get("jti"),
            "access_expires_at": datetime.fromtimestamp(access_exp, timezone.utc).isoformat(),
            "refresh_expires_at": datetime.fromtimestamp(refresh_exp, timezone.utc).isoformat(),
        },
        ttl_seconds=ttl_seconds,
    )


def _get_session_json(username: str, session_id: str) -> SessionRecord | None:
    return get_cache_json(_get_session_key(username, session_id))


def _delete_session(username: str, session_id: str) -> None:
    delete_cache_key(_get_session_key(username, session_id))


def list_user_sessions(username: str) -> list[SessionRecord]:
    sessions = list_cache_json(_get_session_prefix(username))
    sessions.sort(key=lambda item: item.get("last_seen_at", ""), reverse=True)
    return sessions


def revoke_user_session(username: str, session_id: str) -> bool:
    session = _get_session_json(username, session_id)
    if session is None:
        return False

    access_jti = session.get("access_jti")
    refresh_jti = session.get("refresh_jti")
    access_expires_at = session.get("access_expires_at")
    refresh_expires_at = session.get("refresh_expires_at")

    if isinstance(access_jti, str) and isinstance(access_expires_at, str):
        access_exp = _normalize_exp(datetime.fromisoformat(access_expires_at).timestamp())
        if access_exp is not None:
            set_cache_value(
                _get_revocation_key(access_jti),
                "1",
                max(access_exp - int(datetime.now(timezone.utc).timestamp()), 1),
            )
    if isinstance(refresh_jti, str) and isinstance(refresh_expires_at, str):
        refresh_exp = _normalize_exp(datetime.fromisoformat(refresh_expires_at).timestamp())
        if refresh_exp is not None:
            set_cache_value(
                _get_revocation_key(refresh_jti),
                "1",
                max(refresh_exp - int(datetime.now(timezone.utc).timestamp()), 1),
            )

    _delete_session(username, session_id)
    return True


def _validate_active_session(payload: AuthTokenPayload) -> None:
    username = payload.get("sub")
    session_id = payload.get("sid")
    token_jti = payload.get("jti")
    if not isinstance(username, str) or not isinstance(session_id, str) or not isinstance(token_jti, str):
        raise HTTPException(status_code=401, detail="Invalid token payload")

    session = _get_session_json(username, session_id)
    if session is None:
        raise HTTPException(status_code=401, detail="Session has expired")

    token_type = payload.get("type")
    expected_jti = session.get("access_jti") if token_type in {None, "access"} else session.get("refresh_jti")
    if expected_jti != token_jti:
        raise HTTPException(status_code=401, detail="Session has expired")


def _validate_access_token_payload(payload: AuthTokenPayload) -> UserInfo:
    if payload.get("type") not in {None, "access"}:
        raise HTTPException(status_code=401, detail="Invalid token type")
    if _is_token_revoked(payload):
        raise HTTPException(status_code=401, detail="Token has been revoked")

    username = payload.get("sub")
    role = payload.get("role")
    if not isinstance(username, str) or not isinstance(role, str):
        raise HTTPException(status_code=401, detail="Invalid token payload")

    record = _get_user_record(username)
    if record is None or payload.get("sv", 0) != _get_session_version(record):
        raise HTTPException(status_code=401, detail="Session has expired")

    _validate_active_session(payload)
    return UserInfo(
        username=username,
        name=payload.get("name", username),
        email=payload.get("email"),
        role=role,
    )


def issue_session_tokens(
    user: UserInfo,
    *,
    session_id: str | None = None,
    device_id: str | None = None,
    device_name: str | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None,
    created_at: str | None = None,
) -> tuple[str, datetime, str, datetime, str]:
    resolved_session_id = session_id or uuid.uuid4().hex
    access_token, access_expire, access_payload = create_access_token(user, resolved_session_id)
    refresh_token, refresh_expire, refresh_payload = create_refresh_token(user, resolved_session_id)
    _upsert_session(
        user=user,
        session_id=resolved_session_id,
        access_payload=access_payload,
        refresh_payload=refresh_payload,
        device_id=device_id,
        device_name=device_name,
        ip_address=ip_address,
        user_agent=user_agent,
        created_at=created_at,
        last_seen_at=datetime.now(timezone.utc).isoformat(),
    )
    return access_token, access_expire, refresh_token, refresh_expire, resolved_session_id


def get_refresh_session_info(refresh_token: str) -> tuple[str, str | None, SessionRecord | None]:
    payload = decode_token(refresh_token)
    session_id = payload.get("sid")
    username = payload.get("sub")
    if not isinstance(session_id, str):
        raise HTTPException(status_code=401, detail="Invalid token payload")
    if username is not None and not isinstance(username, str):
        raise HTTPException(status_code=401, detail="Invalid token payload")
    session = _get_session_json(username or "", session_id) if username else None
    created_at = session.get("created_at") if isinstance(session, dict) else None
    return session_id, created_at if isinstance(created_at, str) else None, session


def _load_users() -> dict[str, AuthUserRecord]:
    users_path = Path(settings.auth_users_file)
    if not users_path.exists():
        return {}

    with users_path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file) or {}

    return data.get("credentials", {}).get("usernames", {})


def _save_users(users: dict[str, AuthUserRecord]) -> None:
    users_path = Path(settings.auth_users_file)
    users_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"credentials": {"usernames": users}}
    with users_path.open("w", encoding="utf-8") as file:
        yaml.safe_dump(payload, file, allow_unicode=True, sort_keys=False)


def _get_user_record(username: str) -> AuthUserRecord | None:
    return _load_users().get(username)


def _get_session_version(record: AuthUserRecord | None) -> int:
    if not isinstance(record, dict):
        return 0
    version = record.get("session_version", 0)
    if isinstance(version, int):
        return version
    if isinstance(version, str) and version.isdigit():
        return int(version)
    return 0


def hash_password(password: str, iterations: int = 600000) -> str:
    salt = base64.b64encode(os.urandom(16)).decode()
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        base64.b64decode(salt.encode("utf-8")),
        iterations,
    )
    return (
        f"pbkdf2_sha256${iterations}${salt}$"
        f"{base64.b64encode(digest).decode('utf-8')}"
    )


def verify_pbkdf2_password(plain_password: str, stored_password: str) -> bool:
    try:
        _, iteration_text, salt_text, digest_text = stored_password.split("$", 3)
        iterations = int(iteration_text)
        salt = base64.b64decode(salt_text.encode("utf-8"))
        expected_digest = base64.b64decode(digest_text.encode("utf-8"))
    except Exception:
        return False

    calculated_digest = hashlib.pbkdf2_hmac(
        "sha256",
        plain_password.encode("utf-8"),
        salt,
        iterations,
    )
    return hmac.compare_digest(calculated_digest, expected_digest)


def verify_password(plain_password: str, stored_password: str) -> bool:
    if stored_password.startswith("pbkdf2_sha256$"):
        return verify_pbkdf2_password(plain_password, stored_password)
    return plain_password == stored_password


def authenticate_user(username: str, password: str) -> UserInfo | None:
    record = _get_user_record(username)
    if not record:
        return None
    if not verify_password(password, record.get("password", "")):
        return None
    return UserInfo(
        username=username,
        name=record.get("name", username),
        email=record.get("email"),
        role=record.get("role", "teacher"),
    )


def list_users() -> list[UserInfo]:
    users = _load_users()
    return [
        UserInfo(
            username=username,
            name=record.get("name", username),
            email=record.get("email"),
            role=record.get("role", "teacher"),
        )
        for username, record in users.items()
    ]


def create_user(
    *,
    username: str,
    password: str,
    name: str,
    email: str | None,
    role: str,
) -> UserInfo:
    users = _load_users()
    if username in users:
        raise ValueError("用户已存在")

    users[username] = {
        "email": email,
        "name": name,
        "password": hash_password(password),
        "role": role,
        "session_version": 0,
    }
    _save_users(users)
    return UserInfo(username=username, name=name, email=email, role=role)


def reset_user_password(username: str, new_password: str) -> None:
    users = _load_users()
    if username not in users:
        raise ValueError("用户不存在")
    users[username]["password"] = hash_password(new_password)
    users[username]["session_version"] = _get_session_version(users[username]) + 1
    _save_users(users)


def change_user_password(username: str, current_password: str, new_password: str) -> None:
    users = _load_users()
    record = users.get(username)
    if record is None:
        raise ValueError("用户不存在")
    if not verify_password(current_password, record.get("password", "")):
        raise ValueError("当前密码错误")
    record["password"] = hash_password(new_password)
    record["session_version"] = _get_session_version(record) + 1
    _save_users(users)


def _build_token(
    user: UserInfo,
    *,
    token_type: str,
    expires_delta: timedelta,
    session_id: str,
) -> tuple[str, datetime, AuthTokenPayload]:
    record = _get_user_record(user.username)
    expire = datetime.now(timezone.utc) + expires_delta
    payload = {
        "sub": user.username,
        "name": user.name,
        "email": user.email,
        "role": user.role,
        "sid": session_id,
        "sv": _get_session_version(record),
        "type": token_type,
        "jti": uuid.uuid4().hex,
        "exp": expire,
    }
    token = jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    return token, expire, payload


def create_access_token(user: UserInfo, session_id: str) -> tuple[str, datetime, AuthTokenPayload]:
    return _build_token(
        user,
        token_type="access",
        expires_delta=timedelta(minutes=settings.jwt_expire_minutes),
        session_id=session_id,
    )


def create_refresh_token(user: UserInfo, session_id: str) -> tuple[str, datetime, AuthTokenPayload]:
    return _build_token(
        user,
        token_type="refresh",
        expires_delta=timedelta(minutes=settings.jwt_refresh_expire_minutes),
        session_id=session_id,
    )


def decode_token(token: str) -> AuthTokenPayload:
    return jwt.decode(
        token,
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm],
    )


def refresh_user_from_token(refresh_token: str) -> UserInfo:
    try:
        payload = decode_token(refresh_token)
    except JWTError as exc:
        raise HTTPException(status_code=401, detail="Invalid refresh token") from exc

    if payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid token type")
    if _is_token_revoked(payload):
        raise HTTPException(status_code=401, detail="Refresh token has been revoked")
    _validate_active_session(payload)

    username = payload.get("sub")
    role = payload.get("role")
    if not username or not role:
        raise HTTPException(status_code=401, detail="Invalid token payload")
    record = _get_user_record(username)
    if record is None:
        raise HTTPException(status_code=401, detail="User not found")
    if payload.get("sv", 0) != _get_session_version(record):
        raise HTTPException(status_code=401, detail="Session has expired")

    return UserInfo(
        username=username,
        name=payload.get("name", username),
        email=payload.get("email"),
        role=role,
    )


def revoke_refresh_token(refresh_token: str) -> UserInfo | None:
    try:
        payload = decode_token(refresh_token)
    except JWTError:
        return None

    if payload.get("type") != "refresh":
        return None

    revoke_token_payload(payload)
    username = payload.get("sub")
    session_id = payload.get("sid")
    if isinstance(username, str) and isinstance(session_id, str):
        _delete_session(username, session_id)
    role = payload.get("role")
    if not username or not role:
        return None
    return UserInfo(
        username=username,
        name=payload.get("name", username),
        email=payload.get("email"),
        role=role,
    )


def require_actor(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    x_api_key: str | None = Header(default=None),
    x_actor: str | None = Header(default=None),
) -> str:
    if credentials:
        try:
            payload = decode_token(credentials.credentials)
        except JWTError as exc:
            raise HTTPException(status_code=401, detail="Invalid token") from exc
        user = _validate_access_token_payload(payload)
        return str(user.username or user.name or "authenticated-user")

    if settings.api_key_enabled:
        if not x_api_key or x_api_key != settings.api_key:
            raise HTTPException(status_code=401, detail="Invalid API key")
    return x_actor or "anonymous"


def require_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> UserInfo:
    if credentials:
        try:
            payload = decode_token(credentials.credentials)
        except JWTError as exc:
            raise HTTPException(status_code=401, detail="Invalid token") from exc
        return _validate_access_token_payload(payload)
    raise HTTPException(status_code=401, detail="Not authenticated")


def require_access_token_payload(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> AuthTokenPayload:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Not authenticated")

    try:
        payload = decode_token(credentials.credentials)
    except JWTError as exc:
        raise HTTPException(status_code=401, detail="Invalid token") from exc
    _validate_access_token_payload(payload)
    return payload


def require_admin(
    current_user: UserInfo = Depends(require_current_user),
) -> UserInfo:
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin privileges required")
    return current_user


def require_teacher_or_admin(
    current_user: UserInfo = Depends(require_current_user),
) -> UserInfo:
    if current_user.role not in {"admin", "teacher"}:
        raise HTTPException(status_code=403, detail="Teacher privileges required")
    return current_user
