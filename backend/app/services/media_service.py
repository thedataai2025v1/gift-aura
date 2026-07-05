from abc import ABC, abstractmethod
from pathlib import Path

import boto3

from app.core.config import get_settings
from app.exceptions import ValidationError

settings = get_settings()

# Never derive a filename/extension from client-supplied input without going through
# this allowlist — an attacker-controlled extension is a path-traversal vector (see
# ALLOWED_IMAGE_CONTENT_TYPES usage in admin product image upload).
ALLOWED_IMAGE_CONTENT_TYPES: dict[str, str] = {
    "image/jpeg": "jpg",
    "image/png": "png",
    "image/webp": "webp",
    "image/gif": "gif",
}
MAX_IMAGE_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB


def validate_image_upload(*, content_type: str | None, size: int) -> str:
    """Validate an uploaded image and return its safe file extension, or raise ValidationError."""
    if content_type not in ALLOWED_IMAGE_CONTENT_TYPES:
        raise ValidationError(
            f"Unsupported image type '{content_type}'. Allowed: {', '.join(ALLOWED_IMAGE_CONTENT_TYPES)}"
        )
    if size > MAX_IMAGE_UPLOAD_BYTES:
        raise ValidationError(f"Image is too large (max {MAX_IMAGE_UPLOAD_BYTES // (1024 * 1024)} MB)")
    return ALLOWED_IMAGE_CONTENT_TYPES[content_type]


class StorageBackend(ABC):
    @abstractmethod
    def save(self, relative_path: str, content: bytes) -> str:
        """Persist content and return its public URL."""


class LocalStorage(StorageBackend):
    def __init__(self, base_dir: str = settings.media_local_dir, public_prefix: str = "/media"):
        self.base_dir = Path(base_dir)
        self.public_prefix = public_prefix
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def save(self, relative_path: str, content: bytes) -> str:
        target = (self.base_dir / relative_path).resolve()
        if self.base_dir.resolve() not in target.parents:
            raise ValidationError("Invalid file path")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        return f"{self.public_prefix}/{relative_path}"


class S3Storage(StorageBackend):
    def __init__(
        self,
        bucket: str = settings.s3_bucket,
        region: str = settings.s3_region,
        access_key_id: str = settings.s3_access_key_id,
        secret_access_key: str = settings.s3_secret_access_key,
    ):
        if not bucket:
            raise ValueError("S3_BUCKET must be set when MEDIA_BACKEND=s3")
        self.bucket = bucket
        self.region = region
        self._client = boto3.client(
            "s3",
            region_name=region or None,
            aws_access_key_id=access_key_id or None,
            aws_secret_access_key=secret_access_key or None,
        )

    def save(self, relative_path: str, content: bytes) -> str:
        self._client.put_object(Bucket=self.bucket, Key=relative_path, Body=content)
        return f"https://{self.bucket}.s3.{self.region}.amazonaws.com/{relative_path}"


def get_storage_backend() -> StorageBackend:
    if settings.media_backend == "local":
        return LocalStorage()
    if settings.media_backend == "s3":
        return S3Storage()
    raise NotImplementedError(f"Media backend '{settings.media_backend}' is not implemented yet")
