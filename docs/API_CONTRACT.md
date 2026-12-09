# API Contract

## Health endpoint

`GET /health`

Response:

```json
{"status": "ok"}
```

No secrets or environment details are exposed.

## Planned conversion endpoints

### Create conversion

`POST /api/conversions`

Send multipart field `file`. The response contains:

- `session_id`
- detection evidence
- normalized source-preserving invoice data
- validation status and findings

### Read conversion

`GET /api/conversions/{session_id}`

### Generate PDF

`POST /api/conversions/{session_id}/pdf`

JSON body:

```json
{"language":"en"}
```

Returns `application/pdf` with `no-store` cache headers. Supported PDF languages are `en`, `fr`, `de`, `it`, and `nl`.

### Delete conversion

`DELETE /api/conversions/{session_id}`

All conversion responses are temporary and expire after the configured session TTL.
