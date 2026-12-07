# SmartFix Troubleshooting Notes

| Symptom | Likely Cause | Resolution |
| --- | --- | --- |
| `503 Service Unavailable` on `/health` | PostgreSQL container/instance is down or `DATABASE_URL` is invalid | Verify `smartfix-db` is running and `DATABASE_URL` credentials match. |
| `401 Unauthorized` on API calls | Missing/expired JWT or mismatched `JWT_SECRET_KEY` | Log in again via `/auth/login`; verify `JWT_SECRET_KEY` is consistent. |
| `403 Forbidden` on `/requests/{id}/assign` | Logged-in user has `Employee` role | Log in with a `Support Engineer` account (`eng201@smartfix.com`). |
| `409 Conflict` on status update | Invalid lifecycle transition (e.g., `Open` -> `Closed`) | Follow `Open -> Assigned -> In Progress -> Resolved -> Closed`. |
| CORS error in browser | Frontend origin missing from `CORS_ORIGINS` | Add frontend URL to `CORS_ORIGINS` in backend environment variables. |
