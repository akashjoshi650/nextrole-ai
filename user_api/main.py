import logging
import os

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

load_dotenv()  # read user_api/.env before anything uses os.getenv

from routers import auth, files, profile, user  # noqa: E402  (must come after load_dotenv)
from utils.storage import StorageError  # noqa: E402

app = FastAPI()

# CORS: browsers block a page on one origin (http://localhost:5173, the React
# dev server) from calling an API on another origin (http://localhost:8000)
# unless the API says "I allow that origin". Only list origins you trust.
# allow_credentials=True lets the browser send and save our login cookie on
# these cross-origin requests. With credentials, browsers refuse "*" as the
# origin, so the exact origins must be listed.
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Tables are created by Alembic migrations (uv run alembic upgrade head),
# not by create_all.

app.include_router(auth.router)
app.include_router(user.router)
app.include_router(files.router)
app.include_router(profile.router)


# If S3 fails, log the details for us and show the user a simple message.
@app.exception_handler(StorageError)
def storage_error(request: Request, error: StorageError):
    logging.getLogger(__name__).error("S3 problem", exc_info=error)
    return JSONResponse(status_code=503, content={"detail": "File storage is unavailable"})
