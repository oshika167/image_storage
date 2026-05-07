from dotenv import load_dotenv
import os
from minio import Minio
from datetime import timedelta

load_dotenv(dotenv_path="config/.env")

client = Minio(
    os.getenv("MINIO_ENDPOINT"),
    access_key=os.getenv("MINIO_ACCESS_KEY"),
    secret_key=os.getenv("MINIO_SECRET_KEY"),
    secure=False
)

external_client = Minio(
    os.getenv("MINIO_EXTERNAL_ENDPOINT"),
    access_key=os.getenv("MINIO_ACCESS_KEY"),
    secret_key=os.getenv("MINIO_SECRET_KEY"),
    secure=False
)

# core/minio_client.py
def get_file_url(client, bucket_name, object_name):
    url = client.presigned_get_object(
        bucket_name,
        object_name,
        expires=timedelta(hours=1)
    )
    return url