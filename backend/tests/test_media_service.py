from unittest.mock import MagicMock

import pytest

from app.exceptions import ValidationError
from app.services.media_service import (
    ALLOWED_IMAGE_CONTENT_TYPES,
    MAX_IMAGE_UPLOAD_BYTES,
    LocalStorage,
    S3Storage,
    get_storage_backend,
    validate_image_upload,
)


def test_local_storage_save_writes_file_and_returns_url(tmp_path):
    storage = LocalStorage(base_dir=str(tmp_path / "media"), public_prefix="/media")
    url = storage.save("products/test.svg", b"<svg></svg>")

    assert url == "/media/products/test.svg"
    assert (tmp_path / "media" / "products" / "test.svg").read_bytes() == b"<svg></svg>"


def test_local_storage_rejects_path_traversal(tmp_path):
    storage = LocalStorage(base_dir=str(tmp_path / "media"), public_prefix="/media")
    with pytest.raises(ValidationError):
        storage.save("../../../../etc/passwd.png", b"malicious")


def test_validate_image_upload_accepts_allowed_types():
    for content_type, extension in ALLOWED_IMAGE_CONTENT_TYPES.items():
        assert validate_image_upload(content_type=content_type, size=100) == extension


def test_validate_image_upload_rejects_disallowed_type():
    with pytest.raises(ValidationError):
        validate_image_upload(content_type="text/html", size=100)


def test_validate_image_upload_rejects_oversized_file():
    with pytest.raises(ValidationError):
        validate_image_upload(content_type="image/png", size=MAX_IMAGE_UPLOAD_BYTES + 1)


def test_s3_storage_requires_bucket():
    with pytest.raises(ValueError):
        S3Storage(bucket="", region="us-east-1", access_key_id="x", secret_access_key="y")


def test_s3_storage_save_uploads_and_returns_url():
    storage = S3Storage(bucket="giftaura-media", region="ap-south-1", access_key_id="fake", secret_access_key="fake")
    storage._client = MagicMock()

    url = storage.save("products/test.jpg", b"fake-image-bytes")

    storage._client.put_object.assert_called_once_with(
        Bucket="giftaura-media", Key="products/test.jpg", Body=b"fake-image-bytes"
    )
    assert url == "https://giftaura-media.s3.ap-south-1.amazonaws.com/products/test.jpg"


def test_get_storage_backend_unknown_backend_raises(monkeypatch):
    from app.services import media_service

    monkeypatch.setattr(media_service.settings, "media_backend", "azure-blob")
    with pytest.raises(NotImplementedError):
        get_storage_backend()
