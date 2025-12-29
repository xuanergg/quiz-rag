/**
 * 验证函数
 */

/**
 * 验证手机号
 * @param {String} phone 手机号
 */
export const validatePhone = (phone) => {
  if (!phone) return false
  const reg = /^1[3-9]\d{9}$/
  return reg.test(phone)
}

/**
 * 验证验证码（6位数字）
 * @param {String} code 验证码
 */
export const validateCode = (code) => {
  if (!code) return false
  const reg = /^\d{6}$/
  return reg.test(code)
}

/**
 * 验证邮箱
 * @param {String} email 邮箱
 */
export const validateEmail = (email) => {
  if (!email) return false
  const reg = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/
  return reg.test(email)
}

/**
 * 验证密码（6-20位，包含字母和数字）
 * @param {String} password 密码
 */
export const validatePassword = (password) => {
  if (!password) return false
  const reg = /^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d@$!%*#?&]{6,20}$/
  return reg.test(password)
}

/**
 * 验证是否为空
 * @param {Any} value 值
 */
export const validateRequired = (value) => {
  if (value === null || value === undefined) return false
  if (typeof value === 'string' && value.trim() === '') return false
  if (Array.isArray(value) && value.length === 0) return false
  return true
}

/**
 * 验证数字范围
 * @param {Number} num 数字
 * @param {Number} min 最小值
 * @param {Number} max 最大值
 */
export const validateRange = (num, min, max) => {
  if (typeof num !== 'number' || isNaN(num)) return false
  return num >= min && num <= max
}

/**
 * 验证字符串长度
 * @param {String} str 字符串
 * @param {Number} min 最小长度
 * @param {Number} max 最大长度
 */
export const validateLength = (str, min, max) => {
  if (typeof str !== 'string') return false
  const len = str.length
  return len >= min && len <= max
}

