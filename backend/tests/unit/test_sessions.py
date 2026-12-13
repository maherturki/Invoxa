import logging
import os
import time

import pytest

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
    assert list(first.directory.iterdir()) == []
    assert list(second.directory.iterdir()) == []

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


def test_expired_session_cleanup_failure_is_logged_without_invoice_content(
    tmp_path,
    monkeypatch,
    caplog,
) -> None:
    store = SessionStore(root=str(tmp_path), ttl_seconds=60)
    session = store.create(
        "private-invoice.xml",
        b"private invoice content",
        InvoiceModel(),
        sample_detection(),
        "valid",
        [],
    )
    session.expires_at = time.time() - 1

    def fail_removal(_directory) -> None:
        raise PermissionError("private invoice content")

    monkeypatch.setattr("app.storage.sessions.shutil.rmtree", fail_removal)
    with caplog.at_level(logging.WARNING):
        with pytest.raises(OSError, match="Expired conversion session data"):
            store.get(session.id)

    assert "PermissionError" in caplog.text
    assert "private invoice content" not in caplog.text
