/**
 * 学生端 API
 */
import { get, post, put, del } from './request'

/**
 * 获取首页数据
 */
export const getHomeData = () => {
  return get('/student/home')
}

/**
 * 获取试卷列表
 * @param {Object} params 查询参数
 */
export const getPaperList = (params = {}) => {
  return get('/student/papers', params)
}

/**
 * 获取试卷详情
 * @param {String} paperId 试卷ID
 */
export const getPaperDetail = (paperId) => {
  return get(`/student/papers/${paperId}`)
}

/**
 * 开始答题
 * @param {String} paperId 试卷ID
 * @param {String} type 类型：exam/practice
 */
export const startExam = (paperId, type = 'practice') => {
  return post('/student/exam/start', {
    paperId,
    type
  })
}

/**
 * 提交答案
 * @param {String} examId 考试ID
 * @param {Array} answers 答案列表
 */
export const submitAnswer = (examId, answers) => {
  return post(`/student/exam/${examId}/submit`, {
    answers
  })
}

/**
 * 保存答案（暂存）
 * @param {String} examId 考试ID
 * @param {String} questionId 题目ID
 * @param {Any} answer 答案
 */
export const saveAnswer = (examId, questionId, answer) => {
  return post(`/student/exam/${examId}/save`, {
    questionId,
    answer
  })
}

/**
 * 收藏题目
 * @param {String} questionId 题目ID
 */
export const collectQuestion = (questionId) => {
  return post(`/student/questions/${questionId}/collect`)
}

/**
 * 取消收藏
 * @param {String} questionId 题目ID
 */
export const uncollectQuestion = (questionId) => {
  return del(`/student/questions/${questionId}/collect`)
}

/**
 * 搜题
 * @param {String} keyword 关键词
 * @param {String} image 图片URL（拍照搜题）
 */
export const searchQuestion = (keyword, image = '') => {
  return post('/student/questions/search', {
    keyword,
    image
  })
}

/**
 * 创建定制练习
 * @param {Object} config 练习配置
 */
export const createPractice = (config) => {
  return post('/student/practice/create', config)
}

/**
 * 获取成绩报告列表
 * @param {Object} params 查询参数
 */
export const getReportList = (params = {}) => {
  return get('/student/reports', params)
}

/**
 * 获取成绩报告详情
 * @param {String} reportId 报告ID
 */
export const getReportDetail = (reportId) => {
  return get(`/student/reports/${reportId}`)
}

/**
 * 获取错题集
 * @param {Object} params 查询参数
 */
export const getWrongQuestions = (params = {}) => {
  return get('/student/wrong-questions', params)
}

/**
 * 重新练习错题
 * @param {Array} questionIds 题目ID列表
 */
export const redoWrongQuestions = (questionIds) => {
  return post('/student/wrong-questions/redo', {
    questionIds
  })
}

/**
 * 获取学习统计
 */
export const getStudyStats = () => {
  return get('/student/stats')
}

/**
 * 获取收藏列表
 * @param {Object} params 查询参数
 */
export const getCollectList = (params = {}) => {
  return get('/student/collects', params)
}

