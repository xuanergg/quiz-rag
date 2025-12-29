/**
 * Question & Answer API service
 * Handles QA operations with support for both regular and streaming responses
 */
import { apiClient, API_BASE, tokenManager } from './api';

/**
 * QA request payload
 */
export interface QARequest {
  kb_id: string;
  question: string;
}

/**
 * QA response
 */
export interface QAResponse {
  answer: string;
  chunks_used: string[];
  created_at: string;
}

/**
 * QA stream chunk
 */
export interface QAStreamChunk {
  text: string;
}

/**
 * Stream callback type
 */
export type StreamCallback = (chunk: string) => void;

/**
 * Stream error callback type
 */
export type StreamErrorCallback = (error: Error) => void;

/**
 * Stream completion callback type
 */
export type StreamCompleteCallback = () => void;

/**
 * QA service
 */
export const qaService = {
  /**
   * Ask a question and get a complete response
   * @param kb_id - Knowledge base ID
   * @param question - User's question
   * @returns Promise with answer and metadata
   * @throws Error if request fails
   */
  async askQuestion(kb_id: string, question: string): Promise<QAResponse> {
    try {
      const response = await apiClient.post<QAResponse>('/v1/qa/ask', {
        kb_id,
        question,
      });

      return response.data;
    } catch (error: any) {
      const errorMessage =
        error.response?.data?.detail ||
        error.response?.data?.message ||
        'Failed to get answer.';
      throw new Error(errorMessage);
    }
  },

  /**
   * Ask a question with streaming response (SSE)
   * @param kb_id - Knowledge base ID
   * @param question - User's question
   * @param onChunk - Callback for each chunk of the response
   * @param onError - Optional error callback
   * @param onComplete - Optional completion callback
   * @returns Function to abort the stream
   * @throws Error if stream setup fails
   */
  askQuestionStream(
    kb_id: string,
    question: string,
    onChunk: StreamCallback,
    onError?: StreamErrorCallback,
    onComplete?: StreamCompleteCallback
  ): () => void {
    // Get auth token
    const token = tokenManager.getToken();
    if (!token) {
      const error = new Error('Not authenticated');
      if (onError) {
        onError(error);
      }
      throw error;
    }

    // Create abort controller for cancellation
    const abortController = new AbortController();

    // Construct SSE URL
    const url = `${API_BASE}/v1/qa/ask-stream`;

    // Create EventSource-like connection using fetch with POST
    fetch(url, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json',
        'Accept': 'text/event-stream',
      },
      body: JSON.stringify({
        kb_id,
        question,
      }),
      signal: abortController.signal,
    })
      .then(async (response) => {
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }

        const reader = response.body?.getReader();
        if (!reader) {
          throw new Error('Response body is not readable');
        }

        const decoder = new TextDecoder();
        let buffer = '';

        try {
          while (true) {
            const { done, value } = await reader.read();

            if (done) {
              // Stream complete
              if (onComplete) {
                onComplete();
              }
              break;
            }

            // Decode chunk
            buffer += decoder.decode(value, { stream: true });

            // Process complete SSE messages
            const lines = buffer.split('\n');
            buffer = lines.pop() || ''; // Keep incomplete line in buffer

            for (const line of lines) {
              if (line.startsWith('data: ')) {
                const data = line.slice(6).trim();

                // Check for end of stream marker
                if (data === '[DONE]') {
                  if (onComplete) {
                    onComplete();
                  }
                  reader.cancel();
                  return;
                }

                try {
                  // Parse JSON chunk
                  const chunk: QAStreamChunk = JSON.parse(data);
                  if (chunk.text) {
                    onChunk(chunk.text);
                  }
                } catch (parseError) {
                  console.error('Failed to parse SSE chunk:', parseError);
                  // Continue processing other chunks
                }
              }
            }
          }
        } catch (error) {
          if (error instanceof Error && error.name === 'AbortError') {
            // Stream was aborted intentionally
            console.log('Stream aborted');
          } else {
            throw error;
          }
        } finally {
          reader.releaseLock();
        }
      })
      .catch((error) => {
        if (error.name !== 'AbortError') {
          console.error('Stream error:', error);
          if (onError) {
            onError(error instanceof Error ? error : new Error(String(error)));
          }
        }
      });

    // Return abort function
    return () => {
      abortController.abort();
    };
  },

  /**
   * Alternative streaming implementation using EventSource
   * Note: EventSource doesn't support custom headers, so token must be in query params
   * This is less secure but simpler. Use askQuestionStream for production.
   * @param kb_id - Knowledge base ID
   * @param question - User's question
   * @param onChunk - Callback for each chunk of the response
   * @param onError - Optional error callback
   * @param onComplete - Optional completion callback
   * @returns Function to close the EventSource
   */
  askQuestionStreamEventSource(
    kb_id: string,
    question: string,
    onChunk: StreamCallback,
    onError?: StreamErrorCallback,
    onComplete?: StreamCompleteCallback
  ): () => void {
    // Get auth token
    const token = tokenManager.getToken();
    if (!token) {
      const error = new Error('Not authenticated');
      if (onError) {
        onError(error);
      }
      throw error;
    }

    // Build query parameters (including token for EventSource)
    const params = new URLSearchParams({
      kb_id,
      question,
      token, // Include token in query for EventSource
    });

    // Construct SSE URL
    const url = `${API_BASE}/v1/qa/ask-stream?${params.toString()}`;

    // Create EventSource
    const eventSource = new EventSource(url);

    // Handle messages
    eventSource.onmessage = (event) => {
      const data = event.data.trim();

      // Check for end of stream
      if (data === '[DONE]') {
        if (onComplete) {
          onComplete();
        }
        eventSource.close();
        return;
      }

      try {
        const chunk: QAStreamChunk = JSON.parse(data);
        if (chunk.text) {
          onChunk(chunk.text);
        }
      } catch (parseError) {
        console.error('Failed to parse SSE chunk:', parseError);
      }
    };

    // Handle errors
    eventSource.onerror = (event) => {
      console.error('EventSource error:', event);
      if (onError) {
        onError(new Error('Stream connection failed'));
      }
      eventSource.close();
    };

    // Return close function
    return () => {
      eventSource.close();
    };
  },
};
