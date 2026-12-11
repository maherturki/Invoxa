from typing import Literal

from app.normalization.invoice_model import (
    CapabilityStatus,
    ProfileCandidate,
    ProfileResolution,
    ProfileResolutionStatus,
)


def resolve_profile(
    *,
    syntax: str,
    country: str | None,
    format_name: str | None,
    specification: str | None,
    profile: str | None,
    version: str | None,
    document_type: str | None,
    confidence: Literal["high", "medium", "low"],
    recognized_syntax: bool,
    identified_specification: bool,
    identified_profile: bool,
    capability_status: CapabilityStatus,
    parser_adapter: str | None,
    identifiers: dict[str, str],
    evidence: list[str],
    status_override: ProfileResolutionStatus | None = None,
    ambiguous_candidates: list[ProfileCandidate] | None = None,
) -> ProfileResolution:
    resolved_evidence = evidence + [
        f"{name}={value}" for name, value in sorted(identifiers.items())
    ]
    profile_version = (
        None if specification == "Factur-X/ZUGFeRD" else version
    )
    resolution_details = {
        "syntax": syntax,
        "format": format_name,
        "country": country,
        "specification": specification,
        "version": profile_version,
        "document_type": document_type,
    }
    supported = parser_adapter is not None and capability_status != "NOT_SUPPORTED"
    candidate_status = (
        "IDENTIFIED_SUPPORTED" if supported else "IDENTIFIED_NOT_IMPLEMENTED"
    )
    candidate = ProfileCandidate(
        syntax=syntax,
        format=format_name,
        country=country,
        specification=specification,
        profile=profile,
        version=profile_version,
        document_type=document_type,
        implementation_status=candidate_status,
        evidence=resolved_evidence.copy(),
        reason=(
            "A parser adapter is registered; profile identification does not imply "
            "profile-rule or legal compliance."
            if supported
            else "The profile is identified, but no parser implementation is registered."
        ),
    )

    if ambiguous_candidates:
        return ProfileResolution(
            status="AMBIGUOUS",
            **resolution_details,
            candidates=ambiguous_candidates,
            identifiers=identifiers,
            confidence="medium",
            evidence=resolved_evidence,
            reason="Profile identifiers conflict or required identifiers are incomplete.",
        )

    if status_override == "UNSUPPORTED_VERSION":
        candidate.implementation_status = "UNSUPPORTED_VERSION"
        candidate.reason = "The identifier names a version not implemented by this runtime."
        return ProfileResolution(
            status="UNSUPPORTED_VERSION",
            **resolution_details,
            profile=profile,
            candidates=[candidate],
            identifiers=identifiers,
            confidence=confidence,
            evidence=resolved_evidence,
            reason=candidate.reason,
        )

    if status_override is not None:
        if status_override == "IDENTIFIED_NOT_IMPLEMENTED":
            candidate.implementation_status = "IDENTIFIED_NOT_IMPLEMENTED"
            candidate.reason = (
                "The profile variant is identified, but it is not implemented."
            )
        return ProfileResolution(
            status=status_override,
            **resolution_details,
            profile=profile if status_override.startswith("IDENTIFIED_") else None,
            selected_profile=candidate if status_override.startswith("IDENTIFIED_") else None,
            candidates=[candidate],
            identifiers=identifiers,
            confidence=confidence,
            evidence=resolved_evidence,
            reason=candidate.reason,
        )

    if identified_specification or identified_profile:
        return ProfileResolution(
            status=candidate_status,
            **resolution_details,
            profile=profile,
            selected_profile=candidate,
            candidates=[candidate],
            identifiers=identifiers,
            confidence=confidence,
            evidence=resolved_evidence,
            reason=candidate.reason,
        )

    unknown_identifier = (
        identifiers.get("customization_id")
        or identifiers.get("guideline_id")
        or identifiers.get("profile_id")
    )
    if recognized_syntax and unknown_identifier:
        unknown = ProfileCandidate(
            syntax=syntax,
            profile=unknown_identifier,
            document_type=document_type,
            implementation_status="IDENTIFIED_NOT_IMPLEMENTED",
            evidence=resolved_evidence.copy(),
            reason="An unrecognized profile identifier was preserved; no known profile was selected.",
        )
        return ProfileResolution(
            status="UNKNOWN_PROFILE",
            **resolution_details,
            candidates=[unknown],
            identifiers=identifiers,
            confidence="low",
            evidence=resolved_evidence,
            reason=unknown.reason,
        )

    status: ProfileResolutionStatus = (
        "GENERIC_SYNTAX" if recognized_syntax else "UNRECOGNIZED"
    )
    return ProfileResolution(
        status=status,
        **resolution_details,
        identifiers=identifiers,
        confidence="low",
        evidence=resolved_evidence,
        reason=(
            "Syntax is recognized, but no national or specification profile was confirmed."
            if recognized_syntax
            else "No supported invoice syntax was identified."
        ),
    )
