/**
 * 教师端状态管理
 */
import { defineStore } from 'pinia'
import {
  getQuestionList,
  getPaperList,
  getExamList,
  getStudentList,
  getClassList,
  getAnswerStatus,
  getReviewList
} from '@/api/teacher'

export const useTeacherStore = defineStore('teacher', {
  state: () => ({
    // 试题列表
    questionList: [],
    questionListParams: {},
    // 当前试题
    currentQuestion: null,
    // 试卷列表
    paperList: [],
    paperListParams: {},
    // 当前试卷
    currentPaper: null,
    // 考试列表
    examList: [],
    examListParams: {},
    // 学生列表
    studentList: [],
    studentListParams: {},
    // 班级列表
    classList: [],
    classListParams: {},
    // 当前班级
    currentClass: null,
    // 答题情况
    answerStatus: null,
    // 待批改列表
    reviewList: [],
    reviewListParams: {}
  }),

  getters: {
    // 试题总数
    questionTotal: (state) => state.questionList.length,
    // 试卷总数
    paperTotal: (state) => state.paperList.length,
    // 考试总数
    examTotal: (state) => state.examList.length,
    // 学生总数
    studentTotal: (state) => state.studentList.length
  },

  actions: {
    /**
     * 获取试题列表
     */
    async fetchQuestionList(params = {}) {
      try {
        const res = await getQuestionList(params)
        this.questionList = res.list || res
        this.questionListParams = params
        return res
      } catch (error) {
        throw error
      }
    },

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
     * 获取考试列表
     */
    async fetchExamList(params = {}) {
      try {
        const res = await getExamList(params)
        this.examList = res.list || res
        this.examListParams = params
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
     * 获取班级列表
     */
    async fetchClassList(params = {}) {
      try {
        const res = await getClassList(params)
        this.classList = res.list || res
        this.classListParams = params
        return res
      } catch (error) {
        throw error
      }
    },

    /**
     * 获取答题情况
     */
    async fetchAnswerStatus(examId) {
      try {
        const status = await getAnswerStatus(examId)
        this.answerStatus = status
        return status
      } catch (error) {
        throw error
      }
    },

    /**
     * 获取待批改列表
     */
    async fetchReviewList(params = {}) {
      try {
        const res = await getReviewList(params)
        this.reviewList = res.list || res
        this.reviewListParams = params
        return res
      } catch (error) {
        throw error
      }
    },

    /**
     * 设置当前试题
     */
    setCurrentQuestion(question) {
      this.currentQuestion = question
    },

    /**
     * 设置当前试卷
     */
    setCurrentPaper(paper) {
      this.currentPaper = paper
    },

    /**
     * 设置当前班级
     */
    setCurrentClass(classItem) {
      this.currentClass = classItem
    }
  }
})

