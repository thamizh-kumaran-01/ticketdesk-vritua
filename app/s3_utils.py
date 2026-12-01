"""Attachment storage. Uses S3 when S3_BUCKET is set, otherwise the local disk.

On AWS the EC2 instance role supplies credentials automatically, so no keys are needed here.
"""
import os
import re
import shutil
import uuid

from .config import settings


def _safe_name(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", os.path.basename(name or ""))
    return cleaned[:100] or "file"


def _s3():
    import boto3  # imported lazily so local runs do not need AWS

    return boto3.client("s3", region_name=settings.AWS_REGION)


def too_large(upload) -> bool:
    upload.file.seek(0, 2)
    size = upload.file.tell()
    upload.file.seek(0)
    return size > settings.MAX_UPLOAD_MB * 1024 * 1024


def save_attachment(ticket_id: int, upload) -> str:
    key = f"attachments/{ticket_id}-{uuid.uuid4().hex[:8]}-{_safe_name(upload.filename)}"
    if settings.S3_BUCKET:
        _s3().upload_fileobj(
            upload.file, settings.S3_BUCKET, key, ExtraArgs={"ServerSideEncryption": "AES256"}
        )
    else:
        path = os.path.join(settings.UPLOAD_DIR, key)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as out:
            shutil.copyfileobj(upload.file, out)
    return key


def get_attachment_url(key: str):
    """Returns a temporary download link when using S3, otherwise None."""
    if not settings.S3_BUCKET:
        return None
    return _s3().generate_presigned_url(
        "get_object", Params={"Bucket": settings.S3_BUCKET, "Key": key}, ExpiresIn=300
    )


def local_path(key: str):
    base = os.path.abspath(settings.UPLOAD_DIR)
    path = os.path.abspath(os.path.join(base, key))
    return path if path.startswith(base + os.sep) else None
