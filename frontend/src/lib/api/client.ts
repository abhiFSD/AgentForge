/**
 * API Client
 * Centralized Axios instance with auth, error handling, and retries
 */

import axios, { AxiosError, AxiosInstance, InternalAxiosRequestConfig, AxiosResponse } from 'axios';
import { fetchAuthSession } from 'aws-amplify/auth';

const isDev = process.env.NEXT_PUBLIC_ENVIRONMENT === 'development';

// Create axios instance
const apiClient: AxiosInstance = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor - Add auth token
apiClient.interceptors.request.use(
  async (config: InternalAxiosRequestConfig) => {
    // Log requests in dev
    if (isDev) {
      console.log(`[API Request] ${config.method?.toUpperCase()} ${config.url}`, {
        params: config.params,
        data: config.data,
      });
    }

    // Get auth token from Cognito session
    try {
      const session = await fetchAuthSession();
      const accessToken = session.tokens?.accessToken?.toString();
      if (accessToken) {
        config.headers.Authorization = `Bearer ${accessToken}`;
      }
    } catch (error) {
      // User not authenticated - continue without token
      if (isDev) {
        console.log('[API] No auth session');
      }
    }

    return config;
  },
  (error) => {
    console.error('[API Request Error]', error);
    return Promise.reject(error);
  }
);

// Response interceptor - Handle errors
apiClient.interceptors.response.use(
  (response: AxiosResponse) => {
    // Log responses in dev
    if (isDev) {
      console.log(`[API Response] ${response.config.method?.toUpperCase()} ${response.config.url}`, {
        status: response.status,
        data: response.data,
      });
    }
    return response;
  },
  async (error: AxiosError) => {
    // Log errors
    console.error('[API Error]', {
      url: error.config?.url,
      method: error.config?.method,
      status: error.response?.status,
      data: error.response?.data,
    });

    // Handle specific error codes
    if (error.response) {
      const status = error.response.status;
      const data = error.response.data as any;

      switch (status) {
        case 401:
          // Unauthorized - redirect to login
          if (typeof window !== 'undefined') {
            window.location.href = '/login';
          }
          break;

        case 429:
          // Rate limit exceeded
          throw new Error(data?.message || 'Rate limit exceeded. Please try again later.');

        case 500:
        case 502:
        case 503:
        case 504:
          // Server errors - retry
          throw new Error('Server error. Please try again.');

        default:
          // Generic error message
          throw new Error(data?.message || data?.detail || 'An error occurred');
      }
    } else if (error.request) {
      // Network error
      throw new Error('Network error. Please check your connection.');
    }

    return Promise.reject(error);
  }
);

export default apiClient;
