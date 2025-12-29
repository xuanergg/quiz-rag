/**
 * 管理端状态管理
 */
import { defineStore } from 'pinia'
import {
  getTeacherList,
  getStudentList,
  getAnswerOverview,
  getReviewOverview,
  getTeachingList
} from '@/api/admin'

export const useAdminStore = defineStore('admin', {
  state: () => ({
    // 首页数据（仪表盘）
    homeData: null,
    // 教师列表
    teacherList: [],
    teacherListParams: {},
    // 学生列表
    studentList: [],
    studentListParams: {},
    // 答题总览
    answerOverview: null,
    answerOverviewParams: {},
    // 阅卷总览
    reviewOverview: null,
    reviewOverviewParams: {},
    // 任教信息列表
    teachingList: [],
    teachingListParams: {}
  }),

  getters: {
    // 教师总数
    teacherTotal: (state) => state.teacherList.length,
    // 学生总数
    studentTotal: (state) => state.studentList.length,
    // 统计数据
    stats: (state) => state.homeData?.stats || {}
  },

  actions: {
    /**
     * 获取首页数据
     */
    async fetchHomeData() {
      try {
        const data = await getHomeData()
        this.homeData = data
        return data
      } catch (error) {
        throw error
      }
    },

    /**
     * 获取教师列表
     */
    async fetchTeacherList(params = {}) {
      try {
        const res = await getTeacherList(params)
        this.teacherList = res.list || res
        this.teacherListParams = params
        return res
      } catch (error) {
        throw error
      }
    },

    /**
     * 获取学生列表
     */
    async fetchStudentList(params = {}) {
      try {
        const res = await getStudentList(params)
        this.studentList = res.list || res
        this.studentListParams = params
        return res
      } catch (error) {
        throw error
      }
    },

    /**
     * 获取答题总览
     */
    async fetchAnswerOverview(params = {}) {
      try {
        const overview = await getAnswerOverview(params)
        this.answerOverview = overview
        this.answerOverviewParams = params
        return overview
      } catch (error) {
        throw error
      }
    },

    /**
     * 获取阅卷总览
     */
    async fetchReviewOverview(params = {}) {
      try {
        const overview = await getReviewOverview(params)
        this.reviewOverview = overview
        this.reviewOverviewParams = params
        return overview
      } catch (error) {
        throw error
      }
    },

    /**
     * 获取任教信息列表
     */
    async fetchTeachingList(params = {}) {
      try {
        const res = await getTeachingList(params)
        this.teachingList = res.list || res
        this.teachingListParams = params
        return res
      } catch (error) {
        throw error
      }
    }
  }
})

