<template>
  <view class="wrong-questions-page">
    <NavBar title="错题集" :show-back="true"></NavBar>
    
    <view class="filter-bar">
      <view class="filter-item" @click="showSubjectFilter = true">
        <text>{{ selectedSubject || '全部学科' }}</text>
        <u-icon name="arrow-down" size="14"></u-icon>
      </view>
      <view class="filter-item" @click="showKnowledgeFilter = true">
        <text>{{ selectedKnowledge || '知识点' }}</text>
        <u-icon name="arrow-down" size="14"></u-icon>
      </view>
      <view class="filter-item" @click="showTimeFilter = true">
        <text>{{ selectedTime || '时间' }}</text>
        <u-icon name="arrow-down" size="14"></u-icon>
      </view>
    </view>

    <scroll-view scroll-y class="question-list">
      <view
        v-for="(item, index) in wrongQuestions"
        :key="index"
        class="question-item"
      >
        <view class="question-header">
          <text class="question-number">{{ index + 1 }}.</text>
          <view class="question-tags">
            <text class="tag subject">{{ item.subject }}</text>
            <text class="tag knowledge">{{ item.knowledge }}</text>
          </view>
        </view>
        <view class="question-content">
          <rich-text :nodes="item.content"></rich-text>
        </view>
        <view class="question-answer">
          <view class="answer-item correct">
            <u-icon name="checkmark-circle" size="16" color="#22c55e"></u-icon>
            <text>正确答案：{{ item.correctAnswer }}</text>
          </view>
          <view class="answer-item wrong">
            <u-icon name="close-circle" size="16" color="#ef4444"></u-icon>
            <text>你的答案：{{ item.userAnswer }}</text>
          </view>
        </view>
        <view class="question-analysis">
          <text class="analysis-title">解析：</text>
          <text class="analysis-content">{{ item.analysis }}</text>
        </view>
        <u-button type="primary" size="mini" text="重新练习" @click="redoQuestion(item)"></u-button>
      </view>
      <u-empty v-if="wrongQuestions.length === 0" text="暂无错题"></u-empty>
    </scroll-view>

    <FilterModal
      v-model="showKnowledgeFilter"
      title="选择知识点"
      :options="knowledgePoints"
      :show-sidebar="true"
      @confirm="handleKnowledgeConfirm"
    />
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import NavBar from '@/components/NavBar/NavBar.vue'
import FilterModal from '@/components/FilterModal/FilterModal.vue'
import { getWrongQuestions, redoWrongQuestions } from '@/api/student'

const wrongQuestions = ref([])
const selectedSubject = ref('')
const selectedKnowledge = ref('')
const selectedTime = ref('')
const showSubjectFilter = ref(false)
const showKnowledgeFilter = ref(false)
const showTimeFilter = ref(false)

const knowledgePoints = ref([
  {
    label: '函数',
    value: 'function',
    children: [
      { label: '函数性质', value: 'function-property', checked: false }
    ]
  }
])

onMounted(() => {
  loadWrongQuestions()
})

const loadWrongQuestions = async () => {
  try {
    const res = await getWrongQuestions({
      subject: selectedSubject.value,
      knowledge: selectedKnowledge.value,
      time: selectedTime.value
    })
    wrongQuestions.value = res.list || []
  } catch (error) {
    uni.showToast({ title: error.message || '加载失败', icon: 'none' })
  }
}

const handleKnowledgeConfirm = (selected) => {
  if (selected.length > 0) {
    selectedKnowledge.value = selected.map(item => item.label).join('、')
  } else {
    selectedKnowledge.value = ''
  }
  showKnowledgeFilter.value = false
  loadWrongQuestions()
}

const redoQuestion = async (item) => {
  try {
    const res = await redoWrongQuestions([item.id])
    uni.navigateTo({
      url: `/pages-student/exam/exam?examId=${res.examId}`
    })
  } catch (error) {
    uni.showToast({ title: error.message || '操作失败', icon: 'none' })
  }
}
</script>

<style lang="scss" scoped>
.wrong-questions-page {
  min-height: 100vh;
  background-color: #f6f7f8;
}

.filter-bar {
  display: flex;
  padding: 24rpx 32rpx;
  background-color: #fff;
  gap: 24rpx;
}

.filter-item {
  display: flex;
  align-items: center;
  gap: 8rpx;
  padding: 12rpx 24rpx;
  background-color: #f3f4f6;
  border-radius: 48rpx;
  font-size: 24rpx;
  color: #666;
}

.question-list {
  height: calc(100vh - 200rpx);
  padding: 32rpx;
}

.question-item {
  background-color: #fff;
  border-radius: 24rpx;
  padding: 32rpx;
  margin-bottom: 24rpx;
}

.question-header {
  display: flex;
  align-items: center;
  gap: 16rpx;
  margin-bottom: 16rpx;

  .question-number {
    font-size: 32rpx;
    font-weight: bold;
    color: #1a1a1a;
  }

  .question-tags {
    display: flex;
    gap: 8rpx;
  }

  .tag {
    padding: 8rpx 16rpx;
    border-radius: 16rpx;
    font-size: 24rpx;

    &.subject {
      background-color: rgba(19, 127, 236, 0.1);
      color: #137fec;
    }

    &.knowledge {
      background-color: #f3f4f6;
      color: #666;
    }
  }
}

.question-content {
  margin-bottom: 24rpx;
  font-size: 28rpx;
  color: #1a1a1a;
  line-height: 1.6;
}

.question-answer {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
  margin-bottom: 24rpx;
  padding: 24rpx;
  background-color: #f9fafb;
  border-radius: 16rpx;
}

.answer-item {
  display: flex;
  align-items: center;
  gap: 8rpx;
  font-size: 28rpx;

  &.correct {
    color: #22c55e;
  }

  &.wrong {
    color: #ef4444;
  }
}

.question-analysis {
  margin-bottom: 24rpx;
  padding: 24rpx;
  background-color: #f9fafb;
  border-radius: 16rpx;

  .analysis-title {
    display: block;
    font-size: 28rpx;
    font-weight: 500;
    color: #1a1a1a;
    margin-bottom: 8rpx;
  }

  .analysis-content {
    display: block;
    font-size: 28rpx;
    color: #666;
    line-height: 1.6;
  }
}
</style>

