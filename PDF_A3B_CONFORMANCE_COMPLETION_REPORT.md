# INVOXA - PDF/A-3B Conformance Completion Report

## Independent result

INVOXA has independently produced and validated a real PDF/A-3B artifact with
veraPDF 1.30.4.

- veraPDF: `1.30.4`
- CLI build: `Built Mon Nov 09 13:38:00 CET 2026`
- Exact profile: `PDF/A-3b validation profile`
- Requested flavour: `3b`
- Result: `PASSED`
- Compliance: `isCompliant="true"`
- Failed rules/checks: `0 / 0`
- PDF SHA-256: `02e8c5995c3a0433a6a784bd57b5a1f3b374e28a3c5b707cf1fa56ddcdafee02`
- XML source SHA-256: `507a03e3c45761c435cf81e4a32097bedb3cb9b724572a9989028a4dfc2c7b51`
- Extracted XML SHA-256: `507a03e3c45761c435cf81e4a32097bedb3cb9b724572a9989028a4dfc2c7b51`
- XML integrity: exact match

Machine-readable evidence:

- [XML report](/D:/Invoxa/backend/tests/artifacts/verapdf/ubl-invoice-verapdf.xml)
- [JSON summary](/D:/Invoxa/backend/tests/artifacts/verapdf/ubl-invoice-verapdf.json)
- [Validated PDF](/D:/Invoxa/backend/tests/artifacts/verapdf/ubl-invoice-pdfa3.pdf)

## veraPDF and licensing

veraPDF 1.30.4 was obtained from the official Maven Central distribution for
the `org.verapdf/apps/cli/1.30.4` artifact and its official SHA-256 was pinned.
The CLI reports dual GPLv3/MPLv2 licensing. A Windows `.bat` wrapper is supplied
at [backend/scripts/verapdf.bat](/D:/Invoxa/backend/scripts/verapdf.bat).

Configure the executable in `.env` or the environment:

```text
VERAPDF_EXECUTABLE=D:\Invoxa\backend\scripts\verapdf.bat
PDF_VERIFICATION_TIMEOUT_SECONDS=60
```

The API uses `--format xml --flavour 3b`. When veraPDF is absent or cannot
execute, verification is `UNSUPPORTED` or `NOT_RUN`; it is never inferred from
generation or ordinary PDF metadata.

## ICC profile

INVOXA bundles the ICC Consortium `sRGB_v4_ICC_preference_displayclass.icc`
profile locally. It does not depend on a Windows system profile.

- Source: <https://www.color.org/srgbprofiles.html>
- License/permission: ICC profile terms recorded in
  [backend/app/pdf_profiles/LICENSE.txt](/D:/Invoxa/backend/app/pdf_profiles/LICENSE.txt)
- SHA-256:
  `F54B145A18E4B12112750E672F1C79CAC9347DC8403DA3955E7F74A352816A21`

Missing files, files shorter than 128 bytes, invalid ICC signatures and
checksum mismatches cause explicit PDF/A-3 generation failure.

## XML attachment

The original source XML bytes are embedded without reconstruction from the
normalized invoice model. For every matrix case, verification independently
extracted the attachment and confirmed its SHA-256 matches the source XML.
The UBL candidate additionally confirms the file is attached through catalog `/AF` with
`/AFRelationship /Alternative` and MIME `/Subtype /text/xml`.

`/F`, `/UF`, `/EF`, `/EmbeddedFiles`, `/Desc`, `/Subtype` and the embedded
stream parameters are present. Session XML remains held only in the active
session store and is deleted with session deletion or expiration.

## Conformance issues found and fixed

The initial independent run found and INVOXA corrected:

1. Missing document trailer `/ID`; generated with pypdf file identifiers.
2. Missing `/F` and `/UF` file-specification keys.
3. Missing MIME subtype on the embedded-file stream and file specification.
4. Incorrect MIME representation; the compliant pypdf PDF name is `/text/xml`.
5. Associated-file linkage was not indirect and did not expose the complete
   file-specification keys.
6. ICC profile dependency was a Windows system profile; replaced with the
   pinned, redistribution-cleared profile above.
7. Verification status contained an execution-error value outside the requested
   API contract; timeout/start/report failures now return `NOT_RUN`.
8. The frontend could label a candidate as PDF/A-3B after generation; it now
   explicitly labels it conformant only for `PASSED` and shows verification
   errors for every non-PASSED status.

## Generated PDF test matrix

| Case | Source / rendering | Pages | veraPDF PDF/A-3B | XML bytes |
|---|---|---:|---:|---:|
| UBL invoice | Official fixture | 4 | Passed | Exact SHA-256 match |
| CII invoice | Official fixture | 3 | Passed | Exact SHA-256 match |
| FatturaPA invoice | Official fixture | 2 | Passed | Exact SHA-256 match |
| KSeF FA(3) invoice | Official fixture | 2 | Passed | Exact SHA-256 match |
| ISDOC invoice | Synthetic fixture | 2 | Passed | Exact SHA-256 match |
| e-SLOG invoice | Official fixture | 1 | Passed | Exact SHA-256 match |
| Facturae invoice | Parser-supported synthetic fixture | 1 | Passed | Exact SHA-256 match |
| Credit note | Official Peppol UBL fixture | 3 | Passed | Exact SHA-256 match |
| Multi-page invoice | Generated 45-line invoice | 4 | Passed | Exact SHA-256 match |
| Unicode/multilingual | Generated French-language rendering with European Unicode | 1 | Passed | Exact SHA-256 match |
| Large invoice | Generated 80-line invoice | 4 | Passed | Exact SHA-256 match |

All 11 candidates were generated with Chromium, wrapped as PDF/A-3B, and
independently validated by veraPDF 1.30.4 using the `PDF/A-3b validation
profile`; every run returned exit code 0 and `isCompliant=true`. The runner also
checks the expected PDF/A-3B profile, document type, pagination requirements,
and extracted XML byte integrity. PDF binaries are generated locally and
ignored by Git; veraPDF XML reports, per-case JSON summaries, and the complete
matrix summary are committed in `backend\tests\artifacts\verapdf\`. Rerun from
the repository root with
`backend\.venv\Scripts\python.exe backend\scripts\verify_pdfa3_matrix.py`.

These results verify the generated PDF/A-3B containers and attachment integrity;
they do not establish profile-specific invoice conformance or Factur-X/ZUGFeRD
hybrid conformance. Do not infer those claims from a PDF/A pass.

## Test results

- Backend suite: `265 passed`
- Focused PDF/A/API suite: `17 passed`
- Independent PDF/A-3B matrix: `11/11 passed` with veraPDF 1.30.4
- Backend Ruff: `All checks passed`
- Frontend Vitest: `22 passed`
- Frontend ESLint: passed
- Frontend production build: passed
- Playwright: `1 passed`

## Git

Existing dirty work was preserved. The existing local changes and this completion
work will be committed locally with author `Maher Turki <maherturki25@gmail.com>`
and no Copilot co-author trailer.

## Remaining limitations

- The matrix covers the listed invoice formats and rendering edge cases, not
  every national profile or all possible source documents.
- National/hybrid profile validation and factur-X/ZUGFeRD profile acceptance
  remain separate, unsupported claims.
- `VERAPDF_EXECUTABLE` must be configured for runtime independent validation.
- Ordinary PDF remains independently available and never silently changes format.
