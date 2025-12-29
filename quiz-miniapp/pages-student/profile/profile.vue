<template>
  <view class="profile-page">
    <NavBar title="我的" :show-back="false"></NavBar>
    
    <scroll-view scroll-y class="profile-content">
      <view class="user-section">
        <view class="user-info">
          <image class="avatar" :src="userInfo.avatar || '/static/images/default-avatar.png'" mode="aspectFill"></image>
          <view class="user-details">
            <text class="user-name">{{ userInfo.name || '未设置' }}</text>
            <text class="user-phone">{{ formatPhone(userInfo.phone) }}</text>
          </view>
        </view>
      </view>

      <view class="stats-section">
        <view class="stat-item">
          <text class="stat-value">{{ stats.totalPractice || 0 }}</text>
          <text class="stat-label">总练习</text>
        </view>
        <view class="stat-item">
          <text class="stat-value">{{ stats.totalScore || 0 }}</text>
          <text class="stat-label">总得分</text>
        </view>
        <view class="stat-item">
          <text class="stat-value">{{ stats.accuracy || 0 }}%</text>
          <text class="stat-label">正确率</text>
        </view>
      </view>

      <view class="menu-section">
        <view class="menu-item" @click="goToPage('/pages-student/wrong-questions/wrong-questions')">
          <u-icon name="close-circle" size="20" color="#137fec"></u-icon>
          <text>错题集</text>
          <u-icon name="arrow-right" size="16"></u-icon>
        </view>
        <view class="menu-item" @click="goToCollect">
          <u-icon name="star" size="20" color="#137fec"></u-icon>
          <text>我的收藏</text>
          <u-icon name="arrow-right" size="16"></u-icon>
        </view>
        <view class="menu-item" @click="goToPage('/pages-student/report-select/report-select')">
          <u-icon name="bar-chart" size="20" color="#137fec"></u-icon>
          <text>成绩报告</text>
          <u-icon name="arrow-right" size="16"></u-icon>
        </view>
      </view>

      <view class="menu-section">
        <view class="menu-item" @click="goToSettings">
          <u-icon name="setting" size="20" color="#137fec"></u-icon>
          <text>设置</text>
          <u-icon name="arrow-right" size="16"></u-icon>
        </view>
        <view class="menu-item" @click="handleLogout">
          <u-icon name="logout" size="20" color="#ef4444"></u-icon>
          <text>退出登录</text>
          <u-icon name="arrow-right" size="16"></u-icon>
        </view>
      </view>
    </scroll-view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import NavBar from '@/components/NavBar/NavBar.vue'
import { useUserStore } from '@/store/user'
import { getStudyStats, getCollectList } from '@/api/student'
import { formatPhone } from '@/utils/format'

const userStore = useUserStore()
const userInfo = ref(userStore.userInfo || {})
const stats = ref({})

onMounted(() => {
  loadStats()
})

const loadStats = async () => {
  try {
    const res = await getStudyStats()
    stats.value = res || {}
  } catch (error) {
    console.error('加载统计失败:', error)
  }
}

const goToPage = (url) => {
  uni.navigateTo({ url })
}

const goToCollect = async () => {
  // 跳转到收藏列表
  console.log('跳转到收藏')
}

const goToSettings = () => {
  // 跳转到设置页面
  console.log('跳转到设置')
}

const handleLogout = () => {
  uni.showModal({
    title: '提示',
    content: '确定要退出登录吗？',
    success: async (res) => {
      if (res.confirm) {
        await userStore.logout()
        uni.reLaunch({ url: '/pages/login/login' })
      }
    }
  })
}
</script>

<style lang="scss" scoped>
.profile-page {
  min-height: 100vh;
  background-color: #f6f7f8;
}

.profile-content {
  height: calc(100vh - 88rpx);
}

.user-section {
  background-color: #fff;
  padding: 48rpx 32rpx;
  margin-bottom: 24rpx;
}

.user-info {
  display: flex;
  align-items: center;

  .avatar {
    width: 120rpx;
    height: 120rpx;
    border-radius: 50%;
    margin-right: 32rpx;
  }

  .user-details {
    flex: 1;

    .user-name {
      display: block;
      font-size: 40rpx;
      font-weight: bold;
      color: #1a1a1a;
      margin-bottom: 8rpx;
    }

    .user-phone {
      display: block;
      font-size: 28rpx;
      color: #999;
    }
  }
}

.stats-section {
  display: flex;
  background-color: #fff;
  padding: 32rpx;
  margin-bottom: 24rpx;
}

.stat-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;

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

.menu-section {
  background-color: #fff;
  margin-bottom: 24rpx;
}

.menu-item {
  display: flex;
  align-items: center;
  padding: 32rpx;
  border-bottom: 1rpx solid #f0f0f0;
  gap: 24rpx;

  text {
    flex: 1;
    font-size: 28rpx;
    color: #1a1a1a;
  }

  &:last-child {
    border-bottom: none;
  }
}
</style>

