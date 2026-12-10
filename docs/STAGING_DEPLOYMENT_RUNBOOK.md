# Staging Deployment Runbook

## 1. Prerequisites

- Python 3.13
- Node.js 24
- Chromium installed through Playwright
- HTTPS reverse proxy or staging platform TLS
- Synthetic XML/PDF test files only

## 2. Backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[dev]"
.venv\Scripts\python.exe -m playwright install chromium
Copy-Item .env.production.example .env
uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 1
```

Set `CORS_ORIGINS` and `TEMP_ROOT` before startup.

## 3. Frontend

```powershell
cd frontend
npm ci
npm run build
npm run start
```

Set `NEXT_PUBLIC_API_BASE_URL` to the staging backend origin.

## 4. Health and smoke checks

1. Check `GET /health`.
2. Upload one UBL XML, one CII XML and one FatturaPA XML.
3. Verify UBL/CII stages and unsupported national stages.
4. Generate PDF with all five supported languages.
5. Read and delete each session.
6. Verify expired sessions return 404.
7. Confirm temporary directories are removed.

## 5. HTTPS and CORS

Configure exact HTTPS frontend origins in `CORS_ORIGINS`. Do not use `*` or
localhost origins in production.

## 6. Rollback

- Stop the frontend/backend release.
- Verify active sessions have expired or are deleted.
- Restore the previous release artifacts.
- Re-run `/health` and one PDF smoke test.

## 7. Shutdown

Stop the frontend first. Then stop FastAPI and confirm no active conversion
sessions remain in the temporary root.
