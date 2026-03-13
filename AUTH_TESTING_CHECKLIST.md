# Authentication Testing Checklist

Complete checklist for testing the NextAuth.js authentication system.

## Pre-Testing Setup

### 1. Environment Configuration
- [ ] Backend `.env` file configured
  - [ ] `NEXTAUTH_SECRET` set (32+ characters)
  - [ ] `SECRET_KEY` set (32+ characters)
  - [ ] `ENCRYPTION_KEY` set (Fernet key)
  - [ ] `GOOGLE_CLIENT_ID` set
  - [ ] `GOOGLE_CLIENT_SECRET` set
  - [ ] `DATABASE_URL` set

- [ ] Frontend `.env.local` file configured
  - [ ] `NEXTAUTH_SECRET` matches backend
  - [ ] `NEXTAUTH_URL` set to `http://localhost:3000`
  - [ ] `GOOGLE_CLIENT_ID` matches backend
  - [ ] `GOOGLE_CLIENT_SECRET` matches backend
  - [ ] `NEXT_PUBLIC_API_URL` set to `http://localhost:8000`

### 2. Dependencies
- [ ] Backend dependencies installed (`pip install -r requirements.txt`)
- [ ] Frontend dependencies installed (`npm install`)
- [ ] No Clerk packages in `node_modules` (`@clerk/nextjs` removed)

### 3. Database
- [ ] PostgreSQL running
- [ ] Database created
- [ ] Migration applied (`alembic upgrade head`)
- [ ] Check `users` table schema:
  ```sql
  \d users
  -- Should have: id, email (unique), password_hash, google_id, name, plan, language
  -- Should NOT have: clerk_id
  ```

### 4. Google OAuth
- [ ] Google Cloud project created
- [ ] OAuth consent screen configured
- [ ] OAuth 2.0 Client ID created
- [ ] Redirect URI added: `http://localhost:3000/api/auth/callback/google`
- [ ] Credentials copied to `.env` files

## Testing Scenarios

### A. Email/Password Registration

**Test 1: Successful Registration**
1. [ ] Go to `http://localhost:3000/signup`
2. [ ] Fill in form:
   - Name: Test User
   - Email: test@example.com
   - Password: testpass123
   - Confirm Password: testpass123
3. [ ] Click "Create account"
4. [ ] Verify: Redirected to `/dashboard`
5. [ ] Verify: User appears in sidebar
6. [ ] Check database: User exists with hashed password

**Test 2: Duplicate Email**
1. [ ] Go to `/signup`
2. [ ] Use same email as Test 1
3. [ ] Verify: Error message "Email already registered"

**Test 3: Password Validation**
1. [ ] Try password < 8 characters
2. [ ] Verify: Error message about minimum length
3. [ ] Try password mismatch
4. [ ] Verify: Error message "Passwords do not match"

**Test 4: Auto-login After Registration**
1. [ ] Register new user
2. [ ] Verify: Automatically logged in (no login page)
3. [ ] Verify: JWT token in session

### B. Email/Password Login

**Test 5: Successful Login**
1. [ ] Go to `http://localhost:3000/login`
2. [ ] Enter registered email and password
3. [ ] Click "Sign in"
4. [ ] Verify: Redirected to `/dashboard`
5. [ ] Verify: User name in sidebar

**Test 6: Invalid Credentials**
1. [ ] Go to `/login`
2. [ ] Enter wrong password
3. [ ] Verify: Error message "Invalid email or password"
4. [ ] Try non-existent email
5. [ ] Verify: Same error message

**Test 7: OAuth User Attempts Password Login**
1. [ ] Create user via Google OAuth (Test 11)
2. [ ] Try to login with email/password
3. [ ] Verify: Error message about OAuth login

### C. Google OAuth

**Test 8: Google Sign Up**
1. [ ] Go to `/signup`
2. [ ] Click "Continue with Google"
3. [ ] Complete Google sign-in
4. [ ] Verify: Redirected to `/dashboard`
5. [ ] Check database: User created with `google_id`, no `password_hash`

**Test 9: Google Sign In (Existing User)**
1. [ ] Sign out
2. [ ] Go to `/login`
3. [ ] Click "Continue with Google"
4. [ ] Use same Google account
5. [ ] Verify: Logged in as same user

**Test 10: Google Account Linking**
1. [ ] Create user with email/password (user@gmail.com)
2. [ ] Sign out
3. [ ] Sign in with Google using same email
4. [ ] Verify: `google_id` added to existing user
5. [ ] Verify: Can now login with both methods

### D. Protected Routes

**Test 11: Dashboard Access (Logged In)**
1. [ ] Login successfully
2. [ ] Navigate to `/dashboard`
3. [ ] Verify: Page loads

**Test 12: Dashboard Access (Logged Out)**
1. [ ] Open incognito/private window
2. [ ] Go to `http://localhost:3000/dashboard`
3. [ ] Verify: Redirected to `/login`

**Test 13: Middleware Protection**
Test these routes while logged out:
- [ ] `/dashboard` → redirects to `/login`
- [ ] `/chat` → redirects to `/login`
- [ ] `/agents` → redirects to `/login`
- [ ] `/settings` → redirects to `/login`

Test these routes (should be accessible):
- [ ] `/` (landing page) → loads
- [ ] `/login` → loads
- [ ] `/signup` → loads
- [ ] `/pricing` → loads

### E. API Authentication

**Test 14: API Call with Valid Token**
1. [ ] Login successfully
2. [ ] Open browser console
3. [ ] Check Network tab for API calls
4. [ ] Verify: `Authorization: Bearer <token>` header present
5. [ ] Verify: API returns 200 OK

**Test 15: API Call without Token**
1. [ ] Sign out
2. [ ] Try to call API endpoint directly:
   ```bash
   curl http://localhost:8000/api/v1/workspaces
   ```
3. [ ] Verify: 401 Unauthorized response

**Test 16: API Call with Invalid Token**
1. [ ] Call API with fake token:
   ```bash
   curl -H "Authorization: Bearer fake-token" \
     http://localhost:8000/api/v1/workspaces
   ```
2. [ ] Verify: 401 Unauthorized response

### F. Session Management

**Test 17: Session Persistence**
1. [ ] Login
2. [ ] Close browser
3. [ ] Re-open browser
4. [ ] Go to dashboard
5. [ ] Verify: Still logged in (within 24 hours)

**Test 18: Session Expiration**
1. [ ] Login
2. [ ] Wait 24 hours (or modify JWT_EXPIRATION in config)
3. [ ] Try to access protected route
4. [ ] Verify: Redirected to login

**Test 19: Logout**
1. [ ] Login
2. [ ] Click user avatar in sidebar
3. [ ] Click "Sign out"
4. [ ] Verify: Redirected to `/`
5. [ ] Verify: Cannot access `/dashboard`

### G. User Interface

**Test 20: Login Page UI**
- [ ] Google button displays correctly
- [ ] Email/password form displays correctly
- [ ] "Sign up" link works
- [ ] Form validation works
- [ ] Loading states work
- [ ] Error messages display correctly

**Test 21: Signup Page UI**
- [ ] Google button displays correctly
- [ ] Registration form displays correctly
- [ ] "Sign in" link works
- [ ] Password strength indicator (if added)
- [ ] Form validation works
- [ ] Loading states work

**Test 22: User Menu**
- [ ] Avatar displays (with initials)
- [ ] User name displays
- [ ] User email displays
- [ ] "Settings" link works
- [ ] "Profile" link works
- [ ] "Sign out" works

**Test 23: Sidebar**
- [ ] User info displays when logged in
- [ ] Plan info displays ("Free Plan")
- [ ] All navigation links work

### H. Error Handling

**Test 24: Backend Down**
1. [ ] Stop backend server
2. [ ] Try to login
3. [ ] Verify: Graceful error message

**Test 25: Database Down**
1. [ ] Stop database
2. [ ] Try to register/login
3. [ ] Verify: Error message (not crash)

**Test 26: Google OAuth Errors**
1. [ ] Use invalid Google credentials
2. [ ] Cancel Google sign-in
3. [ ] Verify: Graceful error handling

### I. Security

**Test 27: Password Hashing**
1. [ ] Register user
2. [ ] Check database:
   ```sql
   SELECT email, password_hash FROM users;
   ```
3. [ ] Verify: Password is hashed (bcrypt format: `$2b$...`)
4. [ ] Verify: Password is NOT plain text

**Test 28: JWT Structure**
1. [ ] Login
2. [ ] Get session token from browser
3. [ ] Decode JWT at jwt.io
4. [ ] Verify payload contains: `sub` (user ID), `email`, `name`, `exp`

**Test 29: SQL Injection Prevention**
1. [ ] Try SQL injection in login form:
   ```
   Email: ' OR '1'='1
   Password: anything
   ```
2. [ ] Verify: Login fails (not bypass auth)

**Test 30: XSS Prevention**
1. [ ] Register with name: `<script>alert('xss')</script>`
2. [ ] Verify: Script doesn't execute, displayed as text

### J. Integration

**Test 31: Onboarding Flow**
1. [ ] Register new user
2. [ ] Go to `/onboarding/welcome`
3. [ ] Update name and language
4. [ ] Verify: Profile updated in database

**Test 32: Settings Page**
1. [ ] Login
2. [ ] Go to `/settings`
3. [ ] Update profile
4. [ ] Verify: Changes saved

**Test 33: Workspace Creation**
1. [ ] Register new user
2. [ ] Verify: Default workspace created automatically
3. [ ] Check database: Workspace exists

## Backend Unit Tests

Run backend tests:
```bash
cd backend
pytest tests/test_auth.py -v
```

Test coverage:
- [ ] User registration
- [ ] User login
- [ ] Google OAuth
- [ ] JWT creation
- [ ] JWT validation
- [ ] Password hashing
- [ ] Password verification

## Performance Tests

**Test 34: Load Testing**
1. [ ] Use tool like `ab` or `wrk`
2. [ ] Test login endpoint:
   ```bash
   ab -n 100 -c 10 -p login.json -T application/json \
     http://localhost:8000/api/v1/auth/login
   ```
3. [ ] Verify: Acceptable response time

**Test 35: Concurrent Users**
1. [ ] Open 10 browser windows
2. [ ] Login different users simultaneously
3. [ ] Verify: All succeed

## Browser Compatibility

Test on:
- [ ] Chrome/Edge
- [ ] Firefox
- [ ] Safari
- [ ] Mobile Chrome
- [ ] Mobile Safari

## Issues Tracker

Document any issues found:

| # | Issue | Severity | Status | Notes |
|---|-------|----------|--------|-------|
| 1 | | | | |
| 2 | | | | |

## Sign-off

- [ ] All tests passed
- [ ] No critical issues
- [ ] Documentation complete
- [ ] Ready for production

**Tested by:** _________________  
**Date:** _________________  
**Version:** 1.0.0

---

## Quick Test Commands

```bash
# Start backend
cd backend && uvicorn app.main:app --reload

# Start frontend
cd frontend && npm run dev

# Run backend tests
cd backend && pytest

# Check database
psql -d agentforge -c "SELECT * FROM users;"

# Generate test user
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123","name":"Test User"}'
```
