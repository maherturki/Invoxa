import json

import pytest

from app.validation.manifest import (
    ArtifactManifestError,
    load_manifest,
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
    ubl = select_validation_release("UBL", None, "Invoice")
    cii = select_validation_release("CII", None, "Invoice")
    xrechnung = select_validation_release("UBL", "XRECHNUNG_CIUS", "Invoice")
    unknown = select_validation_release("UBL", "UNKNOWN_PROFILE", "Invoice")

    assert ubl["id"] == "en16931-ubl-1.3.17"
    assert cii["id"] == "en16931-cii-1.3.17"
    assert xrechnung["id"] == "xrechnung-3.0.2-ubl"
    assert unknown is None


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
