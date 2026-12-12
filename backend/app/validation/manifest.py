import hashlib
import json
from pathlib import Path
from typing import Literal

ArtifactStatus = Literal[
    "VERIFIED",
    "LICENSE_REVIEW_REQUIRED",
    "SOURCE_UNVERIFIED",
    "CHECKSUM_UNVERIFIED",
    "INCOMPATIBLE",
    "DEPRECATED",
    "UNSUPPORTED",
]

REQUIRED_ARTIFACT_FIELDS = {
    "id",
    "standard",
    "syntax",
    "profile",
    "artifact_type",
    "specification_release",
    "artifact_version",
    "effective_date",
    "source_url",
    "source_tag",
    "source_commit",
    "path",
    "sha256",
    "license_id",
    "license_document",
    "license_status",
    "commercial_use_status",
    "redistribution_status",
    "dependencies",
    "required_engine",
    "document_types",
    "status",
    "verification_date",
}

VALID_STATUSES = {
    "VERIFIED",
    "VERIFIED_LICENSED",
    "LICENSE_REVIEW_REQUIRED",
    "SOURCE_UNVERIFIED",
    "CHECKSUM_UNVERIFIED",
    "INCOMPATIBLE",
    "DEPRECATED",
    "UNSUPPORTED",
}


class ArtifactManifestError(RuntimeError):
    pass


def artifact_root() -> Path:
    return Path(__file__).parent / "artifacts"


def manifest_path() -> Path:
    return Path(__file__).parent / "artifact_manifest.json"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def load_manifest(path: Path | None = None) -> dict:
    source = path or manifest_path()
    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ArtifactManifestError("Validation artifact manifest is invalid.") from exc

    if not isinstance(data, dict) or not isinstance(data.get("artifacts"), list):
        raise ArtifactManifestError("Validation artifact manifest format is invalid.")
    blocked = data.get("blocked_releases", [])
    if not isinstance(blocked, list):
        raise ArtifactManifestError("Blocked releases must be a list.")

    ids: set[str] = set()
    root = artifact_root().resolve()
    for artifact in data["artifacts"]:
        if not isinstance(artifact, dict):
            raise ArtifactManifestError("Artifact manifest entry is invalid.")
        missing = REQUIRED_ARTIFACT_FIELDS - artifact.keys()
        if missing:
            raise ArtifactManifestError(
                f"Artifact manifest entry is missing metadata: {sorted(missing)}"
            )
        artifact_id = artifact["id"]
        if not isinstance(artifact_id, str) or not artifact_id:
            raise ArtifactManifestError("Artifact ID is missing.")
        if artifact_id in ids:
            raise ArtifactManifestError(f"Duplicate artifact ID: {artifact_id}")
        ids.add(artifact_id)
        if artifact["status"] not in VALID_STATUSES:
            raise ArtifactManifestError(
                f"Unknown status for artifact {artifact_id}: {artifact['status']}"
            )
        if not isinstance(artifact["dependencies"], list):
            raise ArtifactManifestError(
                f"Artifact dependencies must be a list: {artifact_id}"
            )
        if not isinstance(artifact["document_types"], list):
            raise ArtifactManifestError(
                f"Artifact document types must be a list: {artifact_id}"
            )
        artifact_path = (root / artifact["path"]).resolve()
        if root not in artifact_path.parents:
            raise ArtifactManifestError(
                f"Artifact path escapes the artifact root: {artifact_id}"
            )

    return data


def find_artifact(artifact_id: str, path: Path | None = None) -> dict:
    manifest = load_manifest(path)
    for artifact in manifest["artifacts"]:
        if artifact["id"] == artifact_id:
            return artifact
    raise ArtifactManifestError(f"Unknown artifact ID: {artifact_id}")


def verify_artifact(
    artifact_id: str,
    path: Path | None = None,
) -> tuple[bool, str | None]:
    artifact = find_artifact(artifact_id, path)
    artifact_path = artifact_root() / artifact["path"]
    if not artifact_path.is_file():
        return False, "missing"
    actual = sha256_file(artifact_path)
    expected = artifact["sha256"]
    if actual != expected.upper():
        return False, "checksum-mismatch"
    return True, None


def verify_artifact_path(
    artifact_path: Path,
    expected_sha256: str,
) -> tuple[bool, str | None]:
    if not artifact_path.is_file():
        return False, "missing"
    actual = sha256_file(artifact_path)
    if actual != expected_sha256.upper():
        return False, "checksum-mismatch"
    return True, None


def select_validation_release(
    syntax: str,
    profile: str | None,
    document_type: str,
    path: Path | None = None,
) -> dict | None:
    if syntax == "UBL" and profile == "EN16931":
        return find_artifact("en16931-ubl-1.3.17", path)
    if syntax in {"CII", "UN/CEFACT CII"} and profile == "EN16931":
        return find_artifact("en16931-cii-1.3.17", path)
    if profile == "XRECHNUNG_CIUS":
        if syntax == "UBL":
            return find_artifact("xrechnung-3.0.2-ubl", path)
        if syntax in {"CII", "UN/CEFACT CII"} and document_type == "Invoice":
            return find_artifact("xrechnung-3.0.2-cii", path)
    return None
