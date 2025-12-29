/**
 * 试卷结构化上传API服务
 */

import { apiClient } from './api';

export interface QuizUploadResponse {
  quiz_id: string;
  message: string;
  status: string;
}

export interface QuizResultResponse {
  quiz_id: string;
  file_name: string;
  subject: string;
  exam_title: string;
  status: 'uploaded' | 'processing' | 'completed' | 'failed';
  created_at: string;
  structured_content?: string;
  original_content?: string;
  images?: Array<{
    index: number;
    url: string;
    uploaded: boolean;
  }>;
  quality_score?: {
    score: number;
    completeness: number;
    format: number;
    fields: number;
    knowledge_points: number;
    question_type: number;
    issues: string[];
    suggestions: string[];
  };
  metadata?: any;
  completed_at?: string;
  error_message?: string;
}

/**
 * 上传试卷进行结构化处理
 */
export const uploadQuiz = async (
  file: File,
  subject: string,
  examTitle?: string
): Promise<QuizUploadResponse> => {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('subject', subject);
  if (examTitle) {
    formData.append('exam_title', examTitle);
  }

  const response = await apiClient.post<QuizUploadResponse>(
    '/v1/upload/quiz',
    formData,
    {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      timeout: 180000, // 3分钟超时（用于大文件上传）
    }
  );

  return response.data;
};

/**
 * 获取试卷结构化结果
 */
export const getQuizResult = async (quizId: string): Promise<QuizResultResponse> => {
  const response = await apiClient.get<QuizResultResponse>(
    `/v1/upload/quiz/${quizId}`
  );

  return response.data;
};

/**
 * 轮询获取试卷结果（直到完成或失败）
 */
export const pollQuizResult = async (
  quizId: string,
  onProgress?: (status: string) => void,
  maxAttempts: number = 60,
  interval: number = 5000
): Promise<QuizResultResponse> => {
  let attempts = 0;

  return new Promise((resolve, reject) => {
    const poll = async () => {
      try {
        attempts++;

        const result = await getQuizResult(quizId);

        if (onProgress) {
          onProgress(result.status);
        }

        // 如果完成或失败，停止轮询
        if (result.status === 'completed' || result.status === 'failed') {
          resolve(result);
          return;
        }

        // 如果超过最大尝试次数
        if (attempts >= maxAttempts) {
          reject(new Error('轮询超时'));
          return;
        }

        // 继续轮询
        setTimeout(poll, interval);
      } catch (error) {
        reject(error);
      }
    };

    poll();
  });
};

export default {
  uploadQuiz,
  getQuizResult,
  pollQuizResult,
};
