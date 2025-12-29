/**
 * Central export point for all API services
 * Import services from this file for cleaner imports
 */

// Core API client and utilities
export { apiClient, tokenManager, API_BASE } from './api';

// Authentication service
export { authService } from './auth';
export type { LoginRequest, LoginResponse, APIError } from './auth';

// Knowledge Base service
export { knowledgeBaseService } from './knowledgeBase';
export type {
  KnowledgeBase,
  KnowledgeBaseCreate,
  KnowledgeBaseList,
  Dataset,
  DatasetList,
  DatasetUpload,
} from './knowledgeBase';

// QA service
export { qaService } from './qa';
export type {
  QARequest,
  QAResponse,
  QAStreamChunk,
  StreamCallback,
  StreamErrorCallback,
  StreamCompleteCallback,
} from './qa';
