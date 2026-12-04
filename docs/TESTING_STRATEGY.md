# MGIDSS Testing Strategy

## Automated Test Suites
1. **Backend (`pytest`)**:
   - Location: `backend/tests/`
   - Covers health check, authentication (login, invalid credentials, rate limiting, session expiry, logout, password change, CSRF), and dashboard summary/activity endpoints backed by real SQLAlchemy queries.
2. **Frontend (`vitest` + React Testing Library + TypeScript/Next build)**:
   - Location: `frontend/src/__tests__/`
   - Covers API client behavior, login form validation/submission, and dashboard rendering with real API payload structures.

## Running Tests
- Backend: `cd backend && pytest -v` (or `docker compose exec backend pytest -v`)
- Frontend: `cd frontend && npm test && npm run build`
