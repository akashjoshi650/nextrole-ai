import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()  # read user_api/.env before anything uses os.getenv

from routers import auth, user  # noqa: E402  (must come after load_dotenv)

app = FastAPI()

# CORS: browsers block a page on one origin (http://localhost:5173, the React
# dev server) from calling an API on another origin (http://localhost:8000)
# unless the API says "I allow that origin". Only list origins you trust;
# never use "*" together with credentials.
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173").split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Tables are created by Alembic migrations (uv run alembic upgrade head),
# not by create_all.

app.include_router(auth.router)
app.include_router(user.router)
