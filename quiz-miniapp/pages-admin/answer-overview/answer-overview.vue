<template>
  <view class="answer-overview-page">
    <NavBar title="学生答题总览" :show-back="true"></NavBar>
    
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

    <scroll-view scroll-y class="overview-list">
      <view
        v-for="(item, index) in overviewList"
        :key="index"
        class="overview-item"
      >
        <text class="item-title">{{ item.title }}</text>
        <text class="item-value">{{ item.value }}</text>
      </view>
    </scroll-view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import NavBar from '@/components/NavBar/NavBar.vue'

const stats = ref({})
const overviewList = ref([])

onMounted(() => {
  loadOverview()
})

const loadOverview = async () => {
  // TODO: 加载答题总览数据
  stats.value = {
    totalStudents: 500,
    completed: 450,
    averageScore: 78
  }
  overviewList.value = []
}
</script>

<style lang="scss" scoped>
.answer-overview-page {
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

.overview-list {
  height: calc(100vh - 300rpx);
  padding: 32rpx;
}

.overview-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background-color: #fff;
  border-radius: 24rpx;
  padding: 32rpx;
  margin-bottom: 24rpx;

  .item-title {
    font-size: 28rpx;
    color: #666;
  }

  .item-value {
    font-size: 32rpx;
    font-weight: bold;
    color: #1a1a1a;
  }
}
</style>

