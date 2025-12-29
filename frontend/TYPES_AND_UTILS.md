# TypeScript Types and Utilities Documentation

This directory contains TypeScript type definitions and utility functions for the Quiz-RAG frontend application.

## Directory Structure

```
src/
├── types/           # TypeScript type definitions
│   ├── auth.ts      # Authentication-related types
│   ├── knowledgeBase.ts  # Knowledge base and dataset types
│   ├── qa.ts        # Q&A and chat types
│   └── index.ts     # Re-exports all types
└── utils/           # Utility functions and constants
    ├── constants.ts # API endpoints, configuration, and constants
    ├── storage.ts   # LocalStorage management utilities
    ├── helpers.ts   # Common helper functions
    └── index.ts     # Re-exports all utilities
```

## Types

### Authentication Types (`types/auth.ts`)

```typescript
import { LoginRequest, TokenResponse, User } from '@/types';

// Login request payload
const loginRequest: LoginRequest = {
  username: 'john_doe',
  password: 'password123'
};

// Token response from server
const tokenResponse: TokenResponse = {
  access_token: 'eyJhbGciOiJIUzI1NiIs...',
  token_type: 'Bearer'
};

// User information
const user: User = {
  username: 'john_doe'
};
```

### Knowledge Base Types (`types/knowledgeBase.ts`)

```typescript
import { KnowledgeBase, Dataset, CreateKnowledgeBaseRequest } from '@/types';

// Knowledge base object
const kb: KnowledgeBase = {
  id: 'kb-123',
  name: 'Math Resources',
  description: 'Collection of math study materials',
  created_at: '2025-12-07T10:00:00Z',
  updated_at: '2025-12-07T10:00:00Z'
};

// Dataset object
const dataset: Dataset = {
  id: 'ds-456',
  kb_id: 'kb-123',
  name: 'Algebra Problems',
  file_name: 'algebra.pdf',
  subject: '数学',
  upload_status: 'completed',
  parsed_status: 'completed',
  created_at: '2025-12-07T10:00:00Z'
};

// Create knowledge base request
const createRequest: CreateKnowledgeBaseRequest = {
  name: 'Physics Resources',
  description: 'Physics study materials'
};
```

### Q&A Types (`types/qa.ts`)

```typescript
import { QARequest, QAResponse, Message, ChatHistory } from '@/types';

// Q&A request
const qaRequest: QARequest = {
  kb_id: 'kb-123',
  question: 'What is the Pythagorean theorem?'
};

// Q&A response
const qaResponse: QAResponse = {
  answer: 'The Pythagorean theorem states that...',
  chunks_used: [
    {
      content: 'Relevant text from the document...',
      metadata: {
        dataset_id: 'ds-456',
        dataset_name: 'Algebra Problems',
        file_name: 'algebra.pdf',
        subject: '数学',
        chunk_index: 0,
        score: 0.95
      }
    }
  ],
  created_at: '2025-12-07T10:00:00Z'
};

// Chat message
const message: Message = {
  role: 'user',
  content: 'What is the Pythagorean theorem?',
  timestamp: '2025-12-07T10:00:00Z'
};

// Chat history
const chatHistory: ChatHistory = {
  kb_id: 'kb-123',
  messages: [...]
};
```

## Utilities

### Constants (`utils/constants.ts`)

```typescript
import { API_BASE_URL, API_ENDPOINTS, APP_CONFIG } from '@/utils';

// API base URL (from environment variable or default)
console.log(API_BASE_URL); // 'http://localhost:8000'

// API endpoints
const loginUrl = API_ENDPOINTS.LOGIN; // '/auth/login'
const kbUrl = API_ENDPOINTS.KNOWLEDGE_BASE_BY_ID('kb-123'); // '/kb/kb-123'

// App configuration
const maxFileSize = APP_CONFIG.MAX_FILE_SIZE; // 10485760 (10MB)
const allowedTypes = APP_CONFIG.ALLOWED_FILE_TYPES; // ['.pdf', '.docx', ...]
const subjects = APP_CONFIG.SUBJECTS; // ['数学', '物理', ...]
```

### Storage (`utils/storage.ts`)

The storage utility provides a comprehensive LocalStorage wrapper with type safety and error handling.

```typescript
import {
  saveToken,
  getToken,
  removeToken,
  isAuthenticated,
  saveUser,
  getUser,
  saveCurrentKB,
  getCurrentKB,
  saveChatHistory,
  getChatHistory,
  clearAll
} from '@/utils';

// Token management
saveToken('eyJhbGciOiJIUzI1NiIs...');
const token = getToken(); // Returns token or null
removeToken();
const authenticated = isAuthenticated(); // Checks if token exists and is valid

// User management
saveUser({ username: 'john_doe' });
const user = getUser(); // Returns User object or null

// Knowledge base tracking
saveCurrentKB('kb-123');
const currentKB = getCurrentKB();

// Chat history management
saveChatHistory('kb-123', {
  kb_id: 'kb-123',
  messages: [...]
});
const history = getChatHistory('kb-123');

// Clear all stored data (e.g., on logout)
clearAll();
```

### Helper Functions (`utils/helpers.ts`)

```typescript
import {
  formatDate,
  formatFileSize,
  validateFile,
  truncateText,
  debounce,
  copyToClipboard,
  generateId,
  formatError
} from '@/utils';

// Date formatting
const formatted = formatDate('2025-12-07T10:00:00Z'); // '2025-12-07 10:00:00'
const dateOnly = formatDate('2025-12-07T10:00:00Z', false); // '2025-12-07'

// File size formatting
const size = formatFileSize(1024); // '1 KB'
const largeSize = formatFileSize(1048576); // '1 MB'

// File validation
const file = new File(['content'], 'document.pdf', { type: 'application/pdf' });
const validation = validateFile(file);
if (validation.isValid) {
  // File is valid
} else {
  console.error(validation.error);
}

// Text truncation
const short = truncateText('This is a long text', 10); // 'This is...'

// Debounced search
const debouncedSearch = debounce((query: string) => {
  // Search logic
}, 300);

// Copy to clipboard
const success = await copyToClipboard('Text to copy');

// Generate unique ID
const id = generateId(); // '1733568000000-a1b2c3d4'

// Error formatting
try {
  // API call
} catch (error) {
  const message = formatError(error); // Extracts user-friendly error message
}
```

## Usage Examples

### Complete Authentication Flow

```typescript
import { authService } from '@/services';
import { saveToken, saveUser, isAuthenticated } from '@/utils';
import type { LoginRequest } from '@/types';

async function login(credentials: LoginRequest) {
  try {
    const response = await authService.login(credentials);

    // Save token and user info
    saveToken(response.access_token);
    saveUser({ username: credentials.username });

    // Check authentication
    if (isAuthenticated()) {
      console.log('Login successful');
    }
  } catch (error) {
    console.error(formatError(error));
  }
}
```

### Knowledge Base Management

```typescript
import { kbService } from '@/services';
import { saveCurrentKB, getCurrentKB } from '@/utils';
import type { CreateKnowledgeBaseRequest } from '@/types';

async function createAndSelectKB(data: CreateKnowledgeBaseRequest) {
  const kb = await kbService.create(data);
  saveCurrentKB(kb.id);
  return kb;
}

function getActiveKB() {
  return getCurrentKB();
}
```

### File Upload with Validation

```typescript
import { datasetService } from '@/services';
import { validateFile, formatFileSize } from '@/utils';

async function uploadDataset(file: File, kbId: string) {
  // Validate file
  const validation = validateFile(file);
  if (!validation.isValid) {
    throw new Error(validation.error);
  }

  console.log(`Uploading ${file.name} (${formatFileSize(file.size)})`);

  // Upload file
  const dataset = await datasetService.upload({
    kb_id: kbId,
    file,
    name: file.name,
    subject: '数学'
  });

  return dataset;
}
```

### Chat with History

```typescript
import { qaService } from '@/services';
import { saveChatHistory, getChatHistory } from '@/utils';
import type { Message } from '@/types';

async function askQuestion(kbId: string, question: string) {
  // Get existing history
  const history = getChatHistory(kbId) || { kb_id: kbId, messages: [] };

  // Add user message
  const userMessage: Message = {
    role: 'user',
    content: question,
    timestamp: new Date().toISOString()
  };
  history.messages.push(userMessage);

  // Get answer
  const response = await qaService.ask({ kb_id: kbId, question });

  // Add assistant message
  const assistantMessage: Message = {
    role: 'assistant',
    content: response.answer,
    timestamp: response.created_at,
    chunks_used: response.chunks_used
  };
  history.messages.push(assistantMessage);

  // Save updated history
  saveChatHistory(kbId, history);

  return response;
}
```

## Best Practices

1. **Type Safety**: Always use the provided types for API requests and responses
2. **Error Handling**: Use `formatError()` to extract user-friendly error messages
3. **Storage**: Use the storage utilities instead of direct localStorage access
4. **Validation**: Validate files before uploading using `validateFile()`
5. **Formatting**: Use helper functions for consistent date and file size formatting
6. **Performance**: Use `debounce()` for search inputs and `throttle()` for scroll events

## Environment Variables

Create a `.env` file in the frontend root:

```env
VITE_API_BASE_URL=http://localhost:8000
```

The application will fall back to `http://localhost:8000` if not specified.
