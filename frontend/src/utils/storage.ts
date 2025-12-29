import { STORAGE_KEYS } from './constants';
import type { User } from '../types/auth';
import type { ChatHistory } from '../types/qa';

/**
 * Storage utility class for managing localStorage operations
 */
class StorageUtil {
  /**
   * Save authentication token to localStorage
   * @param token - The JWT access token
   */
  saveToken(token: string): void {
    try {
      localStorage.setItem(STORAGE_KEYS.ACCESS_TOKEN, token);
    } catch (error) {
      console.error('Failed to save token to localStorage:', error);
    }
  }

  /**
   * Get authentication token from localStorage
   * @returns The stored token or null if not found
   */
  getToken(): string | null {
    try {
      return localStorage.getItem(STORAGE_KEYS.ACCESS_TOKEN);
    } catch (error) {
      console.error('Failed to get token from localStorage:', error);
      return null;
    }
  }

  /**
   * Remove authentication token from localStorage
   */
  removeToken(): void {
    try {
      localStorage.removeItem(STORAGE_KEYS.ACCESS_TOKEN);
    } catch (error) {
      console.error('Failed to remove token from localStorage:', error);
    }
  }

  /**
   * Check if user is authenticated
   * @returns True if token exists and is valid
   */
  isAuthenticated(): boolean {
    const token = this.getToken();
    if (!token) {
      return false;
    }

    try {
      // Check if token is expired (basic JWT expiry check)
      const payload = this.parseJWT(token);
      if (payload && payload.exp) {
        const currentTime = Math.floor(Date.now() / 1000);
        return payload.exp > currentTime;
      }
      // If no expiry, assume valid if token exists
      return true;
    } catch (error) {
      console.error('Failed to validate token:', error);
      return false;
    }
  }

  /**
   * Parse JWT token to extract payload
   * @param token - The JWT token
   * @returns The parsed payload or null
   */
  private parseJWT(token: string): any {
    try {
      const base64Url = token.split('.')[1];
      const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/');
      const jsonPayload = decodeURIComponent(
        atob(base64)
          .split('')
          .map((c) => '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2))
          .join('')
      );
      return JSON.parse(jsonPayload);
    } catch (error) {
      console.error('Failed to parse JWT:', error);
      return null;
    }
  }

  /**
   * Save user information to localStorage
   * @param user - The user object
   */
  saveUser(user: User): void {
    try {
      localStorage.setItem(STORAGE_KEYS.USER_INFO, JSON.stringify(user));
    } catch (error) {
      console.error('Failed to save user info to localStorage:', error);
    }
  }

  /**
   * Get user information from localStorage
   * @returns The stored user object or null
   */
  getUser(): User | null {
    try {
      const userStr = localStorage.getItem(STORAGE_KEYS.USER_INFO);
      return userStr ? JSON.parse(userStr) : null;
    } catch (error) {
      console.error('Failed to get user info from localStorage:', error);
      return null;
    }
  }

  /**
   * Remove user information from localStorage
   */
  removeUser(): void {
    try {
      localStorage.removeItem(STORAGE_KEYS.USER_INFO);
    } catch (error) {
      console.error('Failed to remove user info from localStorage:', error);
    }
  }

  /**
   * Save current knowledge base ID
   * @param kbId - The knowledge base ID
   */
  saveCurrentKB(kbId: string): void {
    try {
      localStorage.setItem(STORAGE_KEYS.CURRENT_KB, kbId);
    } catch (error) {
      console.error('Failed to save current KB to localStorage:', error);
    }
  }

  /**
   * Get current knowledge base ID
   * @returns The stored KB ID or null
   */
  getCurrentKB(): string | null {
    try {
      return localStorage.getItem(STORAGE_KEYS.CURRENT_KB);
    } catch (error) {
      console.error('Failed to get current KB from localStorage:', error);
      return null;
    }
  }

  /**
   * Remove current knowledge base ID
   */
  removeCurrentKB(): void {
    try {
      localStorage.removeItem(STORAGE_KEYS.CURRENT_KB);
    } catch (error) {
      console.error('Failed to remove current KB from localStorage:', error);
    }
  }

  /**
   * Save chat history for a specific knowledge base
   * @param kbId - The knowledge base ID
   * @param history - The chat history
   */
  saveChatHistory(kbId: string, history: ChatHistory): void {
    try {
      const allHistories = this.getAllChatHistories();
      allHistories[kbId] = history;
      localStorage.setItem(STORAGE_KEYS.CHAT_HISTORY, JSON.stringify(allHistories));
    } catch (error) {
      console.error('Failed to save chat history to localStorage:', error);
    }
  }

  /**
   * Get chat history for a specific knowledge base
   * @param kbId - The knowledge base ID
   * @returns The chat history or null
   */
  getChatHistory(kbId: string): ChatHistory | null {
    try {
      const allHistories = this.getAllChatHistories();
      return allHistories[kbId] || null;
    } catch (error) {
      console.error('Failed to get chat history from localStorage:', error);
      return null;
    }
  }

  /**
   * Get all chat histories
   * @returns Object with KB IDs as keys and chat histories as values
   */
  private getAllChatHistories(): Record<string, ChatHistory> {
    try {
      const historiesStr = localStorage.getItem(STORAGE_KEYS.CHAT_HISTORY);
      return historiesStr ? JSON.parse(historiesStr) : {};
    } catch (error) {
      console.error('Failed to get all chat histories from localStorage:', error);
      return {};
    }
  }

  /**
   * Remove chat history for a specific knowledge base
   * @param kbId - The knowledge base ID
   */
  removeChatHistory(kbId: string): void {
    try {
      const allHistories = this.getAllChatHistories();
      delete allHistories[kbId];
      localStorage.setItem(STORAGE_KEYS.CHAT_HISTORY, JSON.stringify(allHistories));
    } catch (error) {
      console.error('Failed to remove chat history from localStorage:', error);
    }
  }

  /**
   * Clear all chat histories
   */
  clearAllChatHistories(): void {
    try {
      localStorage.removeItem(STORAGE_KEYS.CHAT_HISTORY);
    } catch (error) {
      console.error('Failed to clear all chat histories from localStorage:', error);
    }
  }

  /**
   * Clear all stored data (logout)
   */
  clearAll(): void {
    this.removeToken();
    this.removeUser();
    this.removeCurrentKB();
    this.clearAllChatHistories();
  }

  /**
   * Get a generic item from localStorage
   * @param key - The storage key
   * @returns The stored value or null
   */
  getItem<T>(key: string): T | null {
    try {
      const item = localStorage.getItem(key);
      return item ? JSON.parse(item) : null;
    } catch (error) {
      console.error(`Failed to get item ${key} from localStorage:`, error);
      return null;
    }
  }

  /**
   * Set a generic item in localStorage
   * @param key - The storage key
   * @param value - The value to store
   */
  setItem<T>(key: string, value: T): void {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch (error) {
      console.error(`Failed to set item ${key} in localStorage:`, error);
    }
  }

  /**
   * Remove a generic item from localStorage
   * @param key - The storage key
   */
  removeItem(key: string): void {
    try {
      localStorage.removeItem(key);
    } catch (error) {
      console.error(`Failed to remove item ${key} from localStorage:`, error);
    }
  }
}

// Export singleton instance
export const storage = new StorageUtil();

// Export individual functions for convenience
export const saveToken = storage.saveToken.bind(storage);
export const getToken = storage.getToken.bind(storage);
export const removeToken = storage.removeToken.bind(storage);
export const isAuthenticated = storage.isAuthenticated.bind(storage);
export const saveUser = storage.saveUser.bind(storage);
export const getUser = storage.getUser.bind(storage);
export const removeUser = storage.removeUser.bind(storage);
export const saveCurrentKB = storage.saveCurrentKB.bind(storage);
export const getCurrentKB = storage.getCurrentKB.bind(storage);
export const removeCurrentKB = storage.removeCurrentKB.bind(storage);
export const saveChatHistory = storage.saveChatHistory.bind(storage);
export const getChatHistory = storage.getChatHistory.bind(storage);
export const removeChatHistory = storage.removeChatHistory.bind(storage);
export const clearAllChatHistories = storage.clearAllChatHistories.bind(storage);
export const clearAll = storage.clearAll.bind(storage);
