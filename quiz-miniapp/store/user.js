/**
 * 用户状态管理
 */
import { defineStore } from 'pinia'
import { loginByPhone, loginByWechat, logout as apiLogout, getUserInfo } from '@/api/auth'
import { setStorage, getStorage, removeStorage } from '@/utils/storage'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: getStorage('token') || '',
    userInfo: getStorage('userInfo') || null,
    role: getStorage('role') || '', // student, teacher, admin
    isLoggedIn: !!getStorage('token')
  }),

  getters: {
    // 是否为学生
    isStudent: (state) => state.role === 'student',
    // 是否为教师
    isTeacher: (state) => state.role === 'teacher',
    // 是否为管理员
    isAdmin: (state) => state.role === 'admin',
    // 用户ID
    userId: (state) => state.userInfo?.id || '',
    // 用户名
    userName: (state) => state.userInfo?.name || state.userInfo?.phone || ''
  },

  actions: {
    /**
     * 手机号登录
     */
    async loginByPhone(phone, code, role) {
      try {
        const res = await loginByPhone(phone, code, role)
        this.setToken(res.token)
        this.setUserInfo(res.userInfo)
        this.setRole(role)
        return res
      } catch (error) {
        throw error
      }
    },

    /**
     * 微信登录
     */
    async loginByWechat(code, role) {
      try {
        const res = await loginByWechat(code, role)
        this.setToken(res.token)
        this.setUserInfo(res.userInfo)
        this.setRole(role)
        return res
      } catch (error) {
        throw error
      }
    },

    /**
     * 退出登录
     */
    async logout() {
      try {
        await apiLogout()
      } catch (error) {
        console.error('退出登录失败:', error)
      } finally {
        this.clearAuth()
      }
    },

    /**
     * 获取用户信息
     */
    async fetchUserInfo() {
      try {
        const userInfo = await getUserInfo()
        this.setUserInfo(userInfo)
        return userInfo
      } catch (error) {
        throw error
      }
    },

    /**
     * 设置 token
     */
    setToken(token) {
      this.token = token
      this.isLoggedIn = !!token
      if (token) {
        setStorage('token', token)
      } else {
        removeStorage('token')
      }
    },

    /**
     * 设置用户信息
     */
    setUserInfo(userInfo) {
      this.userInfo = userInfo
      if (userInfo) {
        setStorage('userInfo', userInfo)
      } else {
        removeStorage('userInfo')
      }
    },

    /**
     * 设置角色
     */
    setRole(role) {
      this.role = role
      if (role) {
        setStorage('role', role)
      } else {
        removeStorage('role')
      }
    },

    /**
     * 清除认证信息
     */
    clearAuth() {
      this.token = ''
      this.userInfo = null
      this.role = ''
      this.isLoggedIn = false
      removeStorage('token')
      removeStorage('userInfo')
      removeStorage('role')
    }
  }
})

