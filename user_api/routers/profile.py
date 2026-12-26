"""The logged-in user's display name and "Describe yourself" text."""
from fastapi import APIRouter

from dependencies import db_dependency, get_db_user, user_dependency
from schemas.profile import Profile

router = APIRouter(prefix="/user/me", tags=["profile"])


@router.get("/profile", response_model=Profile)
def get_profile(user: user_dependency, db: db_dependency):
    db_user = get_db_user(db, user)
    # Nothing saved yet? Start with the name from signup.
    signup_name = f"{db_user.first_name or ''} {db_user.last_name or ''}".strip()
    name = db_user.display_name or signup_name or db_user.username
    return Profile(name=name[:60], about=db_user.about or "")


@router.put("/profile", response_model=Profile)
def update_profile(profile: Profile, user: user_dependency, db: db_dependency):
    # FastAPI has already checked `profile` against the schema. Bad data -> 422,
    # and this function never runs.
    db_user = get_db_user(db, user)
    db_user.display_name = profile.name
    db_user.about = profile.about
    db.commit()
    return profile
