from fastapi import APIRouter, HTTPException, status

from dependencies import db_dependency, user_dependency
from models import Users
from schemas.user_request import MeResponse, UserResponse

router = APIRouter(
    prefix="/user",
    tags=["user"]
)


# GET /user/me: the logged-in user's own details.
# `user: user_dependency` runs get_current_user first: no valid cookie -> 401,
# and this function never runs. The id comes from the SIGNED TOKEN, not from
# the URL or body, so nobody can ask for someone else's details.
@router.get('/me', response_model=MeResponse)
def get_me(user: user_dependency, db: db_dependency):
    user_model = db.query(Users).filter(Users.id == user["id"]).first()
    if user_model is None:
        # The token is valid but the account was deleted since it was issued.
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Account no longer exists")

    # response_model=MeResponse only sends the fields listed there, so
    # hashed_password never leaves the server.
    profile = UserResponse.model_validate(user_model)  # reads the SQLAlchemy row
    
    return MeResponse(**profile.model_dump(), expires_at=user["expires_at"])
