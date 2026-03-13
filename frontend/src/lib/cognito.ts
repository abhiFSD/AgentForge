import { Amplify } from 'aws-amplify';
import { 
  signIn as amplifySignIn, 
  signUp as amplifySignUp, 
  signOut as amplifySignOut,
  confirmSignUp as amplifyConfirmSignUp,
  getCurrentUser,
  fetchAuthSession,
  resetPassword,
  confirmResetPassword,
  fetchUserAttributes,
  type SignInInput,
  type SignUpInput,
} from 'aws-amplify/auth';

// Configure Amplify only on client side to avoid hydration mismatch
let amplifyConfigured = false;

function ensureAmplifyConfigured() {
  if (typeof window === 'undefined') return; // Skip on server
  if (amplifyConfigured) return;
  
  Amplify.configure({
    Auth: {
      Cognito: {
        userPoolId: process.env.NEXT_PUBLIC_COGNITO_USER_POOL_ID!,
        userPoolClientId: process.env.NEXT_PUBLIC_COGNITO_CLIENT_ID!,
        signUpVerificationMethod: 'code',
      }
    }
  }, { ssr: true });  // Use cookies for SSR/middleware compatibility
  
  amplifyConfigured = true;
}

// Initialize on client side
if (typeof window !== 'undefined') {
  ensureAmplifyConfigured();
}

export interface AuthUser {
  id: string;
  email: string;
  name?: string;
  emailVerified: boolean;
}

export interface AuthSession {
  user: AuthUser | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  accessToken?: string;
}

// Sign up with email and password
export async function signUp(email: string, password: string, name?: string) {
  ensureAmplifyConfigured();
  try {
    const result = await amplifySignUp({
      username: email,
      password,
      options: {
        userAttributes: {
          email,
          name: name || '',
        },
      },
    });
    return { success: true, result, needsConfirmation: !result.isSignUpComplete };
  } catch (error: any) {
    console.error('Sign up error:', error);
    return { success: false, error: error.message || 'Sign up failed' };
  }
}

// Confirm sign up with verification code
export async function confirmSignUp(email: string, code: string) {
  ensureAmplifyConfigured();
  try {
    const result = await amplifyConfirmSignUp({
      username: email,
      confirmationCode: code,
    });
    return { success: true, result };
  } catch (error: any) {
    console.error('Confirm sign up error:', error);
    return { success: false, error: error.message || 'Confirmation failed' };
  }
}

// Sign in with email and password
export async function signIn(email: string, password: string) {
  ensureAmplifyConfigured();
  try {
    // Sign out first to clear any existing session (global to clear all devices)
    try {
      await amplifySignOut({ global: true });
    } catch (e) {
      // Ignore sign out errors - user might not be signed in
      console.log('Pre-signIn signOut:', e);
    }
    
    const result = await amplifySignIn({
      username: email,
      password,
    });
    
    // Check if sign in is complete
    if (result.isSignedIn) {
      // Force fetch fresh session to ensure tokens are available
      try {
        await fetchAuthSession({ forceRefresh: true });
      } catch (sessionError) {
        console.warn('Session fetch after sign-in:', sessionError);
        // Continue anyway - tokens should be stored
      }
    }
    
    return { success: true, result };
  } catch (error: any) {
    console.error('Sign in error:', error);
    return { success: false, error: error.message || 'Sign in failed' };
  }
}

// Sign out
export async function signOut() {
  ensureAmplifyConfigured();
  try {
    await amplifySignOut();
    return { success: true };
  } catch (error: any) {
    console.error('Sign out error:', error);
    return { success: false, error: error.message || 'Sign out failed' };
  }
}

// Get current authenticated user
export async function getAuthUser(): Promise<AuthUser | null> {
  ensureAmplifyConfigured();
  try {
    const user = await getCurrentUser();
    const attributes = await fetchUserAttributes();
    
    return {
      id: user.userId,
      email: attributes.email || '',
      name: attributes.name,
      emailVerified: attributes.email_verified === 'true',
    };
  } catch (error) {
    return null;
  }
}

// Get current session with tokens
export async function getAuthSession() {
  ensureAmplifyConfigured();
  try {
    const session = await fetchAuthSession({ forceRefresh: false });
    
    if (!session.tokens) {
      return {
        user: null,
        isAuthenticated: false,
        accessToken: undefined,
        idToken: undefined,
      };
    }
    
    const user = await getAuthUser();
    
    return {
      user,
      isAuthenticated: true,
      accessToken: session.tokens.accessToken?.toString(),
      idToken: session.tokens.idToken?.toString(),
    };
  } catch (error) {
    console.error('getAuthSession error:', error);
    return {
      user: null,
      isAuthenticated: false,
      accessToken: undefined,
      idToken: undefined,
    };
  }
}

// Password reset - initiate
export async function forgotPassword(email: string) {
  ensureAmplifyConfigured();
  try {
    const result = await resetPassword({ username: email });
    return { success: true, result };
  } catch (error: any) {
    console.error('Forgot password error:', error);
    return { success: false, error: error.message || 'Password reset failed' };
  }
}

// Password reset - confirm with code
export async function confirmForgotPassword(email: string, code: string, newPassword: string) {
  ensureAmplifyConfigured();
  try {
    await confirmResetPassword({
      username: email,
      confirmationCode: code,
      newPassword,
    });
    return { success: true };
  } catch (error: any) {
    console.error('Confirm password reset error:', error);
    return { success: false, error: error.message || 'Password reset confirmation failed' };
  }
}
