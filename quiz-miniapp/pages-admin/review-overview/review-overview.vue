<template>
  <view class="review-overview-page">
    <NavBar title="阅卷总览" :show-back="true"></NavBar>
    
    <view class="stats-section">
      <view class="stat-card">
        <text class="stat-value">{{ stats.totalPapers || 0 }}</text>
        <text class="stat-label">总试卷数</text>
      </view>
      <view class="stat-card">
        <text class="stat-value">{{ stats.reviewed || 0 }}</text>
        <text class="stat-label">已批改</text>
      </view>
      <view class="stat-card">
        <text class="stat-value">{{ stats.pending || 0 }}</text>
        <text class="stat-label">待批改</text>
      </view>
    </view>

    <scroll-view scroll-y class="review-list">
      <view
        v-for="(item, index) in reviewList"
        :key="index"
        class="review-item"
      >
        <view class="review-info">
          <text class="paper-name">{{ item.paperName }}</text>
          <text class="review-progress">进度：{{ item.progress }}%</text>
        </view>
        <view class="review-status" :class="item.status">
          <text>{{ item.statusText }}</text>
        </view>
      </view>
    </scroll-view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import NavBar from '@/components/NavBar/NavBar.vue'

const stats = ref({})
const reviewList = ref([])

onMounted(() => {
  loadOverview()
})

const loadOverview = async () => {
  // TODO: 加载阅卷总览数据
  stats.value = {
    totalPapers: 200,
    reviewed: 150,
    pending: 50
  }
  reviewList.value = []
}
</script>

<style lang="scss" scoped>
.review-overview-page {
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

.review-list {
  height: calc(100vh - 300rpx);
  padding: 32rpx;
}

.review-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background-color: #fff;
  border-radius: 24rpx;
  padding: 32rpx;
  margin-bottom: 24rpx;
}

.review-info {
  flex: 1;

  .paper-name {
    display: block;
    font-size: 32rpx;
    font-weight: 500;
    color: #1a1a1a;
    margin-bottom: 8rpx;
  }

  .review-progress {
    display: block;
    font-size: 24rpx;
    color: #999;
  }
}

.review-status {
  padding: 16rpx 32rpx;
  border-radius: 48rpx;
  font-size: 24rpx;

  &.completed {
    background-color: rgba(34, 197, 94, 0.1);
    color: #22c55e;
  }

  &.pending {
    background-color: rgba(245, 158, 11, 0.1);
    color: #f59e0b;
  }
}
</style>

