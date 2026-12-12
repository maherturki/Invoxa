import hashlib
import json
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path, PureWindowsPath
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
ArtifactRuntimeState = Literal[
    "AVAILABLE",
    "BLOCKED_LICENSE_REVIEW",
    "BLOCKED_MISSING_PROVENANCE",
    "BLOCKED_CHECKSUM_FAILURE",
    "BLOCKED_MISSING_ARTIFACT",
    "UNSUPPORTED_VERSION",
    "DISABLED",
]


@dataclass(frozen=True)
class ArtifactAccess:
    artifact_id: str
    state: ArtifactRuntimeState
    reason: str | None
    path: Path | None
    version: str | None
    sha256: str | None
    artifact: dict | None

    @property
    def available(self) -> bool:
        return self.state == "AVAILABLE"


BLOCKED_STATUS_REASONS = {
    "LICENSE_REVIEW_REQUIRED": (
        "license or redistribution terms have not been cleared"
    ),
    "SOURCE_UNVERIFIED": "release source provenance is not verified",
    "CHECKSUM_UNVERIFIED": "artifact checksum has not been verified",
    "INCOMPATIBLE": "artifact is marked incompatible",
    "DEPRECATED": "artifact release is deprecated",
    "UNSUPPORTED": "artifact release is unsupported",
}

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


def _safe_artifact_path(root: Path, value: object, artifact_id: str) -> Path:
    if not isinstance(value, str) or not value.strip():
        raise ArtifactManifestError(
            f"Artifact path is missing or invalid: {artifact_id}"
        )
    windows_path = PureWindowsPath(value)
    if Path(value).is_absolute() or windows_path.is_absolute() or windows_path.drive:
        raise ArtifactManifestError(f"Artifact path must be relative: {artifact_id}")
    if ".." in re.split(r"[\\/]", value):
        raise ArtifactManifestError(f"Artifact path traverses its root: {artifact_id}")
    resolved = (root / value).resolve()
    if root not in resolved.parents:
        raise ArtifactManifestError(
            f"Artifact path escapes the artifact root: {artifact_id}"
        )
    return resolved


def load_manifest(path: Path | None = None) -> dict:
    source = path or manifest_path()
    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ArtifactManifestError("Validation artifact manifest is invalid.") from exc

    if not isinstance(data, dict):
        raise ArtifactManifestError("Validation artifact manifest format is invalid.")
    if (
        not isinstance(data.get("manifest_version"), str)
        or data["manifest_version"] not in {"1.0", "1.1"}
        or not isinstance(data.get("artifacts"), list)
    ):
        raise ArtifactManifestError("Validation artifact manifest format is invalid.")
    blocked = data.get("blocked_releases", [])
    if not isinstance(blocked, list):
        raise ArtifactManifestError("Blocked releases must be a list.")
    external_dependencies = data.get("external_dependencies", [])
    if not isinstance(external_dependencies, list):
        raise ArtifactManifestError("External dependencies must be a list.")

    ids: set[str] = set()
    external_ids: set[str] = set()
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
        if not isinstance(artifact["status"], str) or artifact["status"] not in VALID_STATUSES:
            raise ArtifactManifestError(
                f"Unknown status for artifact {artifact_id}: {artifact['status']}"
            )
        dependencies = artifact["dependencies"]
        runtime_dependencies = artifact.get("runtime_dependencies", [])
        if (
            not isinstance(dependencies, list)
            or any(not isinstance(item, str) for item in dependencies)
            or len(dependencies) != len(set(dependencies))
            or not isinstance(runtime_dependencies, list)
            or any(not isinstance(item, str) for item in runtime_dependencies)
            or not set(runtime_dependencies).issubset(dependencies)
        ):
            raise ArtifactManifestError(
                f"Artifact dependencies must be a list: {artifact_id}"
            )
        if not isinstance(artifact["document_types"], list):
            raise ArtifactManifestError(
                f"Artifact document types must be a list: {artifact_id}"
            )
        _safe_artifact_path(root, artifact["path"], artifact_id)
        if artifact["license_document"] is not None:
            _safe_artifact_path(
                root,
                artifact["license_document"],
                f"{artifact_id} license document",
            )
        checksum = artifact["sha256"]
        if checksum is not None and (
            not isinstance(checksum, str) or re.fullmatch(r"[A-Fa-f0-9]{64}", checksum) is None
        ):
            raise ArtifactManifestError(
                f"Artifact checksum is invalid: {artifact_id}"
            )
    for dependency in external_dependencies:
        if not isinstance(dependency, dict):
            raise ArtifactManifestError("External dependency entry is invalid.")
        dependency_id = dependency.get("id")
        if (
            not isinstance(dependency_id, str)
            or not dependency_id
            or dependency_id in external_ids
            or dependency_id in ids
        ):
            raise ArtifactManifestError(
                f"External dependency ID is missing or duplicated: {dependency_id}"
            )
        external_ids.add(dependency_id)
        status = dependency.get("status")
        if not isinstance(status, str) or status not in {
            "VERIFIED",
            "LICENSE_REVIEW_REQUIRED",
        }:
            raise ArtifactManifestError(
                f"External dependency status is invalid: {dependency_id}"
            )
        license_document = dependency.get("license_document")
        if license_document is not None:
            _safe_artifact_path(
                root, license_document, f"{dependency_id} license document"
            )
    for artifact in data["artifacts"]:
        for dependency in artifact["dependencies"]:
            if dependency not in ids and dependency not in external_ids:
                raise ArtifactManifestError(
                    f"Unknown dependency {dependency} for artifact {artifact['id']}"
                )
    blocked_ids: set[str] = set()
    for release in blocked:
        if not isinstance(release, dict):
            raise ArtifactManifestError("Blocked release entry is invalid.")
        release_id = release.get("id")
        if not isinstance(release_id, str) or not release_id:
            raise ArtifactManifestError("Blocked release ID is missing.")
        if release_id in blocked_ids or release_id in ids or release_id in external_ids:
            raise ArtifactManifestError(f"Duplicate blocked release ID: {release_id}")
        blocked_ids.add(release_id)

    return data


def find_artifact(artifact_id: str, path: Path | None = None) -> dict:
    manifest = load_manifest(path)
    for artifact in manifest["artifacts"]:
        if artifact["id"] == artifact_id:
            return artifact
    raise ArtifactManifestError(f"Unknown artifact ID: {artifact_id}")


def _inspect_external_dependency(
    dependency_id: str,
    dependency: dict,
) -> ArtifactAccess:
    if dependency["status"] == "LICENSE_REVIEW_REQUIRED" or (
        dependency.get("license_status") != "VERIFIED_LICENSED"
        or dependency.get("commercial_use_status") != "LICENSED"
        or dependency.get("redistribution_status") != "VERIFIED"
    ):
        return ArtifactAccess(
            dependency_id, "BLOCKED_LICENSE_REVIEW",
            dependency.get("block_reason")
            or "external dependency licensing has not been cleared",
            None, dependency.get("source_tag"), None, dependency,
        )
    source_url = dependency.get("source_url")
    source_tag = dependency.get("source_tag")
    source_commit = dependency.get("source_commit")
    source_pinned = source_tag or source_commit
    license_document = dependency.get("license_document")
    if (
        not isinstance(source_url, str)
        or not source_url.startswith(("https://", "http://"))
        or not (isinstance(source_pinned, str) and source_pinned)
        or not isinstance(dependency.get("license_id"), str)
        or not dependency["license_id"]
        or not isinstance(license_document, str)
        or dependency.get("runtime_loaded") is not False
    ):
        return ArtifactAccess(
            dependency_id, "BLOCKED_MISSING_PROVENANCE",
            "external dependency source, revision, license document, or bundled-only status is missing",
            None, source_tag, None, dependency,
        )
    license_path = _safe_artifact_path(
        artifact_root().resolve(),
        license_document,
        f"{dependency_id} license document",
    )
    if not license_path.is_file():
        return ArtifactAccess(
            dependency_id, "BLOCKED_MISSING_PROVENANCE",
            "external dependency license document is missing",
            license_path, source_tag, None, dependency,
        )
    return ArtifactAccess(dependency_id, "AVAILABLE", None, None, source_tag, None, dependency)


def inspect_artifact(
    artifact_id: str,
    *,
    expected_version: str | None = None,
    expected_path: Path | None = None,
    expected_sha256: str | None = None,
    path: Path | None = None,
    _manifest: dict | None = None,
    _ancestors: frozenset[str] = frozenset(),
) -> ArtifactAccess:
    manifest = _manifest if _manifest is not None else load_manifest(path)
    if artifact_id in _ancestors:
        return ArtifactAccess(
            artifact_id, "BLOCKED_MISSING_PROVENANCE",
            "artifact dependency cycle detected",
            None, expected_version, expected_sha256, None,
        )
    artifact = next(
        (item for item in manifest["artifacts"] if item["id"] == artifact_id),
        None,
    )
    if artifact is None:
        return ArtifactAccess(
            artifact_id=artifact_id,
            state="BLOCKED_MISSING_PROVENANCE",
            reason="artifact identity is absent from the manifest",
            path=None,
            version=None,
            sha256=None,
            artifact=None,
        )

    root = artifact_root().resolve()
    artifact_path = _safe_artifact_path(root, artifact["path"], artifact_id)
    version = artifact.get("artifact_version")
    checksum = artifact.get("sha256")
    if expected_version is not None and version != expected_version:
        return ArtifactAccess(
            artifact_id, "UNSUPPORTED_VERSION",
            f"requested artifact version {expected_version}; manifest pins {version}",
            artifact_path, version, checksum, artifact,
        )
    if expected_path is not None and artifact_path != expected_path.resolve():
        return ArtifactAccess(
            artifact_id, "BLOCKED_MISSING_PROVENANCE",
            "runtime path does not match the manifest path",
            artifact_path, version, checksum, artifact,
        )
    if expected_sha256 is not None and (
        not isinstance(checksum, str)
        or checksum.upper() != expected_sha256.upper()
    ):
        return ArtifactAccess(
            artifact_id, "BLOCKED_CHECKSUM_FAILURE",
            "runtime checksum does not match the manifest checksum",
            artifact_path, version, checksum, artifact,
        )

    status = artifact["status"]
    if status in {"DEPRECATED", "INCOMPATIBLE"}:
        return ArtifactAccess(
            artifact_id, "DISABLED",
            BLOCKED_STATUS_REASONS[status],
            artifact_path, version, checksum, artifact,
        )
    if status == "UNSUPPORTED":
        return ArtifactAccess(
            artifact_id, "UNSUPPORTED_VERSION",
            BLOCKED_STATUS_REASONS[status],
            artifact_path, version, checksum, artifact,
        )
    if status == "LICENSE_REVIEW_REQUIRED":
        return ArtifactAccess(
            artifact_id, "BLOCKED_LICENSE_REVIEW",
            BLOCKED_STATUS_REASONS[status],
            artifact_path, version, checksum, artifact,
        )
    if status == "CHECKSUM_UNVERIFIED":
        return ArtifactAccess(
            artifact_id, "BLOCKED_CHECKSUM_FAILURE",
            BLOCKED_STATUS_REASONS[status],
            artifact_path, version, checksum, artifact,
        )
    if status not in {"VERIFIED", "VERIFIED_LICENSED"}:
        return ArtifactAccess(
            artifact_id, "BLOCKED_MISSING_PROVENANCE",
            BLOCKED_STATUS_REASONS.get(status, status),
            artifact_path, version, checksum, artifact,
        )
    if (
        artifact["license_status"] != "VERIFIED_LICENSED"
        or artifact["commercial_use_status"] != "LICENSED"
        or artifact["redistribution_status"] != "VERIFIED"
    ):
        clearance = ", ".join(
            f"{field}={artifact[field]}"
            for field in (
                "license_status",
                "commercial_use_status",
                "redistribution_status",
            )
        )
        return ArtifactAccess(
            artifact_id, "BLOCKED_LICENSE_REVIEW",
            f"runtime license clearance is incomplete ({clearance})",
            artifact_path, version, checksum, artifact,
        )

    source_url = artifact.get("source_url")
    source_pinned = artifact.get("source_tag") or artifact.get("source_commit")
    license_document = artifact.get("license_document")
    if (
        not isinstance(source_url, str)
        or not source_url.startswith(("https://", "http://"))
        or not isinstance(source_pinned, str)
        or not source_pinned
        or not isinstance(artifact.get("license_id"), str)
        or not artifact["license_id"]
        or not isinstance(license_document, str)
    ):
        return ArtifactAccess(
            artifact_id, "BLOCKED_MISSING_PROVENANCE",
            "source URL, pinned source revision, license identifier, or license document is missing",
            artifact_path, version, checksum, artifact,
        )
    license_path = _safe_artifact_path(root, license_document, f"{artifact_id} license document")
    if not license_path.is_file():
        return ArtifactAccess(
            artifact_id, "BLOCKED_MISSING_PROVENANCE",
            "the manifest license document is missing",
            artifact_path, version, checksum, artifact,
        )
    if not artifact_path.is_file():
        return ArtifactAccess(
            artifact_id, "BLOCKED_MISSING_ARTIFACT",
            "the pinned artifact file is missing",
            artifact_path, version, checksum, artifact,
        )
    try:
        actual_checksum = sha256_file(artifact_path)
    except OSError:
        return ArtifactAccess(
            artifact_id, "BLOCKED_MISSING_ARTIFACT",
            "the pinned artifact file could not be read",
            artifact_path, version, checksum, artifact,
        )
    if not isinstance(checksum, str) or actual_checksum != checksum.upper():
        return ArtifactAccess(
            artifact_id, "BLOCKED_CHECKSUM_FAILURE",
            "artifact SHA-256 does not match the manifest",
            artifact_path, version, checksum, artifact,
        )
    runtime_dependencies = set(artifact.get("runtime_dependencies", []))
    external_dependencies = {
        item["id"]: item for item in manifest.get("external_dependencies", [])
    }
    for dependency in artifact["dependencies"]:
        if dependency in external_dependencies:
            dependency_access = _inspect_external_dependency(
                dependency, external_dependencies[dependency]
            )
        elif dependency in runtime_dependencies:
            dependency_access = inspect_artifact(
                dependency,
                path=path,
                _manifest=manifest,
                _ancestors=_ancestors | {artifact_id},
            )
        else:
            continue
        if not dependency_access.available:
            return ArtifactAccess(
                artifact_id,
                dependency_access.state,
                (
                    f"dependency {dependency} is {dependency_access.state}: "
                    f"{dependency_access.reason}"
                ),
                artifact_path,
                version,
                checksum,
                artifact,
            )
    return ArtifactAccess(
        artifact_id, "AVAILABLE", None, artifact_path, version, checksum, artifact
    )


def inspect_artifact_path(
    artifact_path: Path,
    *,
    expected_version: str,
    expected_sha256: str | None = None,
) -> ArtifactAccess:
    target = artifact_path.resolve()
    root = artifact_root().resolve()
    if root not in target.parents:
        return ArtifactAccess(
            str(artifact_path), "BLOCKED_MISSING_PROVENANCE",
            "runtime path is outside the artifact root",
            None, expected_version, expected_sha256, None,
        )
    manifest = load_manifest()
    for artifact in manifest["artifacts"]:
        pinned_path = _safe_artifact_path(root, artifact["path"], artifact["id"])
        if pinned_path == target:
            return inspect_artifact(
                artifact["id"],
                expected_version=expected_version,
                expected_path=target,
                expected_sha256=expected_sha256,
            )
    return ArtifactAccess(
        str(artifact_path), "BLOCKED_MISSING_PROVENANCE",
        "runtime artifact path is not registered in the manifest",
        target, expected_version, expected_sha256, None,
    )


def verify_artifact(
    artifact_id: str,
    path: Path | None = None,
    *,
    expected_version: str | None = None,
) -> tuple[bool, str | None]:
    access = inspect_artifact(
        artifact_id,
        expected_version=expected_version,
        path=path,
    )
    return access.available, (
        None if access.available else f"{access.state}: {access.reason}"
    )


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
    requested_artifact_version: str | None = None,
) -> dict | None:
    selected = None
    if syntax == "UBL" and profile == "EN16931":
        selected = find_artifact("en16931-ubl-1.3.17", path)
    elif syntax in {"CII", "UN/CEFACT CII"} and profile == "EN16931":
        selected = find_artifact("en16931-cii-1.3.17", path)
    elif profile == "XRECHNUNG_CIUS":
        if syntax == "UBL":
            selected = find_artifact("xrechnung-3.0.2-ubl", path)
        elif syntax in {"CII", "UN/CEFACT CII"} and document_type == "Invoice":
            selected = find_artifact("xrechnung-3.0.2-cii", path)
    if (
        selected is not None
        and requested_artifact_version is not None
        and selected["artifact_version"] != requested_artifact_version
    ):
        return None
    return selected


def select_peppol_release(
    as_of: date,
    path: Path | None = None,
) -> dict | None:
    candidates = []
    for release in load_manifest(path)["blocked_releases"]:
        if release.get("standard") != "Peppol BIS Billing 3.0":
            continue
        selection_date = release.get("selection_date")
        if not isinstance(selection_date, str):
            continue
        try:
            selected_from = date.fromisoformat(selection_date)
        except ValueError:
            continue
        if selected_from <= as_of:
            candidates.append((selected_from, release))
    return max(candidates, key=lambda item: item[0])[1] if candidates else None
