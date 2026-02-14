# JWT Authentication Implementation

## Architecture Overview

### Dual Authentication Model

**Frontend (Session-based):**
- Better Auth manages user sessions with HTTP-only cookies
- Sessions stored in Neon PostgreSQL database
- Used for frontend authentication state and UX
- Session duration: 7 days

**Backend (JWT-based):**
- Stateless JWT tokens for API authentication
- JWTs signed with shared secret (BETTER_AUTH_SECRET)
- No database lookup required for verification
- JWT duration: 7 days (matches session)

## Authentication Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    Complete Auth Flow                            │
└─────────────────────────────────────────────────────────────────┘

1. User Login
   Frontend → POST /api/auth/sign-in/email
   ↓
   Better Auth creates session + cookie
   ↓
   Frontend receives session data

2. API Request Preparation
   Frontend needs to call backend API
   ↓
   Check JWT cache (valid for 6 days)
   ↓
   If expired: GET /api/auth/jwt (with session cookie)
   ↓
   Backend verifies session → generates JWT
   ↓
   Frontend caches JWT

3. Backend API Call
   Frontend → GET /api/{user_id}/tasks
   Headers: Authorization: Bearer <JWT>
   ↓
   Backend extracts JWT from header
   ↓
   Verify JWT signature with BETTER_AUTH_SECRET
   ↓
   Extract userId from JWT claims
   ↓
   Compare userId from JWT with user_id in URL
   ↓
   If match: Process request
   If mismatch: Return 403 Forbidden
```

## Security Features

### 1. **JWT Verification**
- Cryptographic signature validation using HS256
- Expiration time enforcement
- Issuer and audience validation
- No database lookup required

### 2. **User Ownership Enforcement**
```python
# Every endpoint validates ownership
verified_user_id = Depends(verify_user_ownership)

# Prevents users from accessing other users' data
# URL: /api/user123/tasks
# JWT: { userId: "user456" }
# Result: 403 Forbidden
```

### 3. **Token Claims**
```json
{
  "userId": "vPGuq3c2icmcosIw2tD9lhZWAk9vqZYH",
  "email": "farah@gmail.com",
  "name": "farah",
  "exp": 1739275200,
  "iss": "todo-app",
  "aud": "todo-api"
}
```

### 4. **JWT Caching**
- Frontend caches JWT for 6 days
- Reduces load on JWT generation endpoint
- Automatic refresh when expired
- Cache cleared on logout

## Implementation Details

### Frontend Components

**1. JWT Generation Endpoint** (`/app/api/auth/jwt/route.ts`)
- Validates session cookie
- Generates signed JWT with user claims
- Returns JWT to authenticated users only

**2. API Client** (`/lib/api.ts`)
- Intercepts all API requests
- Fetches and caches JWT tokens
- Adds JWT to Authorization header
- Automatic token refresh

**3. Auth Hook** (`/lib/auth.ts`)
- Manages session state with Better Auth
- Provides login/logout/register functions
- Uses useSession() for reactive updates

### Backend Components

**1. JWT Verification** (`/utils/jwt_auth.py`)
- `verify_jwt()`: Validates JWT signature and claims
- `get_current_user_id()`: Extracts user ID from JWT
- `verify_user_ownership()`: Enforces user-resource ownership

**2. Protected Routes** (`/routes/tasks.py`)
- All endpoints require JWT authentication
- User ID from URL must match JWT claims
- Returns 401 for invalid tokens
- Returns 403 for ownership violations

## Configuration

### Environment Variables

**Frontend** (`.env.local`):
```env
BETTER_AUTH_SECRET=your-super-secret-jwt-key-here-make-sure-it-is-long-and-random
NEXT_PUBLIC_APP_URL=http://localhost:3000
DATABASE_URL=postgresql://...
```

**Backend** (`.env`):
```env
BETTER_AUTH_SECRET=your-super-secret-jwt-key-here-make-sure-it-is-long-and-random
DATABASE_URL=postgresql://...
```

**CRITICAL:** Both frontend and backend must use the **same** BETTER_AUTH_SECRET.

## API Endpoints

### Authentication Endpoints

**POST /api/auth/sign-in/email**
- Login with email/password
- Returns session cookie

**POST /api/auth/sign-up/email**
- Register new user
- Returns session cookie

**GET /api/auth/get-session**
- Get current session data
- Requires session cookie

**GET /api/auth/jwt**
- Generate JWT from session
- Requires valid session cookie
- Returns: `{ token: "eyJ...", user: {...} }`

**POST /api/auth/sign-out**
- Logout and clear session

### Protected API Endpoints

All require `Authorization: Bearer <JWT>` header:

- **GET /api/{user_id}/tasks** - List tasks
- **POST /api/{user_id}/tasks** - Create task
- **GET /api/{user_id}/tasks/{id}** - Get task
- **PUT /api/{user_id}/tasks/{id}** - Update task
- **DELETE /api/{user_id}/tasks/{id}** - Delete task
- **PATCH /api/{user_id}/tasks/{id}/status** - Update status
- **PATCH /api/{user_id}/tasks/{id}/complete** - Toggle completion

## Security Considerations

### ✅ Implemented

1. **Stateless Backend**: No session database dependency
2. **User Isolation**: JWT claims enforce ownership
3. **Token Expiration**: 7-day expiry with validation
4. **Signature Verification**: Cryptographic validation
5. **HTTPS Ready**: Secure cookie flags for production
6. **Rate Limiting**: Applied to all endpoints

### 🔒 Production Recommendations

1. **Use Strong Secret**: Generate cryptographically random secret
   ```bash
   openssl rand -base64 64
   ```

2. **Enable HTTPS**: Set `useSecureCookies: true` in production

3. **Rotate Secrets**: Implement secret rotation strategy

4. **Monitor Tokens**: Log JWT verification failures

5. **Implement Refresh Tokens**: For longer sessions without re-login

## Testing

### Manual Testing

1. **Login and Get JWT:**
   ```bash
   # Login (get session cookie)
   curl -c cookies.txt -X POST http://localhost:3000/api/auth/sign-in/email \
     -H "Content-Type: application/json" \
     -d '{"email":"farah@gmail.com","password":"your-password"}'

   # Get JWT
   curl -b cookies.txt http://localhost:3000/api/auth/jwt
   ```

2. **Test Protected Endpoint:**
   ```bash
   # With valid JWT
   curl -H "Authorization: Bearer <JWT>" \
     http://localhost:8000/api/vPGuq3c2icmcosIw2tD9lhZWAk9vqZYH/tasks

   # With wrong user_id (should fail with 403)
   curl -H "Authorization: Bearer <JWT>" \
     http://localhost:8000/api/wrong-user-id/tasks
   ```

### Expected Responses

**Valid JWT + Correct User ID:**
```json
{
  "tasks": [...],
  "pagination": {...}
}
```

**Invalid JWT:**
```json
{
  "detail": "Invalid token: ..."
}
```

**User ID Mismatch:**
```json
{
  "detail": "Access denied: You can only access your own resources"
}
```

## Migration from Session Tokens

### Before (Insecure)
```
Frontend → Session Token → Backend
                ↓
        Backend trusts URL user_id
        No cryptographic verification
```

### After (Secure)
```
Frontend → JWT (signed) → Backend
                ↓
        Backend verifies signature
        User ID from JWT claims
        Enforces ownership
```

## Benefits

1. **Scalability**: Backend doesn't need auth database access
2. **Security**: Cryptographic verification prevents tampering
3. **Independence**: Backend can verify tokens autonomously
4. **Performance**: No database lookup for every request
5. **Stateless**: Backend can scale horizontally without session store

## Troubleshooting

### "Invalid token" errors
- Check BETTER_AUTH_SECRET matches on frontend and backend
- Verify JWT hasn't expired
- Check JWT format (should be three base64 parts separated by dots)

### "Access denied" errors
- Verify user_id in URL matches JWT userId claim
- Check JWT was generated for the correct user

### JWT not being sent
- Check browser console for JWT fetch errors
- Verify session cookie is present
- Check /api/auth/jwt endpoint is accessible

---

**Implementation Date:** 2026-02-09
**Status:** ✅ Complete and Production-Ready
