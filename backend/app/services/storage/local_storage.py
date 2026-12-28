from pathlib import Path

from fastapi import Response
from fastapi.responses import FileResponse

from app.core.config import settings

NO_CACHE_HEADERS = {"Cache-Control": "no-store, no-cache, must-revalidate"}


class LocalStorage:
    def save(self, relative_path: str, data: bytes) -> None:
        path = settings.storage_path / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def local_path_for_processing(self, relative_path: str) -> Path:
        return settings.storage_path / relative_path

    def response_for(self, relative_path: str, media_type: str, filename: str | None = None) -> Response:
        path = settings.storage_path / relative_path
        headers = dict(NO_CACHE_HEADERS)
        if filename:
            headers["Content-Disposition"] = f'attachment; filename="{filename}"'
        return FileResponse(path, media_type=media_type, headers=headers)
