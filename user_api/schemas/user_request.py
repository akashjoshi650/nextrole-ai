from datetime import datetime

from pydantic import BaseModel, ConfigDict


# What a client is ALLOWED to send when signing up.
# There is deliberately no `role` field: Pydantic ignores fields that aren't
# listed here, so if someone sends "role": "admin" it is silently dropped.
# Permissions are decided by the server, never by the client.
class CreateUserRequest(BaseModel):
    username: str
    email: str
    first_name: str
    last_name: str = ""  # optional, matches the signup form
    password: str
    phone_number: str


class LoginForTokenAcessRequest(BaseModel):
    username: str
    password: str
    method: str


# What login sends back. The token itself is NOT here: it goes in an httpOnly
# cookie that JavaScript can't read. This is just what the UI needs to show.
class LoginResponse(BaseModel):
    username: str
    id: int
    role: str
    expires_at: datetime  # so the frontend knows when to show "logged out"


# What /user/me sends back. Listing fields here means hashed_password can
# never leak by accident, even though it's on the database row.
class UserResponse(BaseModel):
    # from_attributes lets Pydantic read a SQLAlchemy object (user.username)
    # instead of only dicts.
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    first_name: str
    last_name: str | None = None
    phone_number: str | None = None
    role: str


# /user/me = your profile + when your session ends, so a page refresh can
# restore the login state without JavaScript ever seeing the token.
class MeResponse(UserResponse):
    expires_at: datetime
