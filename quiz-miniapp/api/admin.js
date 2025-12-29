/**
 * 管理端 API
 */
import { get, post, put, del } from './request'

/**
 * 获取首页数据（仪表盘）
 */
export const getHomeData = () => {
  return get('/admin/home')
}

/**
 * 获取教师列表
 * @param {Object} params 查询参数
 */
export const getTeacherList = (params = {}) => {
  return get('/admin/teachers', params)
}

/**
 * 获取教师详情
 * @param {String} teacherId 教师ID
 */
export const getTeacherDetail = (teacherId) => {
  return get(`/admin/teachers/${teacherId}`)
}

/**
 * 创建教师
 * @param {Object} teacher 教师数据
 */
export const createTeacher = (teacher) => {
  return post('/admin/teachers', teacher)
}

/**
 * 更新教师
 * @param {String} teacherId 教师ID
 * @param {Object} teacher 教师数据
 */
export const updateTeacher = (teacherId, teacher) => {
  return put(`/admin/teachers/${teacherId}`, teacher)
}

/**
 * 删除教师
 * @param {String} teacherId 教师ID
 */
export const deleteTeacher = (teacherId) => {
  return del(`/admin/teachers/${teacherId}`)
}

/**
 * 获取学生列表
 * @param {Object} params 查询参数
 */
export const getStudentList = (params = {}) => {
  return get('/admin/students', params)
}

/**
 * 获取学生详情
 * @param {String} studentId 学生ID
 */
export const getStudentDetail = (studentId) => {
  return get(`/admin/students/${studentId}`)
}

/**
 * 创建学生
 * @param {Object} student 学生数据
 */
export const createStudent = (student) => {
  return post('/admin/students', student)
}

/**
 * 更新学生
 * @param {String} studentId 学生ID
 * @param {Object} student 学生数据
 */
export const updateStudent = (studentId, student) => {
  return put(`/admin/students/${studentId}`, student)
}

/**
 * 删除学生
 * @param {String} studentId 学生ID
 */
export const deleteStudent = (studentId) => {
  return del(`/admin/students/${studentId}`)
}

/**
 * 批量操作学生
 * @param {Array} studentIds 学生ID列表
 * @param {String} action 操作类型
 */
export const batchStudentAction = (studentIds, action) => {
  return post('/admin/students/batch-action', {
    studentIds,
    action
  })
}

/**
 * 发起整体考试
 * @param {Object} exam 考试数据
 */
export const launchExam = (exam) => {
  return post('/admin/exams/launch', exam)
}

/**
 * 获取学生答题总览
 * @param {Object} params 查询参数
 */
export const getAnswerOverview = (params = {}) => {
  return get('/admin/answer-overview', params)
}

/**
 * 获取阅卷总览
 * @param {Object} params 查询参数
 */
export const getReviewOverview = (params = {}) => {
  return get('/admin/review-overview', params)
}

/**
 * 获取任教信息列表
 * @param {Object} params 查询参数
 */
export const getTeachingList = (params = {}) => {
  return get('/admin/teaching', params)
}

/**
 * 设置任教信息
 * @param {Object} teaching 任教信息
 */
export const setTeaching = (teaching) => {
  return post('/admin/teaching', teaching)
}

/**
 * 更新任教信息
 * @param {String} teachingId 任教信息ID
 * @param {Object} teaching 任教信息
 */
export const updateTeaching = (teachingId, teaching) => {
  return put(`/admin/teaching/${teachingId}`, teaching)
}

/**
 * 删除任教信息
 * @param {String} teachingId 任教信息ID
 */
export const deleteTeaching = (teachingId) => {
  return del(`/admin/teaching/${teachingId}`)
}

