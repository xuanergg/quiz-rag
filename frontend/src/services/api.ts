/**
 * Axios instance with interceptors
 * Provides centralized API configuration, authentication, and error handling
 */
import axios, { AxiosInstance, AxiosError, InternalAxiosRequestConfig, AxiosResponse } from 'axios';

// API base configuration
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api';
const TOKEN_KEY = 'access_token';

/**
 * Create and configure axios instance
 */
const createAxiosInstance = (): AxiosInstance => {
  const instance = axios.create({
    baseURL: API_BASE_URL,
    timeout: 30000, // 30 seconds
    headers: {
      'Content-Type': 'application/json',
    },
  });

  // Request interceptor - Add authorization token
  instance.interceptors.request.use(
    (config: InternalAxiosRequestConfig) => {
      const token = localStorage.getItem(TOKEN_KEY);
      if (token && config.headers) {
        config.headers.Authorization = `Bearer ${token}`;
      }
      return config;
    },
    (error: AxiosError) => {
      console.error('Request error:', error);
      return Promise.reject(error);
    }
  );

  // Response interceptor - Handle responses and errors
  instance.interceptors.response.use(
    (response: AxiosResponse) => {
      // Return response data directly
      return response;
    },
    (error: AxiosError) => {
      // Handle different error scenarios
      if (error.response) {
        const { status, data } = error.response;

        switch (status) {
          case 401:
            // Unauthorized - clear token and redirect to login
            console.error('Unauthorized access - redirecting to login');
            localStorage.removeItem(TOKEN_KEY);
            window.location.href = '/login';
            break;

          case 403:
            // Forbidden
            console.error('Access forbidden:', data);
            break;

          case 404:
            // Not found
            console.error('Resource not found:', data);
            break;

          case 422:
            // Validation error
            console.error('Validation error:', data);
            break;

          case 500:
            // Server error
            console.error('Server error:', data);
            break;

          default:
            console.error(`Error ${status}:`, data);
        }
      } else if (error.request) {
        // Request made but no response received
        console.error('Network error - no response received:', error.request);
      } else {
        // Something else happened
        console.error('Error:', error.message);
      }

      return Promise.reject(error);
    }
  );

  return instance;
};

// Export configured axios instance
export const apiClient = createAxiosInstance();

// Export token management utilities
export const tokenManager = {
  /**
   * Get stored access token
   */
  getToken: (): string | null => {
    return localStorage.getItem(TOKEN_KEY);
  },

  /**
   * Store access token
   */
  setToken: (token: string): void => {
    localStorage.setItem(TOKEN_KEY, token);
  },

  /**
   * Remove access token
   */
  removeToken: (): void => {
    localStorage.removeItem(TOKEN_KEY);
  },

  /**
   * Check if user is authenticated
   */
  isAuthenticated: (): boolean => {
    return !!localStorage.getItem(TOKEN_KEY);
  },
};

// Export API base URL for SSE connections
export const API_BASE = API_BASE_URL;
