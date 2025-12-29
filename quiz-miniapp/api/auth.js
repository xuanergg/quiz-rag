/**
 * 认证相关 API
 */
import { get, post } from './request'

/**
 * 手机号登录/注册
 * @param {String} phone 手机号
 * @param {String} code 验证码
 * @param {String} role 角色：student/teacher/admin
 */
export const loginByPhone = (phone, code, role) => {
  return post('/auth/login', {
    phone,
    code,
    role
  })
}

/**
 * 微信一键登录
 * @param {String} code 微信授权码
 * @param {String} role 角色：student/teacher/admin
 */
export const loginByWechat = (code, role) => {
  return post('/auth/wechat-login', {
    code,
    role
  })
}

/**
 * 发送验证码
 * @param {String} phone 手机号
 */
export const sendCode = (phone) => {
  return post('/auth/send-code', {
    phone
  })
}

/**
 * 退出登录
 */
export const logout = () => {
  return post('/auth/logout')
}

/**
 * 获取用户信息
 */
export const getUserInfo = () => {
  return get('/auth/user-info')
}

/**
 * 刷新 token
 */
export const refreshToken = () => {
  return post('/auth/refresh-token')
}

