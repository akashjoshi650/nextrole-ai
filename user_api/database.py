import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Read variables from user_api/.env into the environment.
load_dotenv()

DATABASE_URL = os.environ["DATABASE_URL"]  # crashes early with a clear error if missing

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()
