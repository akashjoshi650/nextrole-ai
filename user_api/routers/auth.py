from typing import Annotated
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import  SessionLocal
from passlib.context import CryptContext
from models import Users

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

db_dependency = Annotated[Session, Depends(get_db)]
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

@router.put('/create_user', status_code=status.HTTP_201_CREATED)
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

