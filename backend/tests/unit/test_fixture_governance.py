import copy
import json
from collections import Counter
from pathlib import Path

import conftest
import pytest
from conftest import (
    OFFICIAL_CLASSIFICATIONS,
    FixtureGovernanceError,
    load_fixture_manifest,
    read_fixture,
)

from app.detection.detector import detect_invoice

pytestmark = pytest.mark.fixture_governance

SYNTAX_BY_FORMAT = {
    "CII": "UN/CEFACT CII",
    "UBL": "UBL",
    "FatturaPA": "FatturaPA",
    "KSeF FA(3)": "KSeF FA(3)",
    "e-SLOG": "e-SLOG",
    "ISDOC": "ISDOC",
    "ebInterface XML": "ebInterface XML",
    "Facturae XML": "Facturae XML",
}


def _context(record: dict, stage: str) -> str:
    return (
        f"format={record['format']} profile={record['profile']} "
        f"version={record['version']} stage={stage} "
        f"fixture={record['path']}"
    )


def test_fixture_manifest_covers_every_asset_and_classifies_provenance() -> None:
    manifest = load_fixture_manifest()
    counts = Counter(item["classification"] for item in manifest["fixtures"])

    assert counts == {
        "official_sample_verified": 15,
        "official_authority_sample": 4,
        "modified_derivative": 4,
        "synthetic": 17,
    }

    matrix_path = Path(__file__).resolve().parents[3] / "docs" / "FIXTURE_COVERAGE_MATRIX.md"
    matrix = matrix_path.read_text(encoding="utf-8")
    for record in manifest["fixtures"]:
        assert f"`{record['path']}`" in matrix, _context(record, "coverage_matrix")


def test_unverified_or_synthetic_fixture_cannot_be_read_as_official_evidence() -> None:
    with pytest.raises(FixtureGovernanceError, match="verified official evidence"):
        read_fixture(
            "synthetic/isdoc/ISDOC-6.0.2-synthetic-invoice.xml",
            require_official=True,
        )

    with pytest.raises(FixtureGovernanceError, match="verified official evidence"):
        read_fixture(
            "official/xrechnung/synthetic/xrechnung-3.0.2-ubl-invoice-cius-positive.xml",
            require_official=True,
        )


def test_unknown_provenance_cannot_be_read_as_official_evidence(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    manifest = copy.deepcopy(load_fixture_manifest())
    target = next(
        item
        for item in manifest["fixtures"]
        if item["id"] == "isdoc-synthetic-invoice"
    )
    target["classification"] = "unknown_provenance"
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    monkeypatch.setattr(conftest, "MANIFEST_PATH", manifest_path)
    conftest.load_fixture_manifest.cache_clear()
    try:
        with pytest.raises(FixtureGovernanceError, match="verified official evidence"):
            read_fixture(target["path"], require_official=True)
    finally:
        conftest.load_fixture_manifest.cache_clear()


def test_official_classification_requires_verified_source_metadata(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    manifest = copy.deepcopy(load_fixture_manifest())
    target = next(item for item in manifest["fixtures"] if item["id"] == "ksef-fa3-positive")
    manifest["sources"][target["source_id"]]["provenance_status"] = "SOURCE_UNVERIFIED"
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    monkeypatch.setattr(conftest, "MANIFEST_PATH", manifest_path)
    conftest.load_fixture_manifest.cache_clear()
    try:
        with pytest.raises(FixtureGovernanceError, match="lacks verified publisher/source"):
            read_fixture(target["path"], require_official=True)
    finally:
        conftest.load_fixture_manifest.cache_clear()


@pytest.mark.parametrize(
    ("mutation", "message"),
    [
        ("duplicate_id", "missing or duplicate fixture ID"),
        ("duplicate_path", "missing or duplicate fixture path"),
        ("unsafe_path", "unsafe path"),
        ("wrong_checksum", "SHA-256 mismatch"),
        ("invalid_source_id", "source record is missing"),
        ("invalid_classification", "unknown provenance classification"),
    ],
)
def test_fixture_manifest_rejects_ambiguous_or_untrusted_entries(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutation: str,
    message: str,
) -> None:
    manifest = copy.deepcopy(load_fixture_manifest())
    first = manifest["fixtures"][0]
    if mutation == "duplicate_id":
        first["id"] = manifest["fixtures"][1]["id"]
    elif mutation == "duplicate_path":
        manifest["fixtures"][1]["path"] = first["path"]
    elif mutation == "unsafe_path":
        first["path"] = "../../outside.xml"
    elif mutation == "invalid_source_id":
        first["source_id"] = []
    elif mutation == "invalid_classification":
        first["classification"] = []
    else:
        first["sha256"] = "0" * 64

    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    monkeypatch.setattr(conftest, "MANIFEST_PATH", manifest_path)
    conftest.load_fixture_manifest.cache_clear()
    try:
        with pytest.raises(FixtureGovernanceError, match=message):
            load_fixture_manifest()
    finally:
        conftest.load_fixture_manifest.cache_clear()


@pytest.mark.detection
def test_every_registered_fixture_has_deterministic_detection_coverage() -> None:
    manifest = load_fixture_manifest()
    for record in manifest["fixtures"]:
        context = _context(record, "detection")
        require_official = record["classification"] in OFFICIAL_CLASSIFICATIONS
        data = read_fixture(record["path"], require_official=require_official)
        detection, _ = detect_invoice(data)

        if record["expected_result"] == "malformed":
            assert detection.profile_resolution.status == "UNRECOGNIZED", context
            continue

        assert detection.syntax == SYNTAX_BY_FORMAT[record["format"]], context
        assert detection.recognized_syntax is True, context
        if record["expected_result"] == "unsupported_profile":
            assert detection.profile_resolution.status == "UNKNOWN_PROFILE", context
            assert detection.profile_resolution.selected_profile is None, context
        elif record["expected_result"] == "ambiguous_placeholder":
            assert detection.profile_resolution.status == "AMBIGUOUS", context
        elif record["expected_result"] == "generic_profile_not_identified":
            assert detection.profile_resolution.status == "UNKNOWN_PROFILE", context


@pytest.mark.detection
def test_malformed_and_unsupported_profile_negative_fixtures() -> None:
    malformed = read_fixture("synthetic/negative/malformed-xml.xml")
    malformed_detection, _ = detect_invoice(malformed)
    assert malformed_detection.profile_resolution.status == "UNRECOGNIZED", (
        "format=UBL profile=Generic UBL version=2.1 stage=detection "
        "fixture=synthetic/negative/malformed-xml.xml"
    )

    unsupported = read_fixture("synthetic/negative/unsupported-ubl-profile.xml")
    unsupported_detection, _ = detect_invoice(unsupported)
    assert unsupported_detection.profile_resolution.status == "UNKNOWN_PROFILE", (
        "format=UBL profile=Unknown vendor profile version=2.1 stage=detection "
        "fixture=synthetic/negative/unsupported-ubl-profile.xml"
    )
    assert unsupported_detection.profile_resolution.selected_profile is None
