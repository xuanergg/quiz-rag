/**
 * 本地存储封装
 */
const STORAGE_PREFIX = 'quiz_'

/**
 * 设置存储
 * @param {String} key 键名
 * @param {Any} value 值
 */
export const setStorage = (key, value) => {
  try {
    const data = JSON.stringify(value)
    uni.setStorageSync(`${STORAGE_PREFIX}${key}`, data)
    return true
  } catch (error) {
    console.error('设置存储失败:', error)
    return false
  }
}

/**
 * 获取存储
 * @param {String} key 键名
 * @param {Any} defaultValue 默认值
 */
export const getStorage = (key, defaultValue = null) => {
  try {
    const data = uni.getStorageSync(`${STORAGE_PREFIX}${key}`)
    if (data) {
      return JSON.parse(data)
    }
    return defaultValue
  } catch (error) {
    console.error('获取存储失败:', error)
    return defaultValue
  }
}

/**
 * 删除存储
 * @param {String} key 键名
 */
export const removeStorage = (key) => {
  try {
    uni.removeStorageSync(`${STORAGE_PREFIX}${key}`)
    return true
  } catch (error) {
    console.error('删除存储失败:', error)
    return false
  }
}

/**
 * 清空所有存储
 */
export const clearStorage = () => {
  try {
    uni.clearStorageSync()
    return true
  } catch (error) {
    console.error('清空存储失败:', error)
    return false
  }
}

