<template>
  <view class="exam-page">
    <NavBar :title="`${currentIndex + 1}/${totalQuestions}`" :show-back="true" @back="handleBack">
      <template #right>
        <view class="header-right">
          <text class="timer-text" :class="{ warning: remainingTime <= 300 }">{{ formatDuration(remainingTime) }}</text>
          <u-icon name="edit-pen" size="20" @click="showAnswerSheet = true"></u-icon>
          <u-icon name="star" size="20" :color="isCollected ? '#fbbf24' : '#999'" @click="toggleCollect"></u-icon>
        </view>
      </template>
    </NavBar>

    <scroll-view scroll-y class="exam-content">
      <view class="question-section">
        <view class="question-type-tag">
          <text>{{ questionTypeText }}</text>
        </view>
        <view class="question-content">
          <rich-text :nodes="currentQuestion.content"></rich-text>
        </view>
      </view>

      <view class="answer-section">
        <QuestionCard
          :question="currentQuestion"
          :answer="answers[currentIndex]"
          @update:answer="handleAnswerChange"
        />
      </view>

      <view class="collect-section">
        <view class="collect-item">
          <u-icon name="star" size="20" :color="isCollected ? '#fbbf24' : '#999'"></u-icon>
          <text>收藏本题</text>
        </view>
        <u-switch v-model="isCollected" @change="toggleCollect" active-color="#137fec"></u-switch>
      </view>
    </scroll-view>

    <view class="exam-footer">
      <u-button type="default" text="上一题" :disabled="currentIndex === 0" @click="prevQuestion"></u-button>
      <view class="answer-sheet-btn" @click="showAnswerSheet = true">
        <u-icon name="grid" size="24"></u-icon>
        <text>答题卡</text>
      </view>
      <u-button
        type="primary"
        :text="currentIndex === totalQuestions - 1 ? '提交' : '下一题'"
        @click="nextQuestion"
      ></u-button>
    </view>

    <!-- 答题卡弹窗 -->
    <u-popup v-model="showAnswerSheet" mode="bottom" :border-radius="20">
      <view class="answer-sheet">
        <view class="answer-sheet-header">
          <text class="answer-sheet-title">答题卡</text>
          <u-icon name="close" size="20" @click="showAnswerSheet = false"></u-icon>
        </view>
        <view class="answer-sheet-content">
          <view class="answer-sheet-grid">
            <view
              v-for="(item, index) in totalQuestions"
              :key="index"
              class="answer-sheet-item"
              :class="{
                answered: answers[index],
                current: index === currentIndex
              }"
              @click="goToQuestion(index)"
            >
              <text>{{ index + 1 }}</text>
            </view>
          </view>
        </view>
        <view class="answer-sheet-footer">
          <view class="legend-item">
            <view class="legend-dot answered"></view>
            <text>已答</text>
          </view>
          <view class="legend-item">
            <view class="legend-dot current"></view>
            <text>当前</text>
          </view>
          <view class="legend-item">
            <view class="legend-dot"></view>
            <text>未答</text>
          </view>
        </view>
      </view>
    </u-popup>

    <!-- 倒计时组件 -->
    <CountDown
      v-if="examTime > 0"
      :seconds="examTime"
      :auto-start="true"
      :warning-threshold="300"
      @finish="handleTimeUp"
    />
  </view>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import NavBar from '@/components/NavBar/NavBar.vue'
import QuestionCard from '@/components/QuestionCard/QuestionCard.vue'
import CountDown from '@/components/CountDown/CountDown.vue'
import { startExam, submitAnswer, saveAnswer, collectQuestion, uncollectQuestion } from '@/api/student'
import { formatDuration } from '@/utils/format'

const examId = ref('')
const paperId = ref('')
const currentIndex = ref(0)
const totalQuestions = ref(0)
const questions = ref([])
const answers = ref([])
const examTime = ref(0)
const remainingTime = ref(0)
const isCollected = ref(false)
const showAnswerSheet = ref(false)
let timer = null

const currentQuestion = computed(() => {
  return questions.value[currentIndex.value] || {}
})

const questionTypeText = computed(() => {
  const typeMap = {
    single: '单选题',
    multiple: '多选题',
    fill: '填空题',
    short: '简答题',
    calculation: '计算题'
  }
  return typeMap[currentQuestion.value.type] || '题目'
})

onLoad(async (options) => {
  if (options.paperId) {
    paperId.value = options.paperId
    await loadExam()
  } else if (options.examId) {
    examId.value = options.examId
    await loadExamData()
  }
})

onMounted(() => {
  startTimer()
})

onUnmounted(() => {
  if (timer) {
    clearInterval(timer)
  }
})

const loadExam = async () => {
  try {
    const res = await startExam(paperId.value, 'exam')
    examId.value = res.examId
    questions.value = res.questions || []
    totalQuestions.value = questions.value.length
    answers.value = new Array(totalQuestions.value).fill(null)
    examTime.value = res.duration || 0
    remainingTime.value = examTime.value
    checkCollectStatus()
  } catch (error) {
    uni.showToast({ title: error.message || '加载失败', icon: 'none' })
  }
}

const loadExamData = async () => {
  // 加载已有考试数据
  try {
    // TODO: 实现加载已有考试数据
  } catch (error) {
    uni.showToast({ title: error.message || '加载失败', icon: 'none' })
  }
}

const startTimer = () => {
  if (examTime.value > 0) {
    timer = setInterval(() => {
      remainingTime.value--
      if (remainingTime.value <= 0) {
        clearInterval(timer)
        handleTimeUp()
      }
    }, 1000)
  }
}

const handleAnswerChange = (answer) => {
  answers.value[currentIndex.value] = answer
  // 自动保存答案
  saveAnswerToServer(answer)
}

const saveAnswerToServer = async (answer) => {
  try {
    await saveAnswer(examId.value, currentQuestion.value.id, answer)
  } catch (error) {
    console.error('保存答案失败:', error)
  }
}

const prevQuestion = () => {
  if (currentIndex.value > 0) {
    currentIndex.value--
    checkCollectStatus()
  }
}

const nextQuestion = () => {
  if (currentIndex.value < totalQuestions.value - 1) {
    currentIndex.value++
    checkCollectStatus()
  } else {
    handleSubmit()
  }
}

const goToQuestion = (index) => {
  currentIndex.value = index
  showAnswerSheet.value = false
  checkCollectStatus()
}

const checkCollectStatus = () => {
  if (currentQuestion.value.id) {
    // TODO: 检查收藏状态
    isCollected.value = false
  }
}

const toggleCollect = async () => {
  try {
    if (isCollected.value) {
      await collectQuestion(currentQuestion.value.id)
      uni.showToast({ title: '收藏成功', icon: 'success' })
    } else {
      await uncollectQuestion(currentQuestion.value.id)
      uni.showToast({ title: '取消收藏', icon: 'none' })
    }
  } catch (error) {
    uni.showToast({ title: error.message || '操作失败', icon: 'none' })
    isCollected.value = !isCollected.value
  }
}

const handleSubmit = async () => {
  uni.showModal({
    title: '确认提交',
    content: '确定要提交答案吗？提交后将无法修改。',
    success: async (res) => {
      if (res.confirm) {
        try {
          await submitAnswer(examId.value, answers.value)
          uni.showToast({ title: '提交成功', icon: 'success' })
          setTimeout(() => {
            uni.navigateBack()
          }, 1500)
        } catch (error) {
          uni.showToast({ title: error.message || '提交失败', icon: 'none' })
        }
      }
    }
  })
}

const handleTimeUp = () => {
  uni.showModal({
    title: '时间到',
    content: '考试时间已到，系统将自动提交答案。',
    showCancel: false,
    success: async () => {
      await handleSubmit()
    }
  })
}

const handleBack = () => {
  uni.showModal({
    title: '提示',
    content: '退出后将保存当前进度，确定要退出吗？',
    success: (res) => {
      if (res.confirm) {
        uni.navigateBack()
      }
    }
  })
}
</script>

<style lang="scss" scoped>
.exam-page {
  min-height: 100vh;
  background-color: #f6f7f8;
  display: flex;
  flex-direction: column;
}

.exam-content {
  flex: 1;
  padding: 32rpx;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 24rpx;

  .timer-text {
    font-size: 28rpx;
    font-weight: 500;
    color: #137fec;

    &.warning {
      color: #ef4444;
      animation: pulse 1s ease-in-out infinite;
    }
  }
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.7;
  }
}

.question-section {
  margin-bottom: 32rpx;

  .question-type-tag {
    display: inline-block;
    padding: 8rpx 24rpx;
    background-color: rgba(19, 127, 236, 0.2);
    border-radius: 16rpx;
    margin-bottom: 24rpx;

    text {
      font-size: 24rpx;
      color: #137fec;
      font-weight: 500;
    }
  }

  .question-content {
    font-size: 32rpx;
    font-weight: 500;
    color: #1a1a1a;
    line-height: 1.6;
  }
}

.answer-section {
  margin-bottom: 32rpx;
}

.collect-section {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background-color: #fff;
  border-radius: 24rpx;
  padding: 24rpx 32rpx;
  box-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.05);

  .collect-item {
    display: flex;
    align-items: center;
    gap: 16rpx;

    text {
      font-size: 28rpx;
      color: #1a1a1a;
    }
  }
}

.exam-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 32rpx;
  background-color: #fff;
  border-top: 1rpx solid #e5e7eb;

  .answer-sheet-btn {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8rpx;

    text {
      font-size: 20rpx;
      color: #666;
    }
  }
}

.answer-sheet {
  padding: 32rpx;
  max-height: 70vh;
}

.answer-sheet-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 32rpx;

  .answer-sheet-title {
    font-size: 36rpx;
    font-weight: bold;
    color: #1a1a1a;
  }
}

.answer-sheet-content {
  margin-bottom: 32rpx;
}

.answer-sheet-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 24rpx;
}

.answer-sheet-item {
  width: 80rpx;
  height: 80rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #f3f4f6;
  border-radius: 16rpx;
  font-size: 28rpx;
  color: #666;

  &.answered {
    background-color: #137fec;
    color: #fff;
  }

  &.current {
    border: 2rpx solid #137fec;
  }
}

.answer-sheet-footer {
  display: flex;
  justify-content: center;
  gap: 48rpx;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 8rpx;
  font-size: 24rpx;
  color: #666;
}

.legend-dot {
  width: 24rpx;
  height: 24rpx;
  border-radius: 50%;
  background-color: #f3f4f6;

  &.answered {
    background-color: #137fec;
  }

  &.current {
    border: 2rpx solid #137fec;
    background-color: transparent;
  }
}
</style>

