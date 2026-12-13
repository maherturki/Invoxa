import hashlib
import shutil
import tempfile
import threading
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path

from app.normalization.invoice_model import DetectionResult, InvoiceModel
from app.validation.models import ValidationResult


@dataclass
class ConversionSession:
    id: str
    directory: Path
    created_at: float
    expires_at: float
    filename: str
    invoice: InvoiceModel
    detection: DetectionResult
    validation_status: str
    findings: list[dict] = field(default_factory=list)
    validation: ValidationResult | None = None
    source_xml: bytes | None = None
    source_xml_sha256: str | None = None
    source_xml_filename: str | None = None


class SessionStore:
    def __init__(self, root: str | None = None, ttl_seconds: int = 1800) -> None:
        base = root or tempfile.gettempdir()
        self.root = Path(base) / "invoxa"
        self.root.mkdir(parents=True, exist_ok=True)
        self.ttl_seconds = ttl_seconds
        self.sessions: dict[str, ConversionSession] = {}
        self.lock = threading.Lock()
        self.cleanup_orphans()

    def create(
        self,
        filename: str,
        original_data: bytes,
        invoice: InvoiceModel,
        detection: DetectionResult,
        validation_status: str,
        findings: list[dict],
        validation: ValidationResult | None = None,
        source_xml: bytes | None = None,
    ) -> ConversionSession:
        session_id = uuid.uuid4().hex
        directory = Path(tempfile.mkdtemp(prefix=f"{session_id}-", dir=self.root))
        now = time.time()
        if source_xml is None:
            source_xml = original_data if original_data.lstrip().startswith(b"<") else None
        session = ConversionSession(
            id=session_id,
            directory=directory,
            created_at=now,
            expires_at=now + self.ttl_seconds,
            filename=filename,
            invoice=invoice,
            detection=detection,
            validation_status=validation_status,
            findings=findings,
            validation=validation,
            source_xml=source_xml,
            source_xml_sha256=(
                hashlib.sha256(source_xml).hexdigest() if source_xml is not None else None
            ),
            source_xml_filename=f"{Path(filename).stem[:80] or 'invoice'}.xml",
        )
        with self.lock:
            self.sessions[session_id] = session
        return session

    def get(self, session_id: str) -> ConversionSession | None:
        now = time.time()
        with self.lock:
            session = self.sessions.get(session_id)
            if session and session.expires_at <= now:
                self.sessions.pop(session_id, None)
                try:
                    shutil.rmtree(session.directory)
                except (FileNotFoundError, OSError):
                    pass
                return None
            return session

    def delete(self, session_id: str) -> bool:
        with self.lock:
            session = self.sessions.pop(session_id, None)
        if not session:
            return False
        try:
            shutil.rmtree(session.directory)
        except (FileNotFoundError, OSError):
            pass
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
                try:
                    shutil.rmtree(session.directory)
                except (FileNotFoundError, OSError):
                    pass
        return len(expired)

    def cleanup_orphans(self) -> int:
        removed = 0
        now = time.time()
        for directory in self.root.iterdir():
            if not directory.is_dir():
                continue
            try:
                expired = directory.stat().st_mtime + self.ttl_seconds <= now
            except FileNotFoundError:
                continue
            if expired:
                try:
                    shutil.rmtree(directory)
                    removed += 1
                except (FileNotFoundError, OSError):
                    continue
        return removed
