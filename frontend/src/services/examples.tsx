/**
 * Example usage of API services
 * This file demonstrates how to use the API services in React components
 */

import { useState, useEffect } from 'react';
import {
  authService,
  knowledgeBaseService,
  qaService,
  type KnowledgeBase,
  type Dataset,
} from '../services';

/**
 * Example: Login Component
 */
export const LoginExample = () => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      await authService.login(username, password);
      // Redirect or update app state
      window.location.href = '/dashboard';
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleLogin}>
      <input
        type="text"
        value={username}
        onChange={(e) => setUsername(e.target.value)}
        placeholder="Username"
        required
      />
      <input
        type="password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        placeholder="Password"
        required
      />
      <button type="submit" disabled={loading}>
        {loading ? 'Logging in...' : 'Login'}
      </button>
      {error && <div className="error">{error}</div>}
    </form>
  );
};

/**
 * Example: Knowledge Base List Component
 */
export const KnowledgeBaseListExample = () => {
  const [kbs, setKbs] = useState<KnowledgeBase[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchKBs = async () => {
      try {
        const data = await knowledgeBaseService.getKnowledgeBases();
        setKbs(data.items);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load');
      } finally {
        setLoading(false);
      }
    };

    fetchKBs();
  }, []);

  const handleDelete = async (id: string) => {
    try {
      await knowledgeBaseService.deleteKnowledgeBase(id);
      setKbs(kbs.filter((kb) => kb.id !== id));
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Delete failed');
    }
  };

  if (loading) return <div>Loading...</div>;
  if (error) return <div>Error: {error}</div>;

  return (
    <div>
      {kbs.map((kb) => (
        <div key={kb.id}>
          <h3>{kb.name}</h3>
          <p>{kb.description}</p>
          <button onClick={() => handleDelete(kb.id)}>Delete</button>
        </div>
      ))}
    </div>
  );
};

/**
 * Example: File Upload Component
 */
export const FileUploadExample = ({ kbId }: { kbId: string }) => {
  const [file, setFile] = useState<File | null>(null);
  const [name, setName] = useState('');
  const [uploading, setUploading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;

    setUploading(true);
    try {
      const dataset = await knowledgeBaseService.uploadDataset(kbId, file, name);
      alert(`Dataset uploaded: ${dataset.id}`);
      setFile(null);
      setName('');
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Upload failed');
    } finally {
      setUploading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      <input
        type="text"
        value={name}
        onChange={(e) => setName(e.target.value)}
        placeholder="Dataset name"
        required
      />
      <input
        type="file"
        onChange={(e) => setFile(e.target.files?.[0] || null)}
        accept=".pdf,.doc,.docx,.txt"
        required
      />
      <button type="submit" disabled={uploading || !file}>
        {uploading ? 'Uploading...' : 'Upload'}
      </button>
    </form>
  );
};

/**
 * Example: QA with Streaming Component
 */
export const StreamingQAExample = ({ kbId }: { kbId: string }) => {
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState('');
  const [loading, setLoading] = useState(false);
  const [abortFn, setAbortFn] = useState<(() => void) | null>(null);

  const handleAsk = () => {
    if (!question.trim()) return;

    setAnswer('');
    setLoading(true);

    const abort = qaService.askQuestionStream(
      kbId,
      question,
      // On chunk received
      (chunk) => {
        setAnswer((prev) => prev + chunk);
      },
      // On error
      (error) => {
        console.error('Stream error:', error);
        setLoading(false);
        alert(error.message);
      },
      // On complete
      () => {
        setLoading(false);
        setAbortFn(null);
      }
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
      <div>
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask a question..."
          onKeyPress={(e) => e.key === 'Enter' && !loading && handleAsk()}
        />
        <button onClick={handleAsk} disabled={loading || !question.trim()}>
          Ask
        </button>
        {loading && <button onClick={handleCancel}>Cancel</button>}
      </div>
      <div className="answer">
        {answer || (loading ? 'Thinking...' : 'Answer will appear here')}
      </div>
    </div>
  );
};

/**
 * Example: Regular (Non-streaming) QA Component
 */
export const RegularQAExample = ({ kbId }: { kbId: string }) => {
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState('');
  const [sources, setSources] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);

  const handleAsk = async () => {
    if (!question.trim()) return;

    setLoading(true);
    setAnswer('');
    setSources([]);

    try {
      const response = await qaService.askQuestion(kbId, question);
      setAnswer(response.answer);
      setSources(response.chunks_used);
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Failed to get answer');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <div>
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask a question..."
          onKeyPress={(e) => e.key === 'Enter' && !loading && handleAsk()}
        />
        <button onClick={handleAsk} disabled={loading || !question.trim()}>
          {loading ? 'Asking...' : 'Ask'}
        </button>
      </div>
      {answer && (
        <div>
          <h3>Answer:</h3>
          <p>{answer}</p>
          {sources.length > 0 && (
            <div>
              <h4>Sources:</h4>
              <ul>
                {sources.map((source, i) => (
                  <li key={i}>{source}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

/**
 * Example: Protected Route Component
 */
export const ProtectedRoute = ({ children }: { children: React.ReactNode }) => {
  useEffect(() => {
    if (!authService.isAuthenticated()) {
      window.location.href = '/login';
    }
  }, []);

  if (!authService.isAuthenticated()) {
    return <div>Redirecting to login...</div>;
  }

  return <>{children}</>;
};
