"""Shared building blocks for the routers: DB session, JWT settings, and
`get_current_user`, which reads the login cookie on every protected request.

Kept in one file so auth.py and user.py don't each have their own copy
(they used to: two get_db functions).
"""
import os
from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Users

# ---- JWT settings (from user_api/.env) -------------------------------------
# SECRET_KEY signs every token: anyone who has it can forge "role": "admin",
# so it lives only in .env (git-ignored), never in code.
# os.environ[...] crashes at startup if it's missing, which is what we want.
SECRET_KEY = os.environ["SECRET_KEY"]
ALGORITHM = os.getenv("ALGORITHM", "HS256")  # not secret, just a setting
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))

# ---- Cookie settings --------------------------------------------------------
COOKIE_NAME = "access_token"
# secure=True means "only send over HTTPS". localhost is plain HTTP, so it must
# be False in development and True in production (set COOKIE_SECURE=true there).
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"


# ---- Database session -------------------------------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()  # always runs, even if the endpoint raised an error


db_dependency = Annotated[Session, Depends(get_db)]


# ---- Tokens -----------------------------------------------------------------
def create_access_token(username: str, user_id: int, role: str, expires_delta: timedelta):
    """Returns (token, expires_at). `exp` makes the token stop working by itself."""
    expires_at = datetime.now(timezone.utc) + expires_delta
    payload = {"sub": username, "id": user_id, "role": role, "exp": expires_at}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM), expires_at


def get_current_user(request: Request) -> dict:
    """Reads and verifies the login cookie. Use it on any endpoint that needs a
    logged-in user. Raises 401 if there's no cookie, the signature is wrong
    (someone edited the token), or it has expired.

    The browser sends the cookie automatically; JavaScript can't read it
    (httpOnly), so a malicious script on the page can't steal it.
    """
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not logged in")
    try:
        # decode() checks the signature AND `exp`. Passing algorithms=[...]
        # stops an attacker choosing a weaker algorithm in the token header.
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session expired, please log in again")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid session, please log in again")

    username, user_id, role = payload.get("sub"), payload.get("id"), payload.get("role")
    if username is None or user_id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid session, please log in again")
    return {
        "username": username,
        "id": user_id,
        "role": role,
        "expires_at": datetime.fromtimestamp(payload["exp"], tz=timezone.utc),
    }


# Add `user: user_dependency` to an endpoint to require login.
user_dependency = Annotated[dict, Depends(get_current_user)]


# The full database row for the logged-in user.
def get_db_user(db, user) -> Users:
    db_user = db.get(Users, user["id"])  # the id comes from the login cookie
    if db_user is None:
        raise HTTPException(401, "Account no longer exists")
    return db_user
