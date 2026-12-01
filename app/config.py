"""All settings come from environment variables. Nothing secret lives in the code."""
import os
import secrets


class Settings:
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./ticketdesk.db")
    # If SECRET_KEY is not set, a random one is generated (sessions reset on restart).
    SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
    # When S3_BUCKET is empty, attachments are saved to UPLOAD_DIR on local disk.
    S3_BUCKET = os.getenv("S3_BUCKET", "")
    AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")
    UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")
    MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "5"))


settings = Settings()
