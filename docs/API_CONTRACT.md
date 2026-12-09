# API Contract

## Health endpoint

`GET /health`

Response:

```json
{"status": "ok"}
```

No secrets or environment details are exposed.

## Conversion endpoints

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

Returns real PDF bytes as `application/pdf` with `no-store` cache headers.
Supported presentation languages are `en`, `fr`, `de`, `it`, and `nl`; these
translate static labels only. Unsupported languages return 422, expired
sessions return 404, and rendering timeouts return 504.

### Delete conversion

`DELETE /api/conversions/{session_id}`

All conversion responses are temporary and expire after the configured session TTL.
