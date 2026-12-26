"""The logged-in user's uploaded files. The files live in S3; the users table
only remembers their keys (names)."""
import logging
from datetime import datetime, timezone
from io import BytesIO
from urllib.parse import quote
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Response, UploadFile
from PIL import Image, ImageOps

from dependencies import db_dependency, get_db_user, user_dependency
from utils.storage import StorageError, delete_file, read_file, save_file

router = APIRouter(prefix="/user/me", tags=["files"])
logger = logging.getLogger(__name__)

MAX_BYTES = 5 * 1024 * 1024  # 5 MB
MAX_PIXELS = 50_000_000      # a small file can unpack into a gigantic image


def make_square_jpeg(data: bytes) -> bytes:
    """Checks this is a real image, then returns it as a 256x256 JPEG.

    Re-saving also drops hidden details such as the GPS location in phone photos.
    """
    try:
        with Image.open(BytesIO(data), formats=["JPEG", "PNG", "WEBP"]) as original:
            if original.width * original.height > MAX_PIXELS:
                raise HTTPException(400, "That image is too large")
            upright = ImageOps.exif_transpose(original)  # fix sideways phone photos
            square = ImageOps.fit(upright.convert("RGB"), (256, 256))
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
        raise HTTPException(400, "Please upload a JPG, PNG or WebP image")

    output = BytesIO()  # a "file" that lives in memory
    square.save(output, format="JPEG", quality=85)
    return output.getvalue()


# Plain `def`, not `async def`: boto3 waits for S3, and FastAPI runs `def`
# endpoints in separate threads so other users aren't held up meanwhile.
@router.put("/photo")
def upload_photo(file: UploadFile, user: user_dependency, db: db_dependency):
    # Read one byte past the limit: if we get it, the file is too big.
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "Image must be under 5 MB")

    jpeg = make_square_jpeg(data)
    db_user = get_db_user(db, user)
    old_key = db_user.photo_key

    # 1. Save the new file. A random name means a new URL, so the browser
    #    never shows the old photo from its cache.
    version = uuid4().hex
    new_key = f"users/{db_user.id}/photo/{version}.jpg"
    save_file(new_key, jpeg, "image/jpeg")

    # 2. Remember it in the database.
    try:
        db_user.photo_key = new_key
        db.commit()
    except Exception:
        delete_file(new_key)  # don't leave a file nobody points to
        raise

    # 3. Only now remove the old one, so a failure above never loses the photo.
    if old_key:
        try:
            delete_file(old_key)
        except StorageError:
            logger.exception("Could not delete old photo %s", old_key)

    return {"photo_version": version}


@router.get("/photo")
def get_photo(user: user_dependency, db: db_dependency):
    db_user = get_db_user(db, user)
    if not db_user.photo_key:
        raise HTTPException(404, "No photo uploaded")

    return Response(
        content=read_file(db_user.photo_key),
        media_type="image/jpeg",
        headers={
            "Cache-Control": "private, max-age=3600",  # only this user's browser may keep a copy
            "X-Content-Type-Options": "nosniff",  # browser must treat it as an image, nothing else
        },
    )

def get_photo_version(db_user):
    # "users/7/photo/ab12.jpg" -> "ab12"
    if not db_user.photo_key:
        return None
    return db_user.photo_key.split("/")[-1].removesuffix(".jpg")


@router.get("/files")
def get_files(user: user_dependency, db: db_dependency):
    db_user = get_db_user(db, user)
    return {
        "photo_version": get_photo_version(db_user),
        "resume": get_resume_info(db_user),
    }


@router.delete("/photo")
def delete_photo(user: user_dependency, db: db_dependency):
    db_user = get_db_user(db, user)
    old_key = db_user.photo_key
    db_user.photo_key = None
    db.commit()
    if old_key:
        try:
            delete_file(old_key)
        except StorageError:
            logger.exception("Could not delete photo %s", old_key)
    return {"photo_version": None}


def get_resume_info(db_user):
    if not db_user.resume_key:
        return None
    return {
        "filename": db_user.resume_filename,
        "size": db_user.resume_size,
        "uploaded_at": db_user.resume_uploaded_at,
    }


def delete_quietly(key):
    """Deletes an old file. If S3 fails, log it: the user's request still worked."""
    if key:
        try:
            delete_file(key)
        except StorageError:
            logger.exception("Could not delete %s", key)


@router.put("/resume")
def upload_resume(file: UploadFile, user: user_dependency, db: db_dependency):
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "Resume must be under 5 MB")
    if not data.startswith(b"%PDF-"):  # real PDFs begin with these characters
        raise HTTPException(400, "Please upload a PDF file")

    db_user = get_db_user(db, user)
    old_key = db_user.resume_key

    # 1. Save the new file
    new_key = f"users/{db_user.id}/resume/{uuid4().hex}.pdf"
    save_file(new_key, data, "application/pdf")

    # 2. Remember it in the database
    try:
        db_user.resume_key = new_key
        db_user.resume_filename = (file.filename or "resume.pdf")[:200]
        db_user.resume_size = len(data)
        db_user.resume_uploaded_at = datetime.now(timezone.utc)
        db.commit()
    except Exception:
        delete_quietly(new_key)
        raise

    # 3. Only now remove the old one
    delete_quietly(old_key)
    return {"resume": get_resume_info(db_user)}


@router.get("/resume")
def get_resume(user: user_dependency, db: db_dependency):
    db_user = get_db_user(db, user)
    if not db_user.resume_key:
        raise HTTPException(404, "No resume uploaded")

    filename = quote(db_user.resume_filename, safe="")  # "My CV.pdf" -> "My%20CV.pdf"
    return Response(
        content=read_file(db_user.resume_key),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"inline; filename*=UTF-8''{filename}",
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
        },
    )


@router.delete("/resume")
def delete_resume(user: user_dependency, db: db_dependency):
    db_user = get_db_user(db, user)
    old_key = db_user.resume_key
    db_user.resume_key = None
    db_user.resume_filename = None
    db_user.resume_size = None
    db_user.resume_uploaded_at = None
    db.commit()
    delete_quietly(old_key)
    return {"resume": None}
