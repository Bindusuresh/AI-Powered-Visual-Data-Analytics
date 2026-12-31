# Roles, permissions and sign-in

Member 2 (Milestone 3, extended with real authentication). The API authorises
by role, and the role comes from the signed-in account: the React client sends
a session token, never a role.

## Demo accounts

Seeded on first start into `data/insight360.db` (see
`backend/app/database/models.py`):

| Role | Username | Password |
| --- | --- | --- |
| Admin | `admin` | `Admin@123` |
| Business Analyst | `analyst` | `Analyst@123` |
| Manager | `manager` | `Manager@123` |
| Viewer | `viewer` | `Viewer@123` |

## Roles and permissions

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
A request with no token, or with a token that is expired, revoked or unknown,
gets `401` with `WWW-Authenticate: Bearer`.

## Sign-in flow

| Endpoint | What it does |
| --- | --- |
| `POST /api/auth/login` | `{"username", "password"}` -> `{access_token, token_type, expires_at, user}` |
| `POST /api/auth/logout` | invalidates the token on the request |
| `GET /api/auth/me` | the signed-in account, its role and permissions |
| `POST /api/auth/password` | `{"current_password", "new_password"}`; signs out the account's other sessions |
| `GET /api/auth/roles` | the role catalogue (public) |

```bash
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/api/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"admin","password":"Admin@123"}' | python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')

curl -s http://127.0.0.1:8000/api/auth/me -H "Authorization: Bearer $TOKEN"
curl -s http://127.0.0.1:8000/api/settings/status -H "Authorization: Bearer $TOKEN"
```

## How it is stored

- `users` - one row per account: username, full name, email, role, and the
  argon2id password hash. Nothing reversible is stored.
- `sessions` - the SHA-256 digest of each issued token, its owner, expiry and
  revocation time. A copy of the database file cannot be replayed as a login.

`backend/app/core/security.py` holds the permission matrix and the middleware;
`backend/app/services/user_store.py` owns users and sessions;
`backend/app/api/auth.py` exposes the endpoints above.
