import threading
import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.conversions import router as conversions_router

app = FastAPI(
    title="INVOXA API",
    description="Temporary electronic-invoice rendering API.",
    version="0.1.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type"],
)
app.include_router(conversions_router)


def cleanup_sessions() -> None:
    while True:
        time.sleep(300)
        from app.api.routes.conversions import store

        store.cleanup_expired()


cleanup_thread = threading.Thread(
    target=cleanup_sessions,
    name="invoxa-session-cleanup",
    daemon=True,
)
cleanup_thread.start()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
