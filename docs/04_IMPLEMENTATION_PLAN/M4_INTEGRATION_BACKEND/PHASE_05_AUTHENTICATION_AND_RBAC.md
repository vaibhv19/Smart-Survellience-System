# Phase 05 — Authentication and RBAC

**Document ID:** `M4-PHASE-05`  
**Track:** M4 — Integration / Backend / System Engineer (Vaibhav)
**Estimated Duration:** Days 15–18 (Stage 3 Master Timeline)  
**Deliverables:** Bcrypt password hashing, JWT Bearer token generation, `POST /auth/login` and `GET /auth/me` endpoints, Role-Based Access Control (RBAC) dependency guards (`ADMIN`, `OPERATOR`, `SECURITY`, `FACULTY`), and security unit tests.

---

## 1. Phase Objective
Implement cryptographic authentication and Role-Based Access Control (RBAC) on the backend adhering to `BACKEND_API_SPEC.md` Section 2. This phase creates the user credential validation pipeline, issues signed JSON Web Tokens (JWT) using HS256, provides FastAPI dependency guards (`require_admin`, `require_operator`, `require_faculty`) to protect sensitive routes, enforces 8-hour token expiration, and ensures that passwords are never stored or compared in plaintext.

---

## 2. Why This Phase Exists
A surveillance platform contains sensitive visual recordings of educational campus grounds. Allowing unrestricted access to live video feeds or violation records violates student privacy standards. Furthermore:
- Proctors, security guards, and faculty have distinct roles:
  - `ADMIN` (Chief Proctor / IT Admin): Full administrative authority. Can configure camera zones, alter rules, manage users, and review incidents.
  - `OPERATOR` / `SECURITY` (Campus Security Guard): Operational surveillance authority. Can monitor live feeds, view violation logs, and submit review determinations (`CONFIRMED`, `DISMISSED`). Forbidden from altering rule configurations (`/rules`).
  - `FACULTY` (Academic Dean / Viewer): Informational read-only authority. Can view dashboard KPIs, incident history, and analytics reports. Forbidden from submitting review determinations or editing rules.
  - `STUDENT`: No login permitted. Students are never authorized users.
- Frontend role restrictions are purely visual; the backend is the sole authoritative enforcement boundary for data security.

---

## 3. Prerequisites
- Completion of Phase 02 (Application Foundation) and Phase 03 (Database Implementation).
- Authentication contracts from [Backend API Specification (`BACKEND_API_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md) Section 2.

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** None.
- **M2 Dependency (Tracking & Rule Engine):** None.
- **M3 Dependency (Frontend / Dashboard):** M3 `AuthContext` consumes `/auth/login` and sends Bearer tokens.
- **External & System Dependencies:** `passlib[bcrypt]`, `python-jose[cryptography]`.

---

## 5. Inputs
- Login request schema from `BACKEND_API_SPEC.md` Section 2.1:
  ```json
  {
    "username": "chief_proctor",
    "password": "SecurePassword123!"
  }
  ```
- Successful authentication response:
  ```json
  {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "expires_in_seconds": 28800,
    "user": {
      "user_id": "usr_001",
      "username": "chief_proctor",
      "full_name": "Prof. R. K. Sharma",
      "role": "ADMIN"
    }
  }
  ```

---

## 6. Detailed Implementation Tasks

### 6.1 Cryptographic Utilities (`app/core/security.py`)
Implement password hashing and JWT token management:
```python
from passlib.context import CryptContext
from jose import jwt, JWTError
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(seconds=settings.ACCESS_TOKEN_EXPIRE_SECONDS))
    to_encode.update({"exp": expire, "iat": datetime.now(timezone.utc)})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
```

### 6.2 Authentication Route Handlers (`app/api/v1/endpoints/auth.py`)
Implement login and profile endpoints:
- `POST /api/v1/auth/login`:
  - Validates `username` and `password`.
  - Queries `User` model by username.
  - If user not found or `verify_password()` is `False`, returns HTTP 401 with standard error JSON: `{ "error_code": "INVALID_CREDENTIALS", "message": "Invalid username or password" }`.
  - Generates JWT containing `sub=user.user_id`, `role=user.role`, `username=user.username`.
  - Returns access token, expiration window (28,800 seconds), and user profile.
- `GET /api/v1/auth/me`:
  - Returns the authenticated user's profile.

### 6.3 RBAC Dependency Guards (`app/api/deps.py`)
Implement dependency injection guards for FastAPI routes:
```python
from fastapi import Depends, status, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.exceptions import AppException
from app.db.session import get_db
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise AppException("INVALID_TOKEN", "Could not validate credentials", status.HTTP_401_UNAUTHORIZED)
    except JWTError:
        raise AppException("INVALID_TOKEN", "Could not validate credentials", status.HTTP_401_UNAUTHORIZED)
        
    user = db.query(User).filter(User.user_id == user_id, User.is_active == True).first()
    if not user:
        raise AppException("USER_NOT_FOUND", "User account inactive or deleted", status.HTTP_401_UNAUTHORIZED)
    return user

def require_role(allowed_roles: list[str]):
    def role_checker(current_user: User = Depends(get_current_user)):
        if current_user.role not in allowed_roles:
            raise AppException("FORBIDDEN", f"Role '{current_user.role}' lacks required permissions", status.HTTP_403_FORBIDDEN)
        return current_user
    return role_checker

# Role-Based Access Control Guards
require_admin = require_role(["ADMIN"])
require_operator = require_role(["ADMIN", "OPERATOR", "SECURITY"])
require_faculty = require_role(["ADMIN", "OPERATOR", "SECURITY", "FACULTY"])
```

### 6.4 Route Protection Matrix
- **Admin Only (`require_admin`):**
  - `POST /api/v1/rules/zones` (Zone creation & parameter updates)
  - `POST /api/v1/cameras` (Camera provisioning)
- **Operator & Admin (`require_operator`):**
  - `PATCH /api/v1/violations/{id}/review` (Triage actions: Confirm, Dismiss, Investigate)
  - `GET /api/v1/cameras` (Live stream monitoring)
- **All Staff (`require_faculty`):**
  - `GET /api/v1/violations` (Incident history)
  - `GET /api/v1/violations/{id}` (Incident detail)
  - `GET /api/v1/statistics/overview` (Dashboard statistics)
  - `GET /api/v1/rules` (Rule viewing)

---

## 7. Expected Technical Outputs
1. Cryptographic hashing utilities and JWT encoder/decoder.
2. `POST /auth/login` and `GET /auth/me` endpoints matching `BACKEND_API_SPEC.md`.
3. RBAC dependency guards enforcing `ADMIN`, `OPERATOR`, `SECURITY`, and `FACULTY` permission boundaries.
4. Comprehensive unit test suite covering authentication success and failure states.

---

## 8. Files, Modules, and Components Created or Modified
- `backend/app/core/security.py`
- `backend/app/api/deps.py`
- `backend/app/api/v1/endpoints/auth.py`
- `backend/app/schemas/auth.py`
- `backend/tests/api/test_auth.py`

---

## 9. Data and API Requirements
- `POST /api/v1/auth/login` (Public)
- `GET /api/v1/auth/me` (Authenticated)

---

## 10. Integration Points
- Upstream: Consumes `User` entity from Phase 03.
- Downstream: Secures all endpoints in Phase 04, Phase 06, Phase 08, Phase 10, and Phase 11.
- M3 Handshake: Exposes Bearer token authentication consumed by Phase 03 & 12 of M3.

---

## 11. Acceptance Criteria
- [ ] Submitting valid credentials returns HTTP 200 with JWT access token and user role.
- [ ] Submitting invalid password returns HTTP 401 with standard error JSON.
- [ ] Accessing protected routes without an `Authorization: Bearer <token>` header returns HTTP 401.
- [ ] A user authenticated as `OPERATOR` attempting to call `POST /api/v1/rules/zones` receives HTTP 403 Forbidden.
- [ ] A user authenticated as `FACULTY` attempting to call `PATCH /api/v1/violations/{id}/review` receives HTTP 403 Forbidden.
- [ ] Passwords stored in `users` table are strictly bcrypt hashes and never plain text.

---

## 12. Tests and Verification
- Execute `pytest tests/api/test_auth.py` validating login, invalid password, expired token, and role checking.
- Test that tampering with a JWT token signature results in immediate HTTP 401 rejection.

---

## 13. Parallel Work Possible with Other Members
- M3 can connect login form to live `/auth/login` endpoint and verify token storage in browser `localStorage`.
- M1/M2 continue detector and tracker development.

---

## 14. What This Phase Unblocks
- Unblocks authenticated review submission (Phase 08) and rule configuration persistence (Phase 10).

---

## 15. Potential Blockers and Failure Modes
- Token expiration causing abrupt user disconnects during evaluation (Mitigation: 8-hour token validity window prevents mid-demo expirations).

---

## 16. Fallback Approach If Dependencies Are Unavailable
Not applicable. JWT and Passlib operate natively in Python.

---

## 17. Documentation Requirements
- Document test account credentials (`chief_proctor` / `guard_shift_1` / `prof_sharma`) and role matrix in `backend/README.md`.
