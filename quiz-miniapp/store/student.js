/**
 * 学生端状态管理
 */
import { defineStore } from 'pinia'
import {
  getPaperList,
  getPaperDetail,
  startExam,
  submitAnswer,
  saveAnswer,
  getWrongQuestions,
  getStudyStats,
  getCollectList
} from '@/api/student'

export const useStudentStore = defineStore('student', {
  state: () => ({
    // 试卷列表
    paperList: [],
    paperListParams: {},
    // 当前试卷详情
    currentPaper: null,
    // 当前考试信息
    currentExam: null,
    // 答题记录
    answerRecord: {},
    // 错题集
    wrongQuestions: [],
    wrongQuestionsParams: {},
    // 学习统计
    studyStats: null,
    // 收藏列表
    collectList: [],
    collectListParams: {}
  }),

  getters: {
    // 当前题目索引
    currentQuestionIndex: (state) => {
      if (!state.currentPaper || !state.currentPaper.questions) return 0
      return state.currentPaper.questions.findIndex(
        (q) => q.id === state.currentExam?.currentQuestionId
      )
    },
    // 总题数
    totalQuestions: (state) => {
      return state.currentPaper?.questions?.length || 0
    },
    // 已答题数
    answeredCount: (state) => {
      return Object.keys(state.answerRecord).length
    },
    // 答题进度
    answerProgress: (state) => {
      const total = state.currentPaper?.questions?.length || 0
      if (total === 0) return 0
      return Math.round((Object.keys(state.answerRecord).length / total) * 100)
    }
  },

  actions: {
    /**
     * 获取试卷列表
     */
    async fetchPaperList(params = {}) {
      try {
        const res = await getPaperList(params)
        this.paperList = res.list || res
        this.paperListParams = params
        return res
      } catch (error) {
        throw error
      }
    },

    /**
     * 获取试卷详情
     */
    async fetchPaperDetail(paperId) {
      try {
        const paper = await getPaperDetail(paperId)
        this.currentPaper = paper
        return paper
      } catch (error) {
        throw error
      }
    },

    /**
     * 开始考试/练习
     */
    async startExam(paperId, type = 'practice') {
      try {
        const exam = await startExam(paperId, type)
        this.currentExam = exam
        this.answerRecord = {}
        return exam
      } catch (error) {
        throw error
      }
    },

    /**
     * 保存答案（暂存）
     */
    async saveAnswer(questionId, answer) {
      try {
        if (this.currentExam) {
          await saveAnswer(this.currentExam.id, questionId, answer)
          this.answerRecord[questionId] = answer
        }
      } catch (error) {
        throw error
      }
    },

    /**
     * 提交答案
     */
    async submitAnswer(answers) {
      try {
        if (this.currentExam) {
          const res = await submitAnswer(this.currentExam.id, answers)
          this.answerRecord = {}
          this.currentExam = null
          return res
        }
      } catch (error) {
        throw error
      }
    },

    /**
     * 获取错题集
     */
    async fetchWrongQuestions(params = {}) {
      try {
        const res = await getWrongQuestions(params)
        this.wrongQuestions = res.list || res
        this.wrongQuestionsParams = params
        return res
      } catch (error) {
        throw error
      }
    },

    /**
     * 获取学习统计
     */
    async fetchStudyStats() {
      try {
        const stats = await getStudyStats()
        this.studyStats = stats
        return stats
      } catch (error) {
        throw error
      }
    },

    /**
     * 获取收藏列表
     */
    async fetchCollectList(params = {}) {
      try {
        const res = await getCollectList(params)
        this.collectList = res.list || res
        this.collectListParams = params
        return res
      } catch (error) {
        throw error
      }
    },

    /**
     * 清除当前考试
     */
    clearCurrentExam() {
      this.currentExam = null
      this.currentPaper = null
      this.answerRecord = {}
    }
  }
})

