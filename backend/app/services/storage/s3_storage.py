import tempfile
from pathlib import Path

import boto3
from fastapi import Response
from fastapi.responses import StreamingResponse

from app.core.config import settings

NO_CACHE_HEADERS = {"Cache-Control": "no-store, no-cache, must-revalidate"}


class S3Storage:
    def __init__(self) -> None:
        self._client = boto3.client(
            "s3",
            endpoint_url=settings.s3_endpoint_url,
            aws_access_key_id=settings.s3_access_key,
            aws_secret_access_key=settings.s3_secret_key,
            region_name=settings.s3_region or None,
        )
        self._bucket = settings.s3_bucket

    def save(self, relative_path: str, data: bytes) -> None:
        self._client.put_object(Bucket=self._bucket, Key=relative_path, Body=data)

    def local_path_for_processing(self, relative_path: str) -> Path:
        obj = self._client.get_object(Bucket=self._bucket, Key=relative_path)
        suffix = Path(relative_path).suffix
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            tmp.write(obj["Body"].read())
            return Path(tmp.name)

    def response_for(self, relative_path: str, media_type: str, filename: str | None = None) -> Response:
        obj = self._client.get_object(Bucket=self._bucket, Key=relative_path)
        headers = dict(NO_CACHE_HEADERS)
        if filename:
            headers["Content-Disposition"] = f'attachment; filename="{filename}"'
        return StreamingResponse(obj["Body"].iter_chunks(), media_type=media_type, headers=headers)
