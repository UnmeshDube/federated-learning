# API surface

Open /docs on any web service for its FastAPI schema. GET /api/info returns
public site and catalog information. POST /api/login takes role and password.
Use the returned bearer token for POST /api/{action}. Send a JSON object
even for empty commands. Sessions last four hours. logout expires the token.

| Access | Actions |
|---|---|
| Signed-in | status, logout |
| Office admin | create, refresh, start, pause, stop, rollback |
| Hospital | train, predict, accept, decline, toggle, budget |

The audit action returns at most 200 recent service events for local hospital
admins or the office admin. Researchers and viewers cannot retrieve this log.

Study commands use run for the study ID. create accepts model, steps, rounds,
roster, noise, pretrain, target and fault. predict takes four normalized inputs
and an optional run. Internal POST /work requires mutual TLS. Do not use
internal ports for browser access. HTTP 401 indicates an expired or invalid
session, 403 an unauthorized action, 409 a conflict, 422 invalid input.
