# API Services Documentation

This directory contains all API service modules for the Quiz RAG frontend application.

## Structure

```
services/
├── api.ts              # Axios instance with interceptors
├── auth.ts             # Authentication API
├── knowledgeBase.ts    # Knowledge Base & Dataset API
├── qa.ts               # Question & Answer API (regular & streaming)
└── index.ts            # Central export point
```

## Usage

### Import Services

```typescript
// Import specific services
import { authService, knowledgeBaseService, qaService } from '@/services';

// Import types
import type { KnowledgeBase, QAResponse } from '@/services';
```

### Authentication

```typescript
import { authService } from '@/services';

// Login
try {
  const response = await authService.login('username', 'password');
  console.log('Login successful:', response.access_token);
} catch (error) {
  console.error('Login failed:', error.message);
}

// Logout
authService.logout();

// Check authentication status
const isLoggedIn = authService.isAuthenticated();
```

### Knowledge Base Management

```typescript
import { knowledgeBaseService } from '@/services';

// Get all knowledge bases
const kbList = await knowledgeBaseService.getKnowledgeBases();
console.log('Knowledge bases:', kbList.items);

// Create knowledge base
const newKB = await knowledgeBaseService.createKnowledgeBase({
  name: 'Math Knowledge Base',
  description: 'Contains math exam questions',
});

// Delete knowledge base
await knowledgeBaseService.deleteKnowledgeBase(kbId);

// Get datasets for a knowledge base
const datasets = await knowledgeBaseService.getDatasets(kbId);

// Upload dataset
const file = document.querySelector('input[type="file"]').files[0];
const dataset = await knowledgeBaseService.uploadDataset(
  kbId,
  file,
  'Math Exam 2024'
);
```

### Question & Answer

#### Regular (Non-streaming) QA

```typescript
import { qaService } from '@/services';

try {
  const response = await qaService.askQuestion(kbId, 'What is calculus?');
  console.log('Answer:', response.answer);
  console.log('Sources:', response.chunks_used);
} catch (error) {
  console.error('QA failed:', error.message);
}
```

#### Streaming QA (Server-Sent Events)

```typescript
import { qaService } from '@/services';

// Using fetch-based streaming (recommended for production)
const abort = qaService.askQuestionStream(
  kbId,
  'Explain derivatives',
  // onChunk callback
  (chunk) => {
    console.log('Received chunk:', chunk);
    // Update UI with chunk
    setAnswer((prev) => prev + chunk);
  },
  // onError callback (optional)
  (error) => {
    console.error('Stream error:', error);
  },
  // onComplete callback (optional)
  () => {
    console.log('Stream complete');
    setLoading(false);
  }
);

// Abort stream if needed
const handleCancel = () => {
  abort();
};
```

#### Alternative EventSource Streaming

```typescript
// Using EventSource (simpler but less secure)
const closeStream = qaService.askQuestionStreamEventSource(
  kbId,
  'What is integration?',
  (chunk) => setAnswer((prev) => prev + chunk),
  (error) => console.error(error),
  () => setLoading(false)
);

// Close stream
closeStream();
```

## React Component Example

```typescript
import { useState } from 'react';
import { qaService } from '@/services';

export const QuestionForm = ({ kbId }: { kbId: string }) => {
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState('');
  const [loading, setLoading] = useState(false);
  const [abortFn, setAbortFn] = useState<(() => void) | null>(null);

  const handleAsk = async () => {
    setAnswer('');
    setLoading(true);

    const abort = qaService.askQuestionStream(
      kbId,
      question,
      (chunk) => setAnswer((prev) => prev + chunk),
      (error) => {
        console.error(error);
        setLoading(false);
      },
      () => setLoading(false)
    );

    setAbortFn(() => abort);
  };

  const handleCancel = () => {
    if (abortFn) {
      abortFn();
      setAbortFn(null);
      setLoading(false);
    }
  };

  return (
    <div>
      <input
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
        placeholder="Ask a question..."
      />
      <button onClick={handleAsk} disabled={loading}>
        Ask
      </button>
      {loading && <button onClick={handleCancel}>Cancel</button>}
      <div>{answer}</div>
    </div>
  );
};
```

## Error Handling

All services use try-catch blocks and throw descriptive errors:

```typescript
try {
  const result = await knowledgeBaseService.createKnowledgeBase(data);
} catch (error) {
  // Error messages are user-friendly and can be displayed directly
  message.error(error.message);
}
```

## Authentication Flow

1. User logs in → `authService.login()` stores token in localStorage
2. Axios interceptor automatically adds token to all requests
3. On 401 error → Interceptor clears token and redirects to login
4. User logs out → `authService.logout()` clears token and redirects

## TypeScript Types

All services export TypeScript interfaces for:
- Request payloads
- Response data
- Error structures

This ensures type safety throughout the application.

## Features

### API Client (`api.ts`)
- ✅ Axios instance with 30s timeout
- ✅ Automatic Authorization header injection
- ✅ Response/Error interceptors
- ✅ Auto-redirect to login on 401
- ✅ Token management utilities

### Auth Service (`auth.ts`)
- ✅ Login with username/password
- ✅ Logout with token cleanup
- ✅ Authentication status check
- ✅ Error handling with user-friendly messages

### Knowledge Base Service (`knowledgeBase.ts`)
- ✅ CRUD operations for knowledge bases
- ✅ Dataset management (list, upload, delete)
- ✅ File upload with progress tracking
- ✅ FormData handling for multipart uploads

### QA Service (`qa.ts`)
- ✅ Regular question answering
- ✅ Streaming responses with SSE
- ✅ Two streaming implementations (fetch & EventSource)
- ✅ Stream cancellation support
- ✅ Chunk-by-chunk processing
- ✅ Error and completion callbacks

## Best Practices

1. Always handle errors in components
2. Use streaming for better UX on long responses
3. Cancel streams when component unmounts
4. Display loading states during API calls
5. Show user-friendly error messages
