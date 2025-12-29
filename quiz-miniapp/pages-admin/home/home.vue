<template>
  <view class="admin-home">
    <NavBar title="管理端" :show-back="false"></NavBar>

    <scroll-view scroll-y class="home-content">
      <view class="stats-grid">
        <view class="stat-card">
          <text class="stat-value">{{ stats.totalStudents || 0 }}</text>
          <text class="stat-label">学生总数</text>
        </view>
        <view class="stat-card">
          <text class="stat-value">{{ stats.totalTeachers || 0 }}</text>
          <text class="stat-label">教师总数</text>
        </view>
        <view class="stat-card">
          <text class="stat-value">{{ stats.totalExams || 0 }}</text>
          <text class="stat-label">考试总数</text>
        </view>
        <view class="stat-card">
          <text class="stat-value">{{ stats.totalPapers || 0 }}</text>
          <text class="stat-label">试卷总数</text>
        </view>
      </view>

      <view class="function-section">
        <text class="section-title">功能管理</text>
        <view class="function-grid">
          <view class="function-item" @click="goToPage('/pages-admin/student-manage/student-manage')">
            <u-icon name="account" size="32" color="#137fec"></u-icon>
            <text>学生管理</text>
          </view>
          <view class="function-item" @click="goToPage('/pages-admin/teacher-manage/teacher-manage')">
            <u-icon name="account" size="32" color="#137fec"></u-icon>
            <text>教师管理</text>
          </view>
          <view class="function-item" @click="goToPage('/pages-admin/exam-launch/exam-launch')">
            <u-icon name="calendar" size="32" color="#137fec"></u-icon>
            <text>考试发起</text>
          </view>
          <view class="function-item" @click="goToPage('/pages-admin/answer-overview/answer-overview')">
            <u-icon name="bar-chart" size="32" color="#137fec"></u-icon>
            <text>答题总览</text>
          </view>
          <view class="function-item" @click="goToPage('/pages-admin/review-overview/review-overview')">
            <u-icon name="checkmark-circle" size="32" color="#137fec"></u-icon>
            <text>阅卷总览</text>
          </view>
          <view class="function-item" @click="goToPage('/pages-admin/teaching-config/teaching-config')">
            <u-icon name="setting" size="32" color="#137fec"></u-icon>
            <text>任教信息</text>
          </view>
        </view>
      </view>
    </scroll-view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import NavBar from '@/components/NavBar/NavBar.vue'

const stats = ref({})

onMounted(() => {
  loadStats()
})

const loadStats = async () => {
  // TODO: 加载统计数据
  stats.value = {
    totalStudents: 500,
    totalTeachers: 30,
    totalExams: 120,
    totalPapers: 200
  }
}

const goToPage = (url) => {
  uni.navigateTo({ url })
}
</script>

<style lang="scss" scoped>
.admin-home {
  min-height: 100vh;
  background-color: #f6f7f8;
}

.home-content {
  height: calc(100vh - 88rpx);
  padding: 32rpx;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 24rpx;
  margin-bottom: 32rpx;
}

.stat-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
  background-color: #fff;
  border-radius: 24rpx;
  padding: 32rpx;
  box-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.05);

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

.function-section {
  margin-bottom: 32rpx;
}

.section-title {
  display: block;
  font-size: 36rpx;
  font-weight: bold;
  color: #1a1a1a;
  margin-bottom: 24rpx;
}

.function-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24rpx;
}

.function-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16rpx;
  background-color: #fff;
  border-radius: 24rpx;
  padding: 32rpx;
  box-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.05);

  text {
    font-size: 24rpx;
    color: #666;
  }
}
</style>

