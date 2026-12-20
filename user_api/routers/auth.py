import os
from typing import Annotated
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import  SessionLocal
from passlib.context import CryptContext
from models import Users
from schemas.user_request import CreateUserRequest, LoginForTokenAcessRequest
import jwt

# JWT settings from user_api/.env (loaded by main.py / database.py via load_dotenv).
# SECRET_KEY signs every token: anyone who has it can forge "role": "admin",
# so it lives only in .env (git-ignored), never in code.
# os.environ[...] crashes at startup if it's missing, which is what we want:
# better than silently signing tokens with an empty key.
SECRET_KEY = os.environ["SECRET_KEY"]
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")  # not secret, just a setting
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))

router = APIRouter(
    prefix="/user",
    tags=["user"]
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



db_dependency = Annotated[Session, Depends(get_db)]
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_access_token(username:str , user_id:int , role:str ,expires_delta: timedelta):
    encode = {'sub': username, 'id': user_id, 'role':role}
    expires = datetime.now(timezone.utc) + expires_delta
    encode.update({'exp': expires})
    return jwt.encode(encode , SECRET_KEY, algorithm=ALGORITHM )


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


# Without this decorator FastAPI never registers the function, so no URL reaches it.
# Full path: POST /user/token (the router's prefix is "/user").
@router.post(
    '/token',
    responses={
        400: {"description": "Incorrect username or password"}
    },
)
def login_for_access_token(db:db_dependency , user_request:LoginForTokenAcessRequest):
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
    acess_token = create_access_token(user_model.username, user_model.id, user_model.role,timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))

    return {"access_token": acess_token, "token_type": "bearer"}


    

