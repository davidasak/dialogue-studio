from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import export, generation, projects, voices
from app.core.config import settings

app = FastAPI(title="Dialogue-to-Audio & Subtitle Generator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(projects.router)
app.include_router(voices.router)
app.include_router(generation.router)
app.include_router(export.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
