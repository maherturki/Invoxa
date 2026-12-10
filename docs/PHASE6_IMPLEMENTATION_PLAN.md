# Phase 6 Parsing Expansion Plan

## Initial audit

The worktree is clean on `main`. The backend currently has three directly
dispatched parser functions: UBL, CII, and FatturaPA. The registry lists
several profile names, but its free-form status values are not exposed through
the conversion API. Detection uses broad XML text searches, and parser field
lookups frequently search the entire document by local element name. That can
associate a buyer value with the seller, misidentify a profile from unrelated
text, and omit repeated or nested source values.

The normalized model already uses `Decimal` for monetary values and includes
adjustments, supporting documents, and unmapped fields, but the parsers do not
consistently populate them. The temporary session retains the uploaded source.
The PDF template already escapes invoice content and can render unmapped fields.
Existing automated coverage is 13 backend tests, with one inline UBL
conversion/PDF fixture and no official profile-conformance fixtures. Baseline
pytest, Ruff lint, and Ruff formatting checks pass.

## First implementation tranche

This is an incremental tranche, not a claim of EU-wide parsing support.

1. Define a typed parser-adapter interface and explicit capability/validation
   status vocabulary. Keep syntax parsing and profile recognition separate.
2. Replace text-scanning detection with secure XML-root, namespace, and
   profile-identifier inspection. Report a profile/version only when the
   source carries evidence for it; do not infer a country from arbitrary text.
3. Improve the UBL, CII, and FatturaPA adapters using parent-scoped paths,
   retaining repeated payments, references, adjustments, and unmapped source
   values without changing source text or monetary precision.
4. Add an ebInterface 6.1 adapter. The current version and publisher-maintained
   sample files are linked by the WKO/AUSTRIAPRO source. Keep support scoped to
   that namespace/version and leave older ebInterface versions unsupported
   until separately tested.
5. Add an additive API capability status and a distinct validation level.
   Preserve existing conversion outcome fields for compatibility and update
   the frontend to show parsing capability without implying conformance.
6. Add focused parser/API/PDF regression tests, including malformed XML,
   missing optional fields, multiple lines/payments, Unicode, source-value
   preservation, and unknown fields. Test PDF output using the existing
   Playwright renderer.
7. Update the support matrix, supported-formats page, architecture/API docs,
   and README to describe only behavior backed by code and tests.

## Explicitly deferred

KSeF FA(3), Facturae, Finvoice, TEAPPSXML, OIOUBL, EHF, SI-UBL/NLCIUS,
Svefaktura, ISDOC, e-SLOG, HR CIUS/eRačun, RO_CIUS, CIUS-PT, and other national
profiles remain unsupported unless an individual adapter, official version
evidence, and repeatable fixtures are added in a later tranche. Shared UBL/CII
syntax parsing does not imply support for those profiles. No XSD/Schematron
validation engine, external service, database, or alternate PDF engine will be
added.

## Completion gates

- Unknown and malformed inputs fail safely; no profile is guessed from
  arbitrary invoice text.
- Parsing tests demonstrate correct party scoping, decimal preservation, and
  visibility of unmodeled content.
- API and frontend distinguish parser capability from validation status.
- Existing backend and frontend tests plus lint/build checks pass.
- Documentation and registry status match observed implementation; unsupported
  country formats remain explicitly unsupported.
