# MGIDSS Security Policy

## Authentication & Sessions
- **Password Hashing:** Argon2id (`pwdlib[argon2]`) with per-user salts.
- **Session Management:** Cryptographically random 32-byte tokens stored only as SHA-256 hashes in `user_sessions` with explicit `expires_at` and `revoked_at` fields.
- **Cookies:** `HttpOnly`, `SameSite=Lax`, `Secure` configurable via `SESSION_COOKIE_SECURE=true` in production HTTPS.
- **CSRF Protection:** Double-submit / custom header validation (`X-CSRF-Token`) on state-changing authenticated requests when cookie auth is used.
- **Login Rate Limiting:** Sliding-window per-IP + per-email rate limiter (`LOGIN_RATE_LIMIT_MAX_ATTEMPTS`, `LOGIN_RATE_LIMIT_WINDOW_SECONDS`).
- **Audit Logging:** All login successes/failures, logouts, and password changes are recorded in `audit_logs`.

## Secrets & Environment
- Secrets are loaded from environment variables (`.env` locally, never committed to Git).
- Error responses never leak stack traces, database credentials, or secret keys.
