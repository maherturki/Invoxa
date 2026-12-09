import os
import time

from app.normalization.invoice_model import DetectionResult, InvoiceModel
from app.storage.sessions import SessionStore


def sample_detection() -> DetectionResult:
    return DetectionResult(
        syntax="UBL 2.1",
        confidence="high",
        recognized_syntax=True,
        identified_specification=False,
        identified_profile=False,
        successfully_parsed=True,
    )


def test_sessions_are_isolated_and_expire_with_their_temp_files(tmp_path) -> None:
    store = SessionStore(root=str(tmp_path), ttl_seconds=60)
    first = store.create(
        "first.xml", b"first", InvoiceModel(), sample_detection(), "valid", []
    )
    second = store.create(
        "second.xml", b"second", InvoiceModel(), sample_detection(), "valid", []
    )

    assert first.id != second.id
    assert first.directory != second.directory
    assert first.directory.joinpath("original.bin").read_bytes() == b"first"
    assert second.directory.joinpath("original.bin").read_bytes() == b"second"

    first.expires_at = time.time() - 1
    assert store.get(first.id) is None
    assert not first.directory.exists()
    assert store.get(second.id) is second


def test_stale_session_directories_are_cleaned_without_removing_files(tmp_path) -> None:
    store = SessionStore(root=str(tmp_path), ttl_seconds=60)
    stale = store.root / "stale-session"
    stale.mkdir()
    unrelated = store.root / "unrelated.txt"
    unrelated.write_text("keep")
    os.utime(stale, (0, 0))

    assert store.cleanup_orphans() == 1
    assert not stale.exists()
    assert unrelated.read_text() == "keep"
