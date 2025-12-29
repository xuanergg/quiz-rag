/**
 * 教师端 API
 */
import { get, post, put, del } from './request'

/**
 * 获取首页数据
 */
export const getHomeData = () => {
  return get('/teacher/home')
}

/**
 * 获取试题列表
 * @param {Object} params 查询参数
 */
export const getQuestionList = (params = {}) => {
  return get('/teacher/questions', params)
}

/**
 * 获取试题详情
 * @param {String} questionId 题目ID
 */
export const getQuestionDetail = (questionId) => {
  return get(`/teacher/questions/${questionId}`)
}

/**
 * 创建试题
 * @param {Object} question 题目数据
 */
export const createQuestion = (question) => {
  return post('/teacher/questions', question)
}

/**
 * 更新试题
 * @param {String} questionId 题目ID
 * @param {Object} question 题目数据
 */
export const updateQuestion = (questionId, question) => {
  return put(`/teacher/questions/${questionId}`, question)
}

/**
 * 删除试题
 * @param {String} questionId 题目ID
 */
export const deleteQuestion = (questionId) => {
  return del(`/teacher/questions/${questionId}`)
}

/**
 * 批量删除试题
 * @param {Array} questionIds 题目ID列表
 */
export const batchDeleteQuestions = (questionIds) => {
  return post('/teacher/questions/batch-delete', {
    questionIds
  })
}

/**
 * 获取试卷列表
 * @param {Object} params 查询参数
 */
export const getPaperList = (params = {}) => {
  return get('/teacher/papers', params)
}

/**
 * 创建试卷
 * @param {Object} paper 试卷数据
 */
export const createPaper = (paper) => {
  return post('/teacher/papers', paper)
}

/**
 * 更新试卷
 * @param {String} paperId 试卷ID
 * @param {Object} paper 试卷数据
 */
export const updatePaper = (paperId, paper) => {
  return put(`/teacher/papers/${paperId}`, paper)
}

/**
 * 删除试卷
 * @param {String} paperId 试卷ID
 */
export const deletePaper = (paperId) => {
  return del(`/teacher/papers/${paperId}`)
}

/**
 * 智能组卷
 * @param {Object} config 组卷配置
 */
export const smartCompose = (config) => {
  return post('/teacher/papers/smart-compose', config)
}

/**
 * 发布考试
 * @param {Object} exam 考试数据
 */
export const publishExam = (exam) => {
  return post('/teacher/exams', exam)
}

/**
 * 获取考试列表
 * @param {Object} params 查询参数
 */
export const getExamList = (params = {}) => {
  return get('/teacher/exams', params)
}

/**
 * 获取学生列表
 * @param {Object} params 查询参数
 */
export const getStudentList = (params = {}) => {
  return get('/teacher/students', params)
}

/**
 * 获取学生详情
 * @param {String} studentId 学生ID
 */
export const getStudentDetail = (studentId) => {
  return get(`/teacher/students/${studentId}`)
}

/**
 * 获取答题情况
 * @param {String} examId 考试ID
 */
export const getAnswerStatus = (examId) => {
  return get(`/teacher/exams/${examId}/answer-status`)
}

/**
 * 获取待批改列表
 * @param {Object} params 查询参数
 */
export const getReviewList = (params = {}) => {
  return get('/teacher/reviews', params)
}

/**
 * 批改试卷
 * @param {String} reviewId 批改ID
 * @param {Object} scores 评分数据
 */
export const reviewPaper = (reviewId, scores) => {
  return post(`/teacher/reviews/${reviewId}`, {
    scores
  })
}

/**
 * 获取班级列表
 * @param {Object} params 查询参数
 */
export const getClassList = (params = {}) => {
  return get('/teacher/classes', params)
}

/**
 * 获取班级详情
 * @param {String} classId 班级ID
 */
export const getClassDetail = (classId) => {
  return get(`/teacher/classes/${classId}`)
}

/**
 * 获取成绩分析
 * @param {String} examId 考试ID
 * @param {String} classId 班级ID（可选）
 */
export const getScoreAnalysis = (examId, classId = '') => {
  return get('/teacher/score-analysis', {
    examId,
    classId
  })
}

/**
 * 获取错题分析
 * @param {String} examId 考试ID
 * @param {String} classId 班级ID（可选）
 */
export const getWrongAnalysis = (examId, classId = '') => {
  return get('/teacher/wrong-analysis', {
    examId,
    classId
  })
}

