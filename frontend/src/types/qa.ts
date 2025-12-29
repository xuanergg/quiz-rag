export interface QARequest {
  kb_id: string;
  question: string;
}

export interface ChunkMetadata {
  dataset_id: string;
  dataset_name: string;
  file_name: string;
  subject: string;
  chunk_index: number;
  score?: number;
}

export interface ChunkInfo {
  content: string;
  metadata: ChunkMetadata;
}

export interface QAResponse {
  answer: string;
  chunks_used: ChunkInfo[];
  created_at: string;
}

export interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  chunks_used?: ChunkInfo[];
}

export interface ChatHistory {
  kb_id: string;
  messages: Message[];
}

export interface Conversation {
  id: string;
  title: string;
  kb_id: string;
  kb_name: string;
  messages: Message[];
  created_at: string;
  updated_at: string;
}
