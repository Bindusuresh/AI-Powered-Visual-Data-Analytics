# Roles and permissions

Member 2 (Milestone 3). The API authorises by role; the React client sends the
signed-in user's role in the `X-User-Role` header on every request.

| Role | Permissions |
| --- | --- |
| Admin | every permission below |
| Business Analyst | dataset:read, dataset:write, analytics:read, visualization:read, ml:run, ai:use, report:read, report:export, settings:view |
| Manager | dataset:read, analytics:read, visualization:read, report:read, report:export |
| Viewer | dataset:read, report:read |

## Enforced routes

| Route | Permission |
| --- | --- |
| `POST /api/agent/chat` | ai:use |
| `POST /api/intelligence/anomalies*`, `POST /api/intelligence/explain*` | ai:use |
| `GET/POST /api/reports*` | report:read |
| `POST /api/reports/export.csv` | report:export |
| `GET /api/settings/status` | settings:view |
| `POST /api/ml/train` | ml:run |

A role without the permission gets `403` with a message naming the permission.
An unknown role gets `400`. When no header is sent the API assumes
`DEFAULT_USER_ROLE` (Business Analyst by default), so a direct curl or the
Swagger UI keeps working.

## Endpoints

- `GET /api/auth/roles` - every role with its permissions
- `GET /api/auth/me` - the role on this request and what it may do

This is authorisation, not authentication: there is no password, session or
token behind the header. Wiring a real identity provider would mean resolving
the role from a signed token in `backend/app/core/security.py:parse_role`; the
route enforcement above stays the same.
