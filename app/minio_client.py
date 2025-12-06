from minio import Minio
import os

MINIO_ENDPOINT      = os.getenv("MINIO_ENDPOINT", "localhost:9000")
MINIO_ACCESS_KEY    = os.getenv("MINIO_ACCESS_KEY", "admin")
MINIO_SECRET_KEY    = os.getenv("MINIO_SECRET_KEY", "admin12345")
MINIO_USE_SSL       = os.getenv("MINIO_USE_SSL", "false").lower() == "true"
MINIO_BUCKET        = os.getenv("MINIO_BUCKET", "user-avatars")

client = Minio(
    MINIO_ENDPOINT,
    access_key=MINIO_ACCESS_KEY,
    secret_key=MINIO_SECRET_KEY,
    secure=MINIO_USE_SSL,
)
