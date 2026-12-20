from datetime import timedelta

from fastapi import APIRouter, HTTPException, Response, status
from passlib.context import CryptContext

from dependencies import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    COOKIE_NAME,
    COOKIE_SECURE,
    create_access_token,
    db_dependency,
)
from models import Users
from schemas.user_request import CreateUserRequest, LoginForTokenAcessRequest, LoginResponse

router = APIRouter(
    prefix="/user",
    tags=["user"]
)

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


@router.put(
    '/create_user',
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"description": "Username, email, or phone number already exists"}
    },
)
def create_user(db: db_dependency, create_user_request: CreateUserRequest):
    db_user = db.query(Users).filter(Users.username == create_user_request.username).first()
    if db_user is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists")

    # Email and phone must be unique too, otherwise "log in with phone number"
    # could match two people.
    if db.query(Users).filter(Users.email == create_user_request.email).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="An account with that email already exists")
    if db.query(Users).filter(Users.phone_number == create_user_request.phone_number).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="An account with that phone number already exists")

    create_user_model = Users(
        email = create_user_request.email,
        username = create_user_request.username,
        first_name = create_user_request.first_name,
        last_name = create_user_request.last_name,
        role = "member",  # always; only an admin can promote someone later
        hashed_password = bcrypt_context.hash(create_user_request.password),
        is_active = True,
        phone_number =create_user_request.phone_number
    )
    db.add(create_user_model)
    db.commit()


# Full path: POST /user/token (the router's prefix is "/user").
@router.post(
    '/token',
    response_model=LoginResponse,
    responses={
        400: {"description": "Incorrect username or password"}
    },
)
def login_for_access_token(db:db_dependency , user_request:LoginForTokenAcessRequest, response: Response):
    # Which column to look in. `username` holds whatever the user typed:
    # a username, an email, or a full phone number like "+919876543210".
    lookup_columns = {
        "username": Users.username,
        "email": Users.email,
        "phone": Users.phone_number,
    }
    column = lookup_columns.get(user_request.method)
    # An unknown method gets the same answer as a wrong password: always define
    # user_model, so we never crash with "user_model is not defined" (a 500).
    user_model = db.query(Users).filter(column == user_request.username).first() if column is not None else None

    # Same message for "no such user" and "wrong password", so nobody can use
    # this endpoint to find out which accounts exist.
    if not user_model:
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    if not bcrypt_context.verify(user_request.password, user_model.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect username or password")

    lifetime = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token, expires_at = create_access_token(user_model.username, user_model.id, user_model.role, lifetime)

    # The token goes in a cookie instead of the response body:
    #   httponly=True  -> JavaScript can't read it, so an XSS script can't steal it
    #   samesite="lax" -> the browser won't send it on POSTs from other sites (CSRF protection)
    #   secure         -> HTTPS only; False on localhost, True in production (COOKIE_SECURE)
    #   max_age        -> the browser deletes it when the token expires anyway
    response.set_cookie(
        key=COOKIE_NAME,
        value=access_token,
        httponly=True,
        samesite="lax",
        secure=COOKIE_SECURE,
        max_age=int(lifetime.total_seconds()),
        path="/",
    )

    # Only what the UI needs. No token here.
    return LoginResponse(
        username=user_model.username,
        id=user_model.id,
        role=user_model.role,
        expires_at=expires_at,
    )


# JavaScript can't delete an httpOnly cookie, so logging out must go through
# the server. Full path: POST /user/logout.
@router.post('/logout', status_code=status.HTTP_204_NO_CONTENT)
def logout(response: Response):
    # Must use the same name, path, samesite and secure as when it was set,
    # or the browser treats it as a different cookie and keeps the old one.
    response.delete_cookie(
        key=COOKIE_NAME,
        httponly=True,
        samesite="lax",
        secure=COOKIE_SECURE,
        path="/",
    )
