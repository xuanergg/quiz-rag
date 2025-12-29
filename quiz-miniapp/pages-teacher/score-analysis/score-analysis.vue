<template>
  <view class="score-analysis-page">
    <NavBar title="成绩分析" :show-back="true"></NavBar>
    
    <view class="stats-section">
      <view class="stat-card">
        <text class="stat-value">{{ stats.averageScore || 0 }}</text>
        <text class="stat-label">平均分</text>
      </view>
      <view class="stat-card">
        <text class="stat-value">{{ stats.highestScore || 0 }}</text>
        <text class="stat-label">最高分</text>
      </view>
      <view class="stat-card">
        <text class="stat-value">{{ stats.passRate || 0 }}%</text>
        <text class="stat-label">及格率</text>
      </view>
    </view>

    <scroll-view scroll-y class="rank-list">
      <view
        v-for="(item, index) in rankList"
        :key="index"
        class="rank-item"
      >
        <text class="rank-number">{{ index + 1 }}</text>
        <image class="avatar" :src="item.avatar || '/static/images/default-avatar.png'" mode="aspectFill"></image>
        <view class="student-info">
          <text class="student-name">{{ item.name }}</text>
          <text class="student-id">{{ item.studentId }}</text>
        </view>
        <text class="score">{{ item.score }}分</text>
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
const rankList = ref([])

onLoad((options) => {
  if (options.classId) {
    classId.value = options.classId
    loadAnalysis()
  }
})

const loadAnalysis = async () => {
  // TODO: 加载成绩分析数据
  stats.value = {
    averageScore: 78,
    highestScore: 95,
    passRate: 85
  }
  rankList.value = []
}
</script>

<style lang="scss" scoped>
.score-analysis-page {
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

.rank-list {
  height: calc(100vh - 300rpx);
  padding: 32rpx;
}

.rank-item {
  display: flex;
  align-items: center;
  background-color: #fff;
  border-radius: 24rpx;
  padding: 32rpx;
  margin-bottom: 24rpx;
  gap: 24rpx;
}

.rank-number {
  width: 48rpx;
  text-align: center;
  font-size: 32rpx;
  font-weight: bold;
  color: #137fec;
}

.avatar {
  width: 96rpx;
  height: 96rpx;
  border-radius: 50%;
}

.student-info {
  flex: 1;

  .student-name {
    display: block;
    font-size: 32rpx;
    font-weight: 500;
    color: #1a1a1a;
    margin-bottom: 8rpx;
  }

  .student-id {
    display: block;
    font-size: 24rpx;
    color: #999;
  }
}

.score {
  font-size: 32rpx;
  font-weight: bold;
  color: #137fec;
}
</style>

