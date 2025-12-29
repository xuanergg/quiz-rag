/**
 * Knowledge Base API service
 * Handles knowledge base and dataset operations
 */
import { apiClient } from './api';

/**
 * Knowledge Base creation payload
 */
export interface KnowledgeBaseCreate {
  name: string;
  description?: string;
}

/**
 * Knowledge Base response
 */
export interface KnowledgeBase {
  id: string;
  name: string;
  description?: string;
  created_at: string;
  updated_at: string;
}

/**
 * Knowledge Base list response
 */
export interface KnowledgeBaseList {
  items: KnowledgeBase[];
  total: number;
}

/**
 * Dataset response
 */
export interface Dataset {
  id: string;
  kb_id: string;
  name: string;
  file_name: string;
  subject?: string;
  upload_status: 'pending' | 'uploading' | 'completed' | 'failed';
  parsed_status: 'pending' | 'parsing' | 'completed' | 'failed';
  created_at: string;
}

/**
 * Dataset list response
 */
export interface DatasetList {
  items: Dataset[];
  total: number;
}

/**
 * Dataset upload payload
 */
export interface DatasetUpload {
  kb_id: string;
  name: string;
  file: File;
}

/**
 * Knowledge Base service
 */
export const knowledgeBaseService = {
  /**
   * Get all knowledge bases
   * @returns Promise with list of knowledge bases
   * @throws Error if request fails
   */
  async getKnowledgeBases(): Promise<KnowledgeBaseList> {
    try {
      const response = await apiClient.get<KnowledgeBaseList>('/v1/knowledge-base');
      return response.data;
    } catch (error: any) {
      const errorMessage =
        error.response?.data?.detail ||
        error.response?.data?.message ||
        'Failed to fetch knowledge bases.';
      throw new Error(errorMessage);
    }
  },

  /**
   * Create a new knowledge base
   * @param data - Knowledge base creation data
   * @returns Promise with created knowledge base
   * @throws Error if creation fails
   */
  async createKnowledgeBase(data: KnowledgeBaseCreate): Promise<KnowledgeBase> {
    try {
      const response = await apiClient.post<KnowledgeBase>('/v1/knowledge-base', data);
      return response.data;
    } catch (error: any) {
      const errorMessage =
        error.response?.data?.detail ||
        error.response?.data?.message ||
        'Failed to create knowledge base.';
      throw new Error(errorMessage);
    }
  },

  /**
   * Delete a knowledge base
   * @param id - Knowledge base ID
   * @returns Promise that resolves when deletion is complete
   * @throws Error if deletion fails
   */
  async deleteKnowledgeBase(id: string): Promise<void> {
    try {
      await apiClient.delete(`/v1/knowledge-base/${id}`);
    } catch (error: any) {
      const errorMessage =
        error.response?.data?.detail ||
        error.response?.data?.message ||
        'Failed to delete knowledge base.';
      throw new Error(errorMessage);
    }
  },

  /**
   * Get all datasets for a knowledge base
   * @param kb_id - Knowledge base ID
   * @returns Promise with list of datasets
   * @throws Error if request fails
   */
  async getDatasets(kb_id: string): Promise<DatasetList> {
    try {
      const response = await apiClient.get<DatasetList>(`/v1/dataset`, {
        params: { kb_id },
      });
      return response.data;
    } catch (error: any) {
      const errorMessage =
        error.response?.data?.detail ||
        error.response?.data?.message ||
        'Failed to fetch datasets.';
      throw new Error(errorMessage);
    }
  },

  /**
   * Upload a dataset to a knowledge base
   * @param kb_id - Knowledge base ID
   * @param file - File to upload
   * @param name - Dataset name
   * @param subject - Subject name (optional, defaults to "通用")
   * @param onProgress - Progress callback (optional)
   * @returns Promise with created dataset
   * @throws Error if upload fails
   */
  async uploadDataset(
    kb_id: string,
    file: File,
    name: string,
    subject?: string,
    onProgress?: (progress: number) => void
  ): Promise<Dataset> {
    try {
      // Create FormData for file upload
      const formData = new FormData();
      formData.append('file', file);
      formData.append('kb_id', kb_id);
      formData.append('name', name);
      if (subject) {
        formData.append('subject', subject);
      }

      const response = await apiClient.post<Dataset>('/v1/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        timeout: 300000, // 5 minutes timeout for file upload
        // Add upload progress tracking
        onUploadProgress: (progressEvent) => {
          if (progressEvent.total) {
            const percentCompleted = Math.round(
              (progressEvent.loaded * 100) / progressEvent.total
            );
            console.log(`Upload progress: ${percentCompleted}%`);
            if (onProgress) {
              onProgress(percentCompleted);
            }
          }
        },
      });

      return response.data;
    } catch (error: any) {
      const errorMessage =
        error.response?.data?.detail ||
        error.response?.data?.message ||
        'Failed to upload dataset.';
      throw new Error(errorMessage);
    }
  },

  /**
   * Delete a dataset
   * @param id - Dataset ID
   * @returns Promise that resolves when deletion is complete
   * @throws Error if deletion fails
   */
  async deleteDataset(id: string): Promise<void> {
    try {
      await apiClient.delete(`/v1/dataset/${id}`);
    } catch (error: any) {
      const errorMessage =
        error.response?.data?.detail ||
        error.response?.data?.message ||
        'Failed to delete dataset.';
      throw new Error(errorMessage);
    }
  },

  /**
   * Get a single dataset by ID
   * @param id - Dataset ID
   * @returns Promise with dataset details
   * @throws Error if request fails
   */
  async getDataset(id: string): Promise<Dataset> {
    try {
      const response = await apiClient.get<Dataset>(`/v1/dataset/${id}`);
      return response.data;
    } catch (error: any) {
      const errorMessage =
        error.response?.data?.detail ||
        error.response?.data?.message ||
        'Failed to fetch dataset.';
      throw new Error(errorMessage);
    }
  },
};
