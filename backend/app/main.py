import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.conversions import router as conversions_router
from app.api.routes.conversions import store
from app.core.config import settings
from app.rendering.pdf_generator import pdf_renderer


async def cleanup_sessions() -> None:
    while True:
        await asyncio.sleep(300)
        store.cleanup_expired()
        store.cleanup_orphans()


@asynccontextmanager
async def lifespan(_: FastAPI):
    await pdf_renderer.start()
    cleanup_task = asyncio.create_task(cleanup_sessions())
    try:
        yield
    finally:
        cleanup_task.cancel()
        try:
            await cleanup_task
        except asyncio.CancelledError:
            pass
        await pdf_renderer.close()


app = FastAPI(
    title="INVOXA API",
    description="Temporary electronic-invoice rendering API.",
    version="0.1.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type"],
)
app.include_router(conversions_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
