// API Configuration
export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

// API Endpoints
export const API_ENDPOINTS = {
  // Authentication
  LOGIN: '/auth/login',
  REGISTER: '/auth/register',

  // Knowledge Base
  KNOWLEDGE_BASES: '/kb',
  KNOWLEDGE_BASE_BY_ID: (id: string) => `/kb/${id}`,

  // Datasets
  DATASETS: '/datasets',
  DATASET_BY_ID: (id: string) => `/datasets/${id}`,
  UPLOAD_DATASET: '/datasets/upload',
  PARSE_DATASET: (id: string) => `/datasets/${id}/parse`,

  // Q&A
  ASK_QUESTION: '/qa/ask',
  CHAT_HISTORY: '/qa/history',
} as const;

// Storage Keys
export const STORAGE_KEYS = {
  ACCESS_TOKEN: 'access_token',
  REFRESH_TOKEN: 'refresh_token',
  USER_INFO: 'user_info',
  CURRENT_KB: 'current_kb',
  CHAT_HISTORY: 'chat_history',
} as const;

// Application Constants
export const APP_CONFIG = {
  TOKEN_TYPE: 'Bearer',
  MAX_FILE_SIZE: 10 * 1024 * 1024, // 10MB
  ALLOWED_FILE_TYPES: [
    '.pdf',
    '.docx',
    '.doc',
    '.txt',
    '.md',
  ],
  SUBJECTS: [
    '数学',
    '物理',
    '化学',
    '生物',
    '语文',
    '英语',
    '历史',
    '地理',
    '政治',
    '其他',
  ],
  UPLOAD_STATUS: {
    PENDING: 'pending',
    UPLOADING: 'uploading',
    COMPLETED: 'completed',
    FAILED: 'failed',
  },
  PARSE_STATUS: {
    PENDING: 'pending',
    PARSING: 'parsing',
    COMPLETED: 'completed',
    FAILED: 'failed',
  },
} as const;

// UI Constants
export const UI_CONFIG = {
  TOAST_DURATION: 3000,
  DEBOUNCE_DELAY: 300,
  PAGINATION_PAGE_SIZE: 10,
  MAX_CHAT_HISTORY_DISPLAY: 50,
} as const;

// Error Messages
export const ERROR_MESSAGES = {
  NETWORK_ERROR: '网络错误，请检查您的网络连接',
  UNAUTHORIZED: '未授权，请重新登录',
  FORBIDDEN: '权限不足',
  NOT_FOUND: '资源未找到',
  SERVER_ERROR: '服务器错误，请稍后重试',
  VALIDATION_ERROR: '数据验证失败',
  FILE_TOO_LARGE: '文件大小超过限制',
  INVALID_FILE_TYPE: '不支持的文件类型',
  UPLOAD_FAILED: '文件上传失败',
  PARSE_FAILED: '文件解析失败',
} as const;

// Success Messages
export const SUCCESS_MESSAGES = {
  LOGIN_SUCCESS: '登录成功',
  REGISTER_SUCCESS: '注册成功',
  KB_CREATED: '知识库创建成功',
  KB_UPDATED: '知识库更新成功',
  KB_DELETED: '知识库删除成功',
  DATASET_UPLOADED: '数据集上传成功',
  DATASET_DELETED: '数据集删除成功',
  PARSE_STARTED: '开始解析文件',
  PARSE_COMPLETED: '文件解析完成',
} as const;
