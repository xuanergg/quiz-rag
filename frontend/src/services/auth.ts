/**
 * Authentication API service
 * Handles user login and logout operations
 */
import { apiClient, tokenManager } from './api';

/**
 * Login request payload
 */
export interface LoginRequest {
  username: string;
  password: string;
}

/**
 * Login response payload
 */
export interface LoginResponse {
  access_token: string;
  token_type: string;
}

/**
 * API error response
 */
export interface APIError {
  detail?: string;
  message?: string;
}

/**
 * Authentication service
 */
export const authService = {
  /**
   * User login
   * @param username - User's username
   * @param password - User's password
   * @returns Promise with access token and token type
   * @throws Error if login fails
   */
  async login(username: string, password: string): Promise<LoginResponse> {
    try {
      const response = await apiClient.post<LoginResponse>(
        '/v1/auth/login',
        {
          username,
          password,
        }
      );

      const { access_token, token_type } = response.data;

      // Store token in localStorage
      tokenManager.setToken(access_token);

      return { access_token, token_type };
    } catch (error: any) {
      // Handle and format error
      const errorMessage =
        error.response?.data?.detail ||
        error.response?.data?.message ||
        'Login failed. Please check your credentials.';

      throw new Error(errorMessage);
    }
  },

  /**
   * User logout
   * Clears authentication token and redirects to login page
   */
  logout(): void {
    try {
      // Remove token from localStorage
      tokenManager.removeToken();

      // Redirect to login page
      window.location.href = '/login';
    } catch (error) {
      console.error('Logout error:', error);
      // Even if there's an error, clear token and redirect
      tokenManager.removeToken();
      window.location.href = '/login';
    }
  },

  /**
   * Check if user is currently authenticated
   * @returns true if user has a valid token
   */
  isAuthenticated(): boolean {
    return tokenManager.isAuthenticated();
  },

  /**
   * Get current access token
   * @returns Access token or null
   */
  getToken(): string | null {
    return tokenManager.getToken();
  },
};
