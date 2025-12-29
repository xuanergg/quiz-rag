export interface KnowledgeBase {
  id: string;
  name: string;
  description: string;
  created_at: string;
  updated_at: string;
}

export interface Dataset {
  id: string;
  kb_id: string;
  name: string;
  file_name: string;
  subject: string;
  upload_status: string;
  parsed_status: string;
  created_at: string;
}

export interface CreateKnowledgeBaseRequest {
  name: string;
  description?: string;
}

export interface UploadDatasetRequest {
  kb_id: string;
  file: File;
  name: string;
  subject: string;
}

export interface DatasetListResponse {
  datasets: Dataset[];
  total: number;
}
