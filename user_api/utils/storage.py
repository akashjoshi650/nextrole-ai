"""The only file that talks to S3."""
import os

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from dotenv import load_dotenv

load_dotenv()  # read .env, so boto3 can see AWS_PROFILE

BUCKET = os.environ["S3_BUCKET"]  # stops with an error if it's missing

# One client, created once and reused for every request.
s3 = boto3.client("s3", region_name=os.environ["AWS_REGION"])


class StorageError(Exception):
    """S3 couldn't do what we asked."""


def save_file(key: str, data: bytes, content_type: str) -> None:
    try:
        s3.put_object(Bucket=BUCKET, Key=key, Body=data, ContentType=content_type)
    except (BotoCoreError, ClientError) as error:
        raise StorageError(f"Could not save {key}") from error
    

def read_file(key: str) -> bytes:
    try:
        with s3.get_object(Bucket=BUCKET, Key=key)["Body"] as body:
            return body.read()
    except (BotoCoreError, ClientError) as error:
        raise StorageError(f"Could not read {key}") from error


def delete_file(key: str) -> None:
    try:
        s3.delete_object(Bucket=BUCKET, Key=key)
    except (BotoCoreError, ClientError) as error:
        raise StorageError(f"Could not delete {key}") from error