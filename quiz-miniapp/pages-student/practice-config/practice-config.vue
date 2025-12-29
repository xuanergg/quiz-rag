<template>
  <view class="practice-config-page">
    <NavBar title="定制练习" :show-back="true"></NavBar>
    
    <scroll-view scroll-y class="config-content">
      <view class="config-section">
        <text class="section-title">选择学科</text>
        <view class="subject-list">
          <view
            v-for="(subject, index) in subjects"
            :key="index"
            class="subject-item"
            :class="{ active: selectedSubject === subject.value }"
            @click="selectedSubject = subject.value"
          >
            <text>{{ subject.label }}</text>
          </view>
        </view>
      </view>

      <view class="config-section">
        <text class="section-title">选择知识点</text>
        <view class="knowledge-points" @click="showKnowledgeFilter = true">
          <text v-if="selectedKnowledgePoints.length === 0">请选择知识点</text>
          <text v-else>已选择 {{ selectedKnowledgePoints.length }} 个知识点</text>
          <u-icon name="arrow-right" size="16"></u-icon>
        </view>
      </view>

      <view class="config-section">
        <text class="section-title">题目数量</text>
        <u-number-box v-model="questionCount" :min="10" :max="100" :step="5"></u-number-box>
      </view>

      <view class="config-section">
        <text class="section-title">难度设置</text>
        <view class="difficulty-list">
          <view
            v-for="(difficulty, index) in difficulties"
            :key="index"
            class="difficulty-item"
            :class="{ active: selectedDifficulty === difficulty.value }"
            @click="selectedDifficulty = difficulty.value"
          >
            <text>{{ difficulty.label }}</text>
          </view>
        </view>
      </view>
    </scroll-view>

    <view class="config-footer">
      <u-button type="primary" text="开始练习" @click="startPractice"></u-button>
    </view>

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
import { ref } from 'vue'
import NavBar from '@/components/NavBar/NavBar.vue'
import FilterModal from '@/components/FilterModal/FilterModal.vue'
import { createPractice } from '@/api/student'

const selectedSubject = ref('')
const selectedKnowledgePoints = ref([])
const questionCount = ref(20)
const selectedDifficulty = ref('')
const showKnowledgeFilter = ref(false)

const subjects = [
  { label: '数学', value: 'math' },
  { label: '英语', value: 'english' },
  { label: '物理', value: 'physics' }
]

const difficulties = [
  { label: '简单', value: 'easy' },
  { label: '中等', value: 'medium' },
  { label: '困难', value: 'hard' }
]

const knowledgePoints = ref([
  {
    label: '函数',
    value: 'function',
    children: [
      { label: '函数性质', value: 'function-property', checked: false },
      { label: '函数图像', value: 'function-image', checked: false }
    ]
  }
])

const handleKnowledgeConfirm = (selected) => {
  selectedKnowledgePoints.value = selected
  showKnowledgeFilter.value = false
}

const startPractice = async () => {
  if (!selectedSubject.value) {
    uni.showToast({ title: '请选择学科', icon: 'none' })
    return
  }
  
  try {
    const res = await createPractice({
      subject: selectedSubject.value,
      knowledgePoints: selectedKnowledgePoints.value.map(item => item.value),
      questionCount: questionCount.value,
      difficulty: selectedDifficulty.value
    })
    
    uni.navigateTo({
      url: `/pages-student/exam/exam?examId=${res.examId}`
    })
  } catch (error) {
    uni.showToast({ title: error.message || '创建失败', icon: 'none' })
  }
}
</script>

<style lang="scss" scoped>
.practice-config-page {
  min-height: 100vh;
  background-color: #f6f7f8;
  padding-bottom: 120rpx;
}

.config-content {
  height: calc(100vh - 88rpx - 120rpx);
  padding: 32rpx;
}

.config-section {
  background-color: #fff;
  border-radius: 24rpx;
  padding: 32rpx;
  margin-bottom: 24rpx;
}

.section-title {
  display: block;
  font-size: 32rpx;
  font-weight: bold;
  color: #1a1a1a;
  margin-bottom: 24rpx;
}

.subject-list, .difficulty-list {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
}

.subject-item, .difficulty-item {
  padding: 16rpx 32rpx;
  background-color: #f3f4f6;
  border-radius: 48rpx;
  font-size: 28rpx;
  color: #666;

  &.active {
    background-color: #137fec;
    color: #fff;
  }
}

.knowledge-points {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 24rpx;
  background-color: #f3f4f6;
  border-radius: 16rpx;
  font-size: 28rpx;
  color: #666;
}

.config-footer {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 32rpx;
  background-color: #fff;
  border-top: 1rpx solid #f0f0f0;
}
</style>

