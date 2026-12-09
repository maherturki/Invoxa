import shutil
import tempfile
import threading
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path

from app.normalization.invoice_model import DetectionResult, InvoiceModel


@dataclass
class ConversionSession:
    id: str
    directory: Path
    created_at: float
    expires_at: float
    filename: str
    original_data: bytes
    invoice: InvoiceModel
    detection: DetectionResult
    validation_status: str
    findings: list[dict] = field(default_factory=list)
    pdf_data: bytes | None = None


class SessionStore:
    def __init__(self, root: str | None = None, ttl_seconds: int = 1800) -> None:
        base = root or tempfile.gettempdir()
        self.root = Path(base) / "invoxa"
        self.root.mkdir(parents=True, exist_ok=True)
        self.ttl_seconds = ttl_seconds
        self.sessions: dict[str, ConversionSession] = {}
        self.lock = threading.Lock()

    def create(
        self,
        filename: str,
        original_data: bytes,
        invoice: InvoiceModel,
        detection: DetectionResult,
        validation_status: str,
        findings: list[dict],
    ) -> ConversionSession:
        session_id = uuid.uuid4().hex
        directory = Path(tempfile.mkdtemp(prefix=f"{session_id}-", dir=self.root))
        now = time.time()
        session = ConversionSession(
            id=session_id,
            directory=directory,
            created_at=now,
            expires_at=now + self.ttl_seconds,
            filename=filename,
            original_data=original_data,
            invoice=invoice,
            detection=detection,
            validation_status=validation_status,
            findings=findings,
        )
        with self.lock:
            self.sessions[session_id] = session
        (directory / "original.bin").write_bytes(original_data)
        return session

    def get(self, session_id: str) -> ConversionSession | None:
        now = time.time()
        with self.lock:
            session = self.sessions.get(session_id)
            if session and session.expires_at <= now:
                self.sessions.pop(session_id, None)
                shutil.rmtree(session.directory, ignore_errors=True)
                return None
            return session

    def delete(self, session_id: str) -> bool:
        with self.lock:
            session = self.sessions.pop(session_id, None)
        if not session:
            return False
        shutil.rmtree(session.directory, ignore_errors=True)
        return True

    def cleanup_expired(self) -> int:
        expired: list[str] = []
        now = time.time()
        with self.lock:
            for session_id, session in self.sessions.items():
                if session.expires_at <= now:
                    expired.append(session_id)
            for session_id in expired:
                session = self.sessions.pop(session_id)
                shutil.rmtree(session.directory, ignore_errors=True)
        return len(expired)
