<template>
  <view class="wrong-analysis-page">
    <NavBar title="错题分析" :show-back="true"></NavBar>
    
    <view class="stats-section">
      <view class="stat-card">
        <text class="stat-value">{{ stats.totalWrong || 0 }}</text>
        <text class="stat-label">错题总数</text>
      </view>
      <view class="stat-card">
        <text class="stat-value">{{ stats.wrongRate || 0 }}%</text>
        <text class="stat-label">错误率</text>
      </view>
    </view>

    <scroll-view scroll-y class="wrong-list">
      <view
        v-for="(item, index) in wrongList"
        :key="index"
        class="wrong-item"
      >
        <view class="wrong-header">
          <text class="question-number">{{ index + 1 }}.</text>
          <view class="wrong-tags">
            <text class="tag">{{ item.subject }}</text>
            <text class="tag">{{ item.knowledge }}</text>
          </view>
        </view>
        <view class="wrong-content">
          <rich-text :nodes="item.content"></rich-text>
        </view>
        <view class="wrong-stats">
          <text>错误人数：{{ item.wrongCount }}</text>
          <text>错误率：{{ item.wrongRate }}%</text>
        </view>
      </view>
    </scroll-view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import NavBar from '@/components/NavBar/NavBar.vue'

const classId = ref('')
const stats = ref({})
const wrongList = ref([])

onLoad((options) => {
  if (options.classId) {
    classId.value = options.classId
    loadAnalysis()
  }
})

const loadAnalysis = async () => {
  // TODO: 加载错题分析数据
  stats.value = {
    totalWrong: 25,
    wrongRate: 15
  }
  wrongList.value = []
}
</script>

<style lang="scss" scoped>
.wrong-analysis-page {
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

.wrong-list {
  height: calc(100vh - 300rpx);
  padding: 32rpx;
}

.wrong-item {
  background-color: #fff;
  border-radius: 24rpx;
  padding: 32rpx;
  margin-bottom: 24rpx;
}

.wrong-header {
  display: flex;
  align-items: center;
  gap: 16rpx;
  margin-bottom: 16rpx;

  .question-number {
    font-size: 32rpx;
    font-weight: bold;
    color: #1a1a1a;
  }

  .wrong-tags {
    display: flex;
    gap: 8rpx;
  }

  .tag {
    padding: 8rpx 16rpx;
    background-color: #f3f4f6;
    border-radius: 16rpx;
    font-size: 24rpx;
    color: #666;
  }
}

.wrong-content {
  margin-bottom: 16rpx;
  font-size: 28rpx;
  color: #1a1a1a;
  line-height: 1.6;
}

.wrong-stats {
  display: flex;
  gap: 32rpx;
  font-size: 24rpx;
  color: #999;
}
</style>

