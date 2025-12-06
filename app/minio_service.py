from app.minio_client import client, MINIO_BUCKET
from minio.error import S3Error
import io

async def ensure_bucket():
    # MinIO Python SDK синхронный → вызываем через executor
    from asyncio import get_running_loop
    loop = get_running_loop()

    def _create_bucket():
        if not client.bucket_exists(MINIO_BUCKET):
            client.make_bucket(MINIO_BUCKET)

    await loop.run_in_executor(None, _create_bucket)


async def upload_avatar(user_id: int, data: bytes, content_type: str):
    from asyncio import get_running_loop
    loop = get_running_loop()

    object_name = f"avatars/{user_id}.bin"

    def _upload():
        client.put_object(
            MINIO_BUCKET,
            object_name,
            io.BytesIO(data),
            length=len(data),
            content_type=content_type,
        )

    await loop.run_in_executor(None, _upload)
    return object_name


async def download_avatar(user_id: int) -> bytes:
    from asyncio import get_running_loop
    loop = get_running_loop()

    object_name = f"avatars/{user_id}.bin"

    def _get():
        try:
            resp = client.get_object(MINIO_BUCKET, object_name)
            return resp.read()
        except S3Error as e:
            if e.code == "NoSuchKey":
                return None
            raise

    return await loop.run_in_executor(None, _get)


async def delete_avatar(user_id: int):
    from asyncio import get_running_loop
    loop = get_running_loop()

    object_name = f"avatars/{user_id}.bin"

    def _delete():
        try:
            client.remove_object(MINIO_BUCKET, object_name)
        except S3Error:
            pass  # ignore missing

    await loop.run_in_executor(None, _delete)
