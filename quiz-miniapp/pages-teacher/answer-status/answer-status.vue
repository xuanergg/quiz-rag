<template>
  <view class="answer-status-page">
    <NavBar title="答题情况" :show-back="true"></NavBar>
    
    <view class="stats-section">
      <view class="stat-card">
        <text class="stat-value">{{ stats.totalStudents || 0 }}</text>
        <text class="stat-label">参与人数</text>
      </view>
      <view class="stat-card">
        <text class="stat-value">{{ stats.completed || 0 }}</text>
        <text class="stat-label">已完成</text>
      </view>
      <view class="stat-card">
        <text class="stat-value">{{ stats.averageScore || 0 }}</text>
        <text class="stat-label">平均分</text>
      </view>
    </view>

    <scroll-view scroll-y class="answer-list">
      <view
        v-for="(item, index) in answerList"
        :key="index"
        class="answer-item"
        @click="goToDetail(item)"
      >
        <view class="answer-info">
          <text class="student-name">{{ item.studentName }}</text>
          <text class="answer-time">{{ formatDate(item.submitTime, 'YYYY-MM-DD HH:mm') }}</text>
        </view>
        <view class="answer-score" :class="item.score >= 60 ? 'pass' : 'fail'">
          <text>{{ item.score }}分</text>
        </view>
      </view>
      <u-empty v-if="answerList.length === 0" text="暂无答题记录"></u-empty>
    </scroll-view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import NavBar from '@/components/NavBar/NavBar.vue'
import { formatDate } from '@/utils/format'

const stats = ref({})
const answerList = ref([])

onMounted(() => {
  loadData()
})

const loadData = async () => {
  // TODO: 加载答题情况数据
  stats.value = {
    totalStudents: 50,
    completed: 45,
    averageScore: 78
  }
  answerList.value = []
}

const goToDetail = (item) => {
  // 跳转到答题详情
  console.log('查看答题详情:', item)
}
</script>

<style lang="scss" scoped>
.answer-status-page {
  min-height: 100vh;
  background-color: #f6f7f8;
}

.stats-section {
  display: flex;
  padding: 32rpx;
  gap: 24rpx;
}

.stat-card {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
  background-color: #fff;
  border-radius: 24rpx;
  padding: 32rpx;

  .stat-value {
    font-size: 48rpx;
    font-weight: bold;
    color: #137fec;
  }

  .stat-label {
    font-size: 24rpx;
    color: #999;
  }
}

.answer-list {
  height: calc(100vh - 300rpx);
  padding: 32rpx;
}

.answer-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background-color: #fff;
  border-radius: 24rpx;
  padding: 32rpx;
  margin-bottom: 24rpx;
}

.answer-info {
  flex: 1;

  .student-name {
    display: block;
    font-size: 32rpx;
    font-weight: 500;
    color: #1a1a1a;
    margin-bottom: 8rpx;
  }

  .answer-time {
    display: block;
    font-size: 24rpx;
    color: #999;
  }
}

.answer-score {
  padding: 16rpx 32rpx;
  border-radius: 48rpx;
  font-size: 32rpx;
  font-weight: bold;

  &.pass {
    background-color: rgba(34, 197, 94, 0.1);
    color: #22c55e;
  }

  &.fail {
    background-color: rgba(239, 68, 68, 0.1);
    color: #ef4444;
  }
}
</style>

