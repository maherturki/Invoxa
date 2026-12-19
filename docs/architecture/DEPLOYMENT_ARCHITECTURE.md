# Deployment Architecture

## Recommended initial architecture

Use one backend process and one Uvicorn worker on a Linux host or container.
Run the Next.js frontend separately behind HTTPS. Terminate TLS at the reverse
proxy or platform edge. Route `/api` and `/health` to FastAPI and all other paths
to Next.js.

Recommended resources:

- Backend: 2 CPU cores, 2 GB RAM minimum, 4 GB recommended.
- Disk: at least 1 GB for temporary work and browser/cache files.
- Frontend: one Node.js process/container.
- One PDF job concurrently for a low-memory staging host.

This architecture avoids cross-worker session routing and shared persistent
invoice storage. Sessions are process-local and expire after 30 minutes.

## Native fallback

The native fallback runs FastAPI and Next.js directly under Python 3.13 and
Node.js 24. Chromium is installed with `python -m playwright install chromium`.
No Docker requirement is introduced.

## Scaling limitation

Do not run multiple Uvicorn workers with the current SessionStore. Sticky
routing may make a single process reachable through a load balancer, but
cross-restart recovery is not guaranteed. A shared database or cloud object
store is intentionally not proposed.

## HTTPS and proxy requirements

- The production boundary must use HTTPS.
- CORS must contain only explicit production frontend origins.
- Forwarded host and proto headers should be restricted to the trusted reverse
  proxy.
- Uvicorn should use proxy-header handling only where a trusted proxy is
  configured.
