# Authentication Migration: Clerk → NextAuth.js v5

**Date:** 2026-02-13  
**Status:** ✅ Complete

## Overview

AgentForge has been successfully migrated from Clerk to NextAuth.js v5 (Auth.js) with in-house authentication. This provides:

- ✅ **Google OAuth** - Social login via Google
- ✅ **Email/Password** - Traditional credentials-based auth
- ✅ **JWT Sessions** - Secure, stateless authentication
- ✅ **Backend Integration** - FastAPI JWT verification
- ✅ **Password Security** - bcrypt hashing

## Architecture

### Frontend (Next.js 15)
```
src/
├── auth.ts                           # NextAuth configuration
├── app/
│   ├── api/auth/[...nextauth]/      # Auth API routes
│   ├── (auth)/
│   │   ├── login/                    # Login page
│   │   └── signup/                   # Registration page
│   └── layout.tsx                    # SessionProvider wrapper
├── components/
│   └── layout/UserButton.tsx         # User menu component
├── lib/
│   ├── auth.ts                       # Auth helpers
│   └── api/client.ts                 # API client with JWT
└── types/next-auth.d.ts             # TypeScript definitions
```

### Backend (FastAPI)
```
app/
├── core/
│   ├── security.py                   # JWT validation, password hashing
│   └── config.py                     # NextAuth settings
├── api/v1/
│   └── auth.py                       # Register, login, Google OAuth
├── models/
│   └── user.py                       # User model (updated)
└── alembic/versions/
    └── 002_migrate_clerk_to_nextauth.py  # Database migration
```

## Setup Instructions

### 1. Prerequisites

- Google Cloud Console project for OAuth credentials
- PostgreSQL database
- Node.js 18+ and Python 3.11+

### 2. Google OAuth Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select existing)
3. Enable Google+ API
4. Go to **APIs & Services → Credentials**
5. Click **Create Credentials → OAuth 2.0 Client ID**
6. Choose **Web application**
7. Add authorized redirect URIs:
   - Development: `http://localhost:3000/api/auth/callback/google`
   - Production: `https://yourdomain.com/api/auth/callback/google`
8. Copy the **Client ID** and **Client Secret**

### 3. Backend Configuration

#### 3.1. Update Environment Variables

Edit `backend/.env`:

```bash
# NextAuth Authentication
NEXTAUTH_SECRET=<generate-with-openssl-rand-base64-32>
NEXTAUTH_URL=http://localhost:3000

# Google OAuth
GOOGLE_CLIENT_ID=<your-google-client-id>
GOOGLE_CLIENT_SECRET=<your-google-client-secret>

# Security
SECRET_KEY=<generate-with-openssl-rand-base64-32>
ENCRYPTION_KEY=<generate-with-python-fernet>
JWT_ALGORITHM=HS256
JWT_EXPIRATION=86400
```

**Generate secrets:**

```bash
# NEXTAUTH_SECRET and SECRET_KEY
openssl rand -base64 32

# ENCRYPTION_KEY
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

#### 3.2. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

#### 3.3. Run Database Migration

```bash
# Run the migration
alembic upgrade head

# This will:
# - Add password_hash column
# - Add google_id column
# - Remove clerk_id column
# - Make email unique
```

### 4. Frontend Configuration

#### 4.1. Update Environment Variables

Edit `frontend/.env.local`:

```bash
# API Configuration
NEXT_PUBLIC_API_URL=http://localhost:8000

# NextAuth
NEXTAUTH_SECRET=<same-as-backend>
NEXTAUTH_URL=http://localhost:3000

# Google OAuth
GOOGLE_CLIENT_ID=<your-google-client-id>
GOOGLE_CLIENT_SECRET=<your-google-client-secret>
```

#### 4.2. Install Dependencies

```bash
cd frontend
npm install
```

This will install:
- `next-auth@^5.0.0-beta.25`
- `@radix-ui/react-avatar`
- `bcryptjs`

And remove:
- `@clerk/nextjs`

### 5. Testing

#### 5.1. Start Services

**Terminal 1 - Backend:**
```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

#### 5.2. Test Registration

1. Go to http://localhost:3000/signup
2. Test email/password registration:
   - Fill in name, email, password
   - Click "Create account"
   - Should redirect to dashboard
3. Test Google OAuth:
   - Click "Continue with Google"
   - Sign in with Google account
   - Should redirect to dashboard

#### 5.3. Test Login

1. Go to http://localhost:3000/login
2. Test email/password login:
   - Enter registered email and password
   - Should redirect to dashboard
3. Test Google OAuth:
   - Click "Continue with Google"
   - Should redirect to dashboard

#### 5.4. Test API Authentication

```bash
# Get JWT token (login first)
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'

# Use token in API requests
curl http://localhost:8000/api/v1/workspaces \
  -H "Authorization: Bearer <your-jwt-token>"
```

## Changes Made

### Database Schema Changes

**Before (Clerk):**
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY,
    clerk_id VARCHAR UNIQUE NOT NULL,
    email VARCHAR NOT NULL,
    name VARCHAR,
    ...
);
```

**After (NextAuth):**
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY,
    email VARCHAR UNIQUE NOT NULL,
    name VARCHAR,
    password_hash VARCHAR,  -- NEW: For email/password auth
    google_id VARCHAR UNIQUE,  -- NEW: For Google OAuth
    ...
);
```

### Removed Files

- ❌ Frontend: Any Clerk imports and components
- ❌ Backend: `ClerkJWTValidator` class
- ❌ Backend: Clerk webhook handling

### Added Files

#### Frontend
- ✅ `src/auth.ts` - NextAuth configuration
- ✅ `src/app/api/auth/[...nextauth]/route.ts` - Auth API routes
- ✅ `src/app/(auth)/login/page.tsx` - Login page
- ✅ `src/app/(auth)/signup/page.tsx` - Registration page
- ✅ `src/components/layout/UserButton.tsx` - User menu
- ✅ `src/components/ui/avatar.tsx` - Avatar component
- ✅ `src/types/next-auth.d.ts` - TypeScript types

#### Backend
- ✅ `app/api/v1/auth.py` - Registration, login, Google OAuth endpoints
- ✅ `app/core/security.py` - Updated with NextAuth JWT validation
- ✅ `alembic/versions/002_migrate_clerk_to_nextauth.py` - Migration

## API Endpoints

### Authentication Endpoints

#### POST `/api/v1/auth/register`
Register a new user with email and password.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "password123",
  "name": "John Doe",
  "language": "en"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAi...",
  "token_type": "bearer",
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "name": "John Doe",
    "plan": "free",
    "language": "en"
  }
}
```

#### POST `/api/v1/auth/login`
Login with email and password.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAi...",
  "token_type": "bearer",
  "user": { ... }
}
```

#### POST `/api/v1/auth/google`
Handle Google OAuth callback (called by NextAuth).

**Request:**
```json
{
  "email": "user@example.com",
  "name": "John Doe",
  "google_id": "google-user-id"
}
```

### Protected API Routes

All protected routes require JWT token in `Authorization` header:

```bash
Authorization: Bearer <jwt-token>
```

The backend validates the token and extracts user information.

## Frontend Usage

### Client Components

```tsx
"use client";

import { useSession, signIn, signOut } from "next-auth/react";

export default function MyComponent() {
  const { data: session, status } = useSession();

  if (status === "loading") {
    return <div>Loading...</div>;
  }

  if (!session) {
    return <button onClick={() => signIn()}>Sign in</button>;
  }

  return (
    <div>
      <p>Welcome, {session.user.name}!</p>
      <p>Access Token: {session.accessToken}</p>
      <button onClick={() => signOut()}>Sign out</button>
    </div>
  );
}
```

### Server Components

```tsx
import { auth } from "@/auth";
import { redirect } from "next/navigation";

export default async function ProtectedPage() {
  const session = await auth();

  if (!session) {
    redirect("/login");
  }

  return <div>Protected content for {session.user.name}</div>;
}
```

### API Routes

```tsx
import { auth } from "@/auth";
import { NextResponse } from "next/server";

export async function GET() {
  const session = await auth();

  if (!session) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  // Use session.accessToken to call backend
  const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/v1/data`, {
    headers: {
      Authorization: `Bearer ${session.accessToken}`,
    },
  });

  return NextResponse.json(await response.json());
}
```

## Security Considerations

### Password Security
- ✅ Passwords hashed with **bcrypt** (cost factor 12)
- ✅ Minimum password length: 8 characters
- ✅ Passwords never stored in plain text
- ✅ Passwords never logged

### JWT Security
- ✅ JWTs signed with **HS256** algorithm
- ✅ Secret key stored in environment variables
- ✅ Token expiration: 24 hours (configurable)
- ✅ Tokens include user email and ID

### OAuth Security
- ✅ Google OAuth flow verified server-side
- ✅ Redirect URIs whitelisted in Google Console
- ✅ State parameter for CSRF protection (handled by NextAuth)

## Troubleshooting

### Google OAuth Errors

**Error:** `redirect_uri_mismatch`
- **Solution:** Add the exact callback URL to Google Console authorized redirect URIs

**Error:** `access_denied`
- **Solution:** User cancelled Google sign-in, or app needs verification

### JWT Errors

**Error:** `Invalid token: Signature has expired`
- **Solution:** Token expired (24h default), user needs to login again

**Error:** `Token missing email claim`
- **Solution:** JWT doesn't have email field, check backend token creation

### Database Errors

**Error:** `duplicate key value violates unique constraint "users_email_key"`
- **Solution:** Email already registered, user should login or use different email

**Error:** `column "clerk_id" does not exist`
- **Solution:** Run database migration: `alembic upgrade head`

## Migration for Existing Users

If you have existing users in Clerk:

1. **Export user data from Clerk**
   - Email, name, Clerk ID

2. **Manual migration script** (create if needed)
   ```python
   # migrate_users.py
   import csv
   from app.db.session import SessionLocal
   from app.models.user import User
   from app.core.security import hash_password

   db = SessionLocal()

   with open('clerk_users.csv', 'r') as f:
       reader = csv.DictReader(f)
       for row in reader:
           # Create user without password (they'll need to reset)
           user = User(
               email=row['email'],
               name=row['name'],
               password_hash=None,  # They'll use Google OAuth or reset password
           )
           db.add(user)
       
       db.commit()
   ```

3. **Send password reset emails** to existing users

## Production Deployment

### Environment Variables Checklist

**Backend:**
- [ ] `NEXTAUTH_SECRET` - Strong random secret (32+ chars)
- [ ] `NEXTAUTH_URL` - Production frontend URL
- [ ] `GOOGLE_CLIENT_ID` - Production Google OAuth credentials
- [ ] `GOOGLE_CLIENT_SECRET` - Production Google OAuth credentials
- [ ] `SECRET_KEY` - Different from NEXTAUTH_SECRET
- [ ] `ENCRYPTION_KEY` - Fernet key for credential encryption
- [ ] `DATABASE_URL` - Production database
- [ ] `JWT_EXPIRATION` - Token lifetime in seconds

**Frontend:**
- [ ] `NEXT_PUBLIC_API_URL` - Production backend URL
- [ ] `NEXTAUTH_SECRET` - Same as backend
- [ ] `NEXTAUTH_URL` - Production frontend URL (https://)
- [ ] `GOOGLE_CLIENT_ID` - Same as backend
- [ ] `GOOGLE_CLIENT_SECRET` - Same as backend

### Google OAuth Production Setup

1. Update authorized redirect URIs in Google Console:
   ```
   https://yourdomain.com/api/auth/callback/google
   ```

2. If using a different domain, update NEXTAUTH_URL in both frontend and backend

### Database Migration

```bash
# Production migration (run with caution!)
alembic upgrade head
```

**⚠️ Warning:** This migration will:
- Drop the `clerk_id` column (data loss!)
- Make `email` unique (ensure no duplicates!)

Backup your database before running in production!

## Support

For issues or questions:
- Check this documentation first
- Review error logs in backend console
- Test authentication flow in development
- Check Google OAuth configuration

## Future Enhancements

Potential improvements:
- [ ] Email verification for new registrations
- [ ] Password reset flow (forgot password)
- [ ] Two-factor authentication (2FA)
- [ ] GitHub/Microsoft OAuth providers
- [ ] Session management (view/revoke active sessions)
- [ ] Login history and activity log

---

**Migration completed successfully! 🎉**

All Clerk references have been removed and replaced with NextAuth.js v5 authentication.
