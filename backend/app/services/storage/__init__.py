from app.core.config import settings

if settings.storage_backend == "s3":
    from app.services.storage.s3_storage import S3Storage

    storage_service = S3Storage()
else:
    from app.services.storage.local_storage import LocalStorage

    storage_service = LocalStorage()

__all__ = ["storage_service"]
