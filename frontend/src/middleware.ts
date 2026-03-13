import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

// Simplified middleware - no auth checks
// Auth is handled client-side by the (app)/layout.tsx
export function middleware(request: NextRequest) {
  return NextResponse.next();
}

export const config = {
  matcher: [
    // Match all paths except static files and API routes
    '/((?!_next/static|_next/image|favicon.ico|api).*)',
  ],
};
