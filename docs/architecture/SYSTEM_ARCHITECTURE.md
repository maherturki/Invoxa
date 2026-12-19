# System Architecture

## Components

- Next.js frontend in `frontend/`.
- FastAPI backend in `backend/app/`.
- Temporary per-request file processing.
- Independent invoice preview and PDF preview features.
- No application database or permanent object storage.

## Processing boundaries

Detection, parsing, normalization, validation, and rendering are separate modules. Format implementations remain isolated behind profile-specific registries.

## Temporary lifecycle

Uploads are accepted in memory or in a secure temporary directory, processed, returned to the browser, and deleted. Abandoned jobs and temporary files require cleanup policies.
