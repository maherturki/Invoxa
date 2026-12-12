# Profile Resolution

The conversion response includes `detection.profile_resolution`, a deterministic
resolution result built alongside the existing syntax detection. Parser dispatch
continues to use `detection.parser_adapter`; this model does not replace or
simplify existing format parsers, validation stages, or PDF rendering.

## Resolution data

The resolution contains:

- A status describing identification and implementation scope.
- An optional selected profile and zero or more profile candidates.
- Syntax, format, jurisdiction, specification, profile, version/release, and
  document type for each candidate where established.
- Original source identifiers, including UBL `CustomizationID` and `ProfileID`,
  CII `GuidelineID`, root namespace, and format-specific version fields.
- Evidence strings and a confidence value.
- A reason when identification is incomplete, ambiguous, or unsupported.

UBL/CII syntax alone does not establish a country. Profile identifiers are
matched exactly where the runtime supports exact identifiers. When a profile
identifier is unknown, the original value is retained and no known profile is
selected.

## Statuses

| Status | Meaning |
|---|---|
| `IDENTIFIED_SUPPORTED` | The profile was identified and a parser adapter exists. This does not mean profile rules or legal compliance were validated. |
| `IDENTIFIED_NOT_IMPLEMENTED` | The profile was identified, but a profile-specific parser implementation is not available. |
| `AMBIGUOUS` | Evidence is incomplete or conflicting. Candidates are returned and none is selected. |
| `UNSUPPORTED_VERSION` | A format/profile family was identified, but the supplied version is not implemented. No nearest-version fallback occurs. |
| `GENERIC_SYNTAX` | UBL/CII or another syntax is recognized, but no national/specification profile was confirmed. |
| `UNKNOWN_PROFILE` | A profile identifier was supplied but is not recognized. It is not treated as a supported profile. |
| `UNRECOGNIZED` | No supported invoice syntax was identified, including malformed XML. |

Confidence describes identification evidence, not document validity or
compliance. A generic syntax result has low profile-resolution confidence even
when the syntax detector is confident about the XML namespace.

## Overlap handling and preservation

- EN 16931, Peppol, XRechnung, Factur-X/ZUGFeRD, NLCIUS/SI-UBL, RO_CIUS,
  FatturaPA, KSeF, and Facturae retain their exact recognized identifiers.
- Peppol UBL identification requires the recognized customization and process
  identifiers. Incomplete or conflicting evidence yields candidates rather
  than a selected profile.
- An EN 16931 customization identifier paired with a Peppol process identifier
  is conflicting evidence and remains ambiguous.
- Factur-X/ZUGFeRD identification does not infer a country from the shared CII
  syntax or profile family.
- Generic UBL/CII remains parseable through its existing adapter. An unknown
  profile identifier does not turn it into a recognized national profile.
- EN 16931 Schematron rules are selected only when profile evidence identifies
  EN 16931 or a supported profile that inherits those rules. Generic UBL/CII
  syntax alone does not trigger an EN 16931 validation stage.
- Existing validation statuses remain separate. A profile identification or
  parser-supported status must not be presented as a compliance badge.

The API response exposes this model on the detection object. The UI displays
the resolution state, reason, confidence, and ambiguous candidates without
claiming compliance.
