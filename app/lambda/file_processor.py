"""Runs when a file is uploaded to the attachments bucket (S3 Object Created event).

It checks the file size and type and writes the result to CloudWatch Logs.
IAM needed: s3:GetObject on the bucket (covers head_object) plus CloudWatch Logs write access.
"""
import logging
import os
import urllib.parse

import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)

MAX_BYTES = 5 * 1024 * 1024
ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".txt", ".log", ".csv", ".docx"}

s3 = boto3.client("s3")


def lambda_handler(event, context):
    results = []
    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])

        size = s3.head_object(Bucket=bucket, Key=key)["ContentLength"]
        extension = os.path.splitext(key)[1].lower()

        if size > MAX_BYTES:
            status = "TOO_LARGE"
        elif extension not in ALLOWED_EXTENSIONS:
            status = "BAD_TYPE"
        else:
            status = "OK"

        logger.info("Processed %s size=%s status=%s", key, size, status)
        results.append({"key": key, "size": size, "status": status})

    return {"processed": results}
