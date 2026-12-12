import hashlib
import json
import re
from functools import lru_cache
from pathlib import Path, PureWindowsPath

import pytest

FIXTURE_ROOT = Path(__file__).parent / "fixtures"
MANIFEST_PATH = FIXTURE_ROOT / "fixture_manifest.json"
OFFICIAL_CLASSIFICATIONS = {
    "official_authority_sample",
    "official_sample_verified",
}
VERIFIED_SOURCE_STATUSES = {
    "SOURCE_ATTRIBUTION_VERIFIED",
    "SOURCE_AND_UPSTREAM_CHECKSUM_VERIFIED",
}
ALLOWED_CLASSIFICATIONS = OFFICIAL_CLASSIFICATIONS | {
    "synthetic",
    "modified_derivative",
    "unknown_provenance",
}
ALLOWED_STAGES = {
    "detection",
    "parser",
    "xsd",
    "schematron",
    "code_list",
    "business_rules",
    "country_rules",
    "normalized_model",
    "pdf",
}
ALLOWED_EXPECTED_RESULTS = {
    "positive",
    "warning",
    "identified_validation_unsupported",
    "generic_profile_not_identified",
    "ambiguous_placeholder",
    "positive_synthetic",
    "positive_synthetic_derivative",
    "malformed",
    "unsupported_profile",
    "country_specific_failure",
}


class FixtureGovernanceError(ValueError):
    pass


def _safe_fixture_path(value: object, fixture_id: str) -> Path:
    if not isinstance(value, str) or not value:
        raise FixtureGovernanceError(
            f"fixture={fixture_id} stage=fixture_integrity has an invalid path"
        )
    windows_path = PureWindowsPath(value)
    if (
        Path(value).is_absolute()
        or windows_path.is_absolute()
        or windows_path.drive
        or ".." in re.split(r"[\\/]", value)
    ):
        raise FixtureGovernanceError(
            f"fixture={fixture_id} stage=fixture_integrity has an unsafe path"
        )
    resolved = (FIXTURE_ROOT / value).resolve()
    if FIXTURE_ROOT.resolve() not in resolved.parents:
        raise FixtureGovernanceError(
            f"fixture={fixture_id} stage=fixture_integrity escapes fixture root"
        )
    return resolved


@lru_cache(maxsize=1)
def load_fixture_manifest() -> dict:
    try:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise FixtureGovernanceError(
            "fixture manifest cannot be read; stage=fixture_integrity"
        ) from exc
    if (
        not isinstance(manifest, dict)
        or manifest.get("manifest_version") != "1.0"
        or not isinstance(manifest.get("sources"), dict)
        or not isinstance(manifest.get("fixtures"), list)
    ):
        raise FixtureGovernanceError(
            "fixture manifest schema is invalid; stage=fixture_integrity"
        )

    fixture_ids: set[str] = set()
    fixture_paths: set[str] = set()
    records_by_path: dict[str, dict] = {}
    sources = manifest["sources"]
    required_source_fields = {
        "publisher",
        "source_url",
        "release",
        "source_revision",
        "retrieved_at",
        "license_status",
        "usage_status",
        "provenance_status",
    }
    for record in manifest["fixtures"]:
        fixture_id = record.get("id") if isinstance(record, dict) else None
        context = (
            f"format={record.get('format', 'unknown')} "
            f"profile={record.get('profile', 'unknown')} "
            f"version={record.get('version', 'unknown')} "
            f"stage=fixture_integrity fixture={fixture_id or 'unknown'}"
            if isinstance(record, dict)
            else "stage=fixture_integrity fixture=unknown"
        )
        if (
            not isinstance(fixture_id, str)
            or not fixture_id
            or fixture_id in fixture_ids
        ):
            raise FixtureGovernanceError(f"{context}: missing or duplicate fixture ID")
        fixture_ids.add(fixture_id)
        fixture_path = record.get("path")
        if not isinstance(fixture_path, str) or fixture_path in fixture_paths:
            raise FixtureGovernanceError(f"{context}: missing or duplicate fixture path")
        fixture_paths.add(fixture_path)
        records_by_path[fixture_path] = record
        source_id = record.get("source_id")
        if not isinstance(source_id, str) or source_id not in sources:
            raise FixtureGovernanceError(f"{context}: source record is missing")
        classification = record.get("classification")
        if (
            not isinstance(classification, str)
            or classification not in ALLOWED_CLASSIFICATIONS
        ):
            raise FixtureGovernanceError(f"{context}: unknown provenance classification")
        if (
            not isinstance(record.get("sha256"), str)
            or re.fullmatch(r"[A-Fa-f0-9]{64}", record["sha256"]) is None
        ):
            raise FixtureGovernanceError(f"{context}: SHA-256 is missing or malformed")
        stages = record.get("stages")
        if (
            not isinstance(stages, list)
            or not stages
            or any(
                not isinstance(stage, str) or stage not in ALLOWED_STAGES
                for stage in stages
            )
        ):
            raise FixtureGovernanceError(f"{context}: stage coverage is invalid")
        expected_result = record.get("expected_result")
        if (
            not isinstance(expected_result, str)
            or expected_result not in ALLOWED_EXPECTED_RESULTS
        ):
            raise FixtureGovernanceError(f"{context}: expected result is invalid")

        source = sources[source_id]
        if (
            not isinstance(source, dict)
            or not required_source_fields.issubset(source)
            or not isinstance(source.get("publisher"), str)
            or not source["publisher"]
            or not isinstance(source.get("release"), str)
            or not source["release"]
            or source.get("source_url") is not None
            and not isinstance(source.get("source_url"), str)
            or source.get("source_revision") is not None
            and not isinstance(source.get("source_revision"), str)
            or not isinstance(source.get("license_status"), str)
            or not source["license_status"]
            or not isinstance(source.get("usage_status"), str)
            or not source["usage_status"]
            or not isinstance(source.get("provenance_status"), str)
            or not source["provenance_status"]
            or source.get("retrieved_at") is not None
            and not isinstance(source.get("retrieved_at"), str)
        ):
            raise FixtureGovernanceError(f"{context}: source metadata is incomplete")
        for field in ("format", "profile", "version", "document_type"):
            if not isinstance(record.get(field), str) or not record[field]:
                raise FixtureGovernanceError(
                    f"{context}: {field} metadata is missing"
                )
        upstream_checksum_verified = record.get("upstream_checksum_verified")
        if upstream_checksum_verified is not None and not isinstance(
            upstream_checksum_verified, bool
        ):
            raise FixtureGovernanceError(
                f"{context}: upstream checksum evidence is invalid"
            )
        if classification in OFFICIAL_CLASSIFICATIONS:
            if (
                not isinstance(source.get("source_url"), str)
                or not source["source_url"].startswith("https://")
                or source.get("provenance_status") not in VERIFIED_SOURCE_STATUSES
            ):
                raise FixtureGovernanceError(
                    f"{context}: official evidence lacks verified publisher/source"
                )
        elif (
            source["source_url"] is not None
            and not source["source_url"].startswith(("https://", "http://"))
        ):
            raise FixtureGovernanceError(
                f"{context}: source URL must use HTTP(S)"
            )
        if classification == "modified_derivative":
            modifications = record.get("modifications")
            derived_from = record.get("derived_from")
            if (
                not isinstance(modifications, list)
                or not modifications
                or not isinstance(derived_from, str)
            ):
                raise FixtureGovernanceError(
                    f"{context}: derivative source or modifications are not recorded"
                )

        path = _safe_fixture_path(fixture_path, fixture_id)
        if not path.is_file():
            raise FixtureGovernanceError(f"{context}: fixture file is missing")
        actual = hashlib.sha256(path.read_bytes()).hexdigest().upper()
        if actual != record["sha256"].upper():
            raise FixtureGovernanceError(
                f"{context}: SHA-256 mismatch expected={record['sha256']} actual={actual}"
            )

    for record in manifest["fixtures"]:
        if record["classification"] == "modified_derivative":
            parent = records_by_path.get(record["derived_from"])
            if (
                parent is None
                or parent["classification"] not in OFFICIAL_CLASSIFICATIONS
            ):
                raise FixtureGovernanceError(
                    f"format={record['format']} profile={record['profile']} "
                    f"version={record['version']} stage=fixture_provenance "
                    f"fixture={record['path']}: derivative does not reference "
                    "a registered official source fixture"
                )

    actual_paths = {
        path.relative_to(FIXTURE_ROOT).as_posix()
        for path in FIXTURE_ROOT.rglob("*.xml")
        if path.is_file()
    }
    if fixture_paths != actual_paths:
        missing = sorted(actual_paths - fixture_paths)
        stale = sorted(fixture_paths - actual_paths)
        raise FixtureGovernanceError(
            "fixture inventory differs from manifest; "
            f"stage=fixture_integrity unregistered={missing} missing_files={stale}"
        )
    return manifest


def read_fixture(path: str, *, require_official: bool = False) -> bytes:
    manifest = load_fixture_manifest()
    record = next(
        (item for item in manifest["fixtures"] if item.get("path") == path),
        None,
    )
    if record is None:
        raise FixtureGovernanceError(
            f"stage=fixture_integrity fixture={path}: fixture is not registered"
        )
    if require_official:
        source = manifest["sources"][record["source_id"]]
        if (
            record["classification"] not in OFFICIAL_CLASSIFICATIONS
            or source.get("provenance_status") not in VERIFIED_SOURCE_STATUSES
        ):
            raise FixtureGovernanceError(
                f"format={record['format']} profile={record['profile']} "
                f"version={record['version']} stage=fixture_provenance "
                f"fixture={path}: verified official evidence is required"
            )
    fixture_path = _safe_fixture_path(path, record["id"])
    data = fixture_path.read_bytes()
    actual = hashlib.sha256(data).hexdigest().upper()
    if actual != record["sha256"].upper():
        raise FixtureGovernanceError(
            f"format={record['format']} profile={record['profile']} "
            f"version={record['version']} stage=fixture_integrity "
            f"fixture={path}: SHA-256 changed after manifest validation"
        )
    return data


@pytest.fixture(scope="session", autouse=True)
def enforce_fixture_manifest():
    try:
        load_fixture_manifest()
    except FixtureGovernanceError as exc:
        pytest.fail(str(exc), pytrace=False)
