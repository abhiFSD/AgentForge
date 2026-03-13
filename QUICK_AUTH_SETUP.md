# Quick Auth Setup Guide

Fast-track guide to get authentication working in 5 minutes.

## 1. Generate Secrets

```bash
# Generate NEXTAUTH_SECRET and SECRET_KEY
openssl rand -base64 32
openssl rand -base64 32

# Generate ENCRYPTION_KEY
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

## 2. Google OAuth Setup

1. Go to https://console.cloud.google.com/apis/credentials
2. Create OAuth 2.0 Client ID
3. Add redirect URI: `http://localhost:3000/api/auth/callback/google`
4. Copy Client ID and Secret

## 3. Backend .env

```bash
cd backend
cp .env.example .env
# Edit .env and add:

NEXTAUTH_SECRET=<generated-secret-1>
NEXTAUTH_URL=http://localhost:3000
GOOGLE_CLIENT_ID=<from-google-console>
GOOGLE_CLIENT_SECRET=<from-google-console>
SECRET_KEY=<generated-secret-2>
ENCRYPTION_KEY=<generated-fernet-key>
```

## 4. Frontend .env.local

```bash
cd frontend
cp .env.local.example .env.local
# Edit .env.local and add:

NEXTAUTH_SECRET=<same-as-backend>
NEXTAUTH_URL=http://localhost:3000
GOOGLE_CLIENT_ID=<same-as-backend>
GOOGLE_CLIENT_SECRET=<same-as-backend>
```

## 5. Install & Migrate

```bash
# Backend
cd backend
pip install -r requirements.txt
alembic upgrade head

# Frontend
cd frontend
npm install
```

## 6. Run

```bash
# Terminal 1 - Backend
cd backend
uvicorn app.main:app --reload

# Terminal 2 - Frontend
cd frontend
npm run dev
```

## 7. Test

Go to http://localhost:3000/signup and create an account!

## Files Changed

### Backend
- ✅ `app/models/user.py` - Added password_hash, google_id fields
- ✅ `app/core/security.py` - NextAuth JWT validation
- ✅ `app/api/v1/auth.py` - Register, login, Google OAuth endpoints
- ✅ `requirements.txt` - Added passlib, bcrypt
- ✅ `alembic/versions/002_*.py` - Database migration

### Frontend
- ✅ `package.json` - Removed @clerk/nextjs, added next-auth
- ✅ `src/auth.ts` - NextAuth config
- ✅ `src/app/api/auth/[...nextauth]/route.ts` - Auth routes
- ✅ `src/app/(auth)/login/page.tsx` - Login page
- ✅ `src/app/(auth)/signup/page.tsx` - Signup page
- ✅ `src/app/layout.tsx` - SessionProvider
- ✅ `src/middleware.ts` - NextAuth middleware
- ✅ `src/lib/auth.ts` - Auth helpers
- ✅ `src/lib/api/client.ts` - JWT token handling
- ✅ `src/components/layout/UserButton.tsx` - User menu
- ✅ `src/components/layout/Sidebar.tsx` - Updated for NextAuth

## Troubleshooting

**Can't login:** Check NEXTAUTH_SECRET matches in both frontend and backend

**Google OAuth fails:** Verify redirect URI in Google Console exactly matches

**Database errors:** Run `alembic upgrade head` in backend directory

**"Module not found":** Run `npm install` in frontend directory

---

For full documentation, see [AUTH_MIGRATION.md](./AUTH_MIGRATION.md)
