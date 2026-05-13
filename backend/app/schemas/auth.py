from __future__ import annotations

from pydantic import BaseModel, Field


class UserIdentity(BaseModel):
    username: str
    name: str
    email: str | None = None
    role: str


class AuthTokenData(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    access_expires_at: str
    refresh_expires_at: str


class SessionMetadata(BaseModel):
    session_id: str
    username: str
    name: str
    role: str
    device_id: str | None = None
    device_name: str | None = None
    ip_address: str | None = None
    user_agent: str | None = None
    created_at: str
    last_seen_at: str
    access_expires_at: str
    refresh_expires_at: str
    current: bool = False


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=128)


class UserInfo(UserIdentity):
    pass


class LoginResponse(AuthTokenData):
    user: UserIdentity


class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(min_length=1)


class LogoutRequest(BaseModel):
    refresh_token: str | None = None


class SessionListItem(SessionMetadata):
    pass


class UserListItem(UserIdentity):
    pass


class CreateUserRequest(BaseModel):
    username: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=6, max_length=128)
    name: str = Field(min_length=1, max_length=64)
    email: str | None = None
    role: str = Field(pattern="^(admin|teacher)$")


class ResetPasswordRequest(BaseModel):
    new_password: str = Field(min_length=6, max_length=128)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=6, max_length=128)
