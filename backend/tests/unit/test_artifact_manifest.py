import json
from datetime import date

import pytest

from app.validation.manifest import (
    ArtifactManifestError,
    inspect_artifact,
    inspect_artifact_path,
    load_manifest,
    select_peppol_release,
    select_validation_release,
    verify_artifact,
    verify_artifact_path,
)


def test_manifest_loads_and_contains_unique_ids(tmp_path) -> None:
    manifest = load_manifest()
    ids = [artifact["id"] for artifact in manifest["artifacts"]]

    assert len(ids) == len(set(ids))
    assert "en16931-ubl-1.3.17" in ids
    assert "xrechnung-3.0.2-ubl" in ids


def test_peppol_release_selection_respects_mandatory_transition() -> None:
    current = select_peppol_release(date(2026, 12, 12))
    before_transition = select_peppol_release(date(2027, 2, 21))
    future = select_peppol_release(date(2027, 2, 22))

    assert current is not None
    assert current["specification_release"] == "3.0.22"
    assert current["published_date"] == "2026-11-04"
    assert current["selection_date"] == "2026-11-04"
    assert current["effective_date"] is None
    assert current["mandatory_from"] is None
    assert before_transition is not None
    assert before_transition["specification_release"] == "3.0.22"
    assert future is not None
    assert future["specification_release"] == "3.1.0"
    assert future["selection_date"] == "2027-02-22"
    assert future["mandatory_from"] == "2027-02-22"


def test_manifest_rejects_missing_required_metadata(tmp_path) -> None:
    path = tmp_path / "manifest.json"
    path.write_text(
        json.dumps(
            {
                "manifest_version": "1.0",
                "artifacts": [{"id": "broken"}],
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(ArtifactManifestError):
        load_manifest(path)


@pytest.mark.parametrize("unsafe_path", ["../outside.xsd", "C:\\outside.xsd"])
def test_manifest_rejects_unsafe_paths(tmp_path, unsafe_path) -> None:
    path = tmp_path / "manifest.json"
    manifest = load_manifest()
    manifest["artifacts"][0]["path"] = unsafe_path
    path.write_text(json.dumps(manifest), encoding="utf-8")

    with pytest.raises(ArtifactManifestError):
        load_manifest(path)


def test_manifest_rejects_duplicate_ids(tmp_path) -> None:
    path = tmp_path / "manifest.json"
    base = load_manifest()
    artifact = dict(base["artifacts"][0])
    path.write_text(
        json.dumps(
            {
                "manifest_version": "1.0",
                "artifacts": [artifact, artifact],
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(ArtifactManifestError):
        load_manifest(path)


def test_checksum_mismatch_is_reported(tmp_path) -> None:
    changed = tmp_path / "changed.xslt"
    changed.write_text("<stylesheet/>", encoding="utf-8")

    valid, reason = verify_artifact_path(
        changed,
        "0000000000000000000000000000000000000000000000000000000000000000",
    )

    assert valid is False
    assert reason == "checksum-mismatch"


def test_release_selection_is_explicit() -> None:
    ubl = select_validation_release("UBL", "EN16931", "Invoice")
    cii = select_validation_release("CII", "EN16931", "Invoice")
    xrechnung = select_validation_release("UBL", "XRECHNUNG_CIUS", "Invoice")
    unknown = select_validation_release("UBL", "UNKNOWN_PROFILE", "Invoice")
    mismatched_version = select_validation_release(
        "UBL", "EN16931", "Invoice", requested_artifact_version="1.3.16"
    )

    assert ubl["id"] == "en16931-ubl-1.3.17"
    assert cii["id"] == "en16931-cii-1.3.17"
    assert xrechnung["id"] == "xrechnung-3.0.2-ubl"
    assert unknown is None
    assert mismatched_version is None


def test_available_artifact_requires_pinned_identity_and_version() -> None:
    access = inspect_artifact(
        "ksef-fa3-1-0e-main",
        expected_version="1-0E",
    )
    wrong_version = inspect_artifact(
        "ksef-fa3-1-0e-main",
        expected_version="1-0F",
    )

    assert access.state == "AVAILABLE"
    assert access.sha256 is not None
    assert wrong_version.state == "UNSUPPORTED_VERSION"


def test_runtime_path_and_checksum_must_match_manifest() -> None:
    artifact = inspect_artifact("ksef-fa3-1-0e-main")
    wrong_path = inspect_artifact(
        "ksef-fa3-1-0e-main",
        expected_path=artifact.path.parent / "other.xsd",
    )
    wrong_checksum = inspect_artifact(
        "ksef-fa3-1-0e-main",
        expected_sha256="0" * 64,
    )
    outside_root = inspect_artifact_path(
        artifact.path.parent.parent / "outside.xsl",
        expected_version="1",
    )

    assert wrong_path.state == "BLOCKED_MISSING_PROVENANCE"
    assert wrong_checksum.state == "BLOCKED_CHECKSUM_FAILURE"
    assert outside_root.state == "BLOCKED_MISSING_PROVENANCE"


def test_license_review_artifact_is_blocked() -> None:
    access = inspect_artifact("ubl21-invoice-xsd")

    assert access.state == "BLOCKED_LICENSE_REVIEW"
    assert access.reason


def test_wrong_checksum_is_blocked(tmp_path) -> None:
    manifest = load_manifest()
    ksef = next(
        artifact
        for artifact in manifest["artifacts"]
        if artifact["id"] == "ksef-fa3-1-0e-main"
    )
    ksef["sha256"] = "0" * 64
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")

    access = inspect_artifact("ksef-fa3-1-0e-main", path=path)

    assert access.state == "BLOCKED_CHECKSUM_FAILURE"


def test_missing_provenance_is_blocked(tmp_path) -> None:
    manifest = load_manifest()
    ksef = next(
        artifact
        for artifact in manifest["artifacts"]
        if artifact["id"] == "ksef-fa3-1-0e-main"
    )
    ksef["source_tag"] = None
    ksef["source_commit"] = None
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")

    access = inspect_artifact("ksef-fa3-1-0e-main", path=path)

    assert access.state == "BLOCKED_MISSING_PROVENANCE"


def test_missing_artifact_is_blocked(tmp_path) -> None:
    manifest = load_manifest()
    ksef = next(
        artifact
        for artifact in manifest["artifacts"]
        if artifact["id"] == "ksef-fa3-1-0e-main"
    )
    ksef["path"] = "ksef/1-0E/missing.xsd"
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")

    access = inspect_artifact("ksef-fa3-1-0e-main", path=path)

    assert access.state == "BLOCKED_MISSING_ARTIFACT"


def test_missing_artifact_is_not_verified(tmp_path) -> None:
    missing = tmp_path / "missing.xsd"

    valid, reason = verify_artifact_path(
        missing,
        "0000000000000000000000000000000000000000000000000000000000000000",
    )

    assert valid is False
    assert reason == "missing"


def test_peppol_3_1_0_is_recorded_as_blocked() -> None:
    manifest = load_manifest()
    blocked = manifest.get("blocked_releases", [])
    peppol = next(release for release in blocked if release["id"] == "peppol-bis-3.1.0")

    assert peppol["source_tag"] == "3.1.0"
    assert peppol["status"] == "LICENSE_REVIEW_REQUIRED"
    assert peppol["redistribution_status"] == "LICENSE_REVIEW_REQUIRED"


def test_isdoc_6_0_2_artifacts_are_pinned_and_verified() -> None:
    for artifact_id in (
        "isdoc-invoice-6.0.2-xsd",
        "isdoc-invoice-dsig-6.0.2-xsd",
        "isdoc-xmldsig-core",
        "isdoc-6.0.2-schematron",
    ):
        assert verify_artifact(artifact_id) == (True, None)
