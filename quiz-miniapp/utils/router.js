/**
 * 路由工具函数
 */

/**
 * 跳转到登录页
 * @param {String} role 角色：student/teacher/admin
 */
export const navigateToLogin = (role = '') => {
  uni.reLaunch({
    url: `/pages/login/login${role ? `?role=${role}` : ''}`
  })
}

/**
 * 跳转到学生端首页
 */
export const navigateToStudentHome = () => {
  uni.switchTab({
    url: '/pages-student/home/home'
  })
}

/**
 * 跳转到教师端首页
 */
export const navigateToTeacherHome = () => {
  uni.switchTab({
    url: '/pages-teacher/home/home'
  })
}

/**
 * 跳转到管理端首页
 */
export const navigateToAdminHome = () => {
  uni.switchTab({
    url: '/pages-admin/home/home'
  })
}

/**
 * 根据角色跳转到对应首页
 * @param {String} role 角色
 */
export const navigateToHomeByRole = (role) => {
  switch (role) {
    case 'student':
      navigateToStudentHome()
      break
    case 'teacher':
      navigateToTeacherHome()
      break
    case 'admin':
      navigateToAdminHome()
      break
    default:
      navigateToLogin()
  }
}

/**
 * 返回上一页
 */
export const navigateBack = () => {
  uni.navigateBack()
}

/**
 * 跳转页面（保留当前页面）
 * @param {String} url 页面路径
 * @param {Object} params 参数对象
 */
export const navigateTo = (url, params = {}) => {
  const query = Object.keys(params)
    .map(key => `${key}=${encodeURIComponent(params[key])}`)
    .join('&')
  const fullUrl = query ? `${url}?${query}` : url
  
  uni.navigateTo({
    url: fullUrl
  })
}

/**
 * 跳转页面（关闭当前页面）
 * @param {String} url 页面路径
 * @param {Object} params 参数对象
 */
export const redirectTo = (url, params = {}) => {
  const query = Object.keys(params)
    .map(key => `${key}=${encodeURIComponent(params[key])}`)
    .join('&')
  const fullUrl = query ? `${url}?${query}` : url
  
  uni.redirectTo({
    url: fullUrl
  })
}

/**
 * 重新加载页面
 * @param {String} url 页面路径
 * @param {Object} params 参数对象
 */
export const reLaunch = (url, params = {}) => {
  const query = Object.keys(params)
    .map(key => `${key}=${encodeURIComponent(params[key])}`)
    .join('&')
  const fullUrl = query ? `${url}?${query}` : url
  
  uni.reLaunch({
    url: fullUrl
  })
}

