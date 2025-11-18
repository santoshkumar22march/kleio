/**
 * Axios API client for backend communication
 * Automatically includes Firebase token in all requests
 */

import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios';
import { auth } from './firebase';

// Base URL from environment variable
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

/**
 * Custom error type for API errors
 */
export interface ApiError {
  message: string;
  status?: number;
  errors?: Array<{
    field: string;
    message: string;
    type: string;
  }>;
  detail?: string;
}

/**
 * Extract user-friendly error message from API error
 */
export function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const axiosError = error as AxiosError<ApiError>;

    // Check for validation errors
    if (axiosError.response?.data?.errors) {
      const validationErrors = axiosError.response.data.errors;
      return validationErrors.map(err => `${err.field}: ${err.message}`).join(', ');
    }

    // Check for detail message
    if (axiosError.response?.data?.detail) {
      return axiosError.response.data.detail;
    }

    // Check for generic message
    if (axiosError.response?.data?.message) {
      return axiosError.response.data.message;
    }

    // Default messages based on status code
    const status = axiosError.response?.status;
    if (status === 401) {
      return 'Your session has expired. Please log in again.';
    } else if (status === 403) {
      return 'You do not have permission to perform this action.';
    } else if (status === 404) {
      return 'The requested resource was not found.';
    } else if (status === 422) {
      return 'Invalid input. Please check your data and try again.';
    } else if (status && status >= 500) {
      return 'Server error. Please try again later.';
    }

    // Network errors
    if (axiosError.code === 'ECONNABORTED') {
      return 'Request timeout. Please try again.';
    } else if (axiosError.code === 'ERR_NETWORK') {
      return 'Network error. Please check your internet connection.';
    }

    return axiosError.message || 'An unexpected error occurred.';
  }

  if (error instanceof Error) {
    return error.message;
  }

  return 'An unexpected error occurred.';
}

// Create axios instance
export const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000, // 30 seconds (AI endpoints can be slow)
});

// Request interceptor to add Firebase token
api.interceptors.request.use(
  async (config) => {
    // Get current user
    const user = auth.currentUser;
    
    if (user) {
      try {
        // Get fresh token
        const token = await user.getIdToken();
        
        // Add to Authorization header
        config.headers.Authorization = `Bearer ${token}`;
      } catch (error) {
        console.error('Failed to get Firebase token:', error);
      }
    }
    
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError<ApiError>) => {
    const originalRequest = error.config as InternalAxiosRequestConfig & { _retry?: boolean };

    if (error.response) {
      // Server responded with error status
      const { status, data } = error.response;

      // Log error details in development
      if (import.meta.env.DEV) {
        console.error('API Error:', {
          status,
          url: originalRequest?.url,
          method: originalRequest?.method,
          data: data,
        });
      }

      if (status === 401 && !originalRequest._retry) {
        // Unauthorized - try to refresh token
        originalRequest._retry = true;

        try {
          // Get current user
          const user = auth.currentUser;
          if (user) {
            // Force token refresh
            const newToken = await user.getIdToken(true);
            if (originalRequest.headers) {
              originalRequest.headers.Authorization = `Bearer ${newToken}`;
            }
            // Retry original request
            return api(originalRequest);
          } else {
            // No user, redirect to login
            console.error('Unauthorized. Please log in again.');
            // Optionally redirect to login
            // window.location.href = '/login';
          }
        } catch (refreshError) {
          console.error('Token refresh failed:', refreshError);
          // Optionally redirect to login
          // window.location.href = '/login';
        }
      } else if (status === 403) {
        console.error('Forbidden. You do not have access.');
      } else if (status === 404) {
        console.error('Resource not found.');
      } else if (status === 422) {
        console.error('Validation error:', data?.errors || data?.detail);
      } else if (status >= 500) {
        console.error('Server error. Please try again later.');
      }

      // Enhance error message with API response
      error.message = getErrorMessage(error);
    } else if (error.request) {
      // Request made but no response
      console.error('No response from server. Check your connection.');
      error.message = 'Network error. Please check your internet connection.';
    } else {
      // Something else happened
      console.error('Request setup error:', error.message);
    }

    return Promise.reject(error);
  }
);

export default api;

