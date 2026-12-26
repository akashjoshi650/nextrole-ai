from database import Base
from sqlalchemy import Column, DateTime, Integer, String

class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True , index =True)
    email = Column(String, unique=True)
    username = Column(String, unique=True)
    first_name = Column(String)
    last_name = Column(String)
    hashed_password = Column(String)
    is_active = Column(String)
    role = Column(String)
    phone_number = Column(String)
    # What the user writes on the Profile page. Empty until they save it.
    display_name = Column(String, nullable=True)
    about = Column(String, nullable=True)
    # Uploaded files. The files are in S3; we only keep their keys (names) here.
    photo_key = Column(String, nullable=True)
    resume_key = Column(String, nullable=True)
    resume_filename = Column(String, nullable=True)  # the name the user gave it
    resume_size = Column(Integer, nullable=True)     # in bytes
    resume_uploaded_at = Column(DateTime(timezone=True), nullable=True)
