<template>
  <view class="teacher-home" :style="{ paddingTop: navBarHeight + 'px' }">
    <NavBar ref="navBarRef" title="教师端" :show-back="false">
      <template #right>
        <u-icon name="bell" size="20" @click="handleNotification"></u-icon>
      </template>
    </NavBar>

    <scroll-view scroll-y class="home-content">
      <view class="welcome-section">
        <view class="user-info">
          <image class="avatar" :src="userInfo.avatar || '/static/images/default-avatar.png'" mode="aspectFill"></image>
          <view class="welcome-text">
            <text class="greeting">{{ userInfo.name || '王老师' }}, 下午好!</text>
          </view>
          <view class="notification-btn" @click="handleNotification">
            <u-icon name="bell" size="20"></u-icon>
            <u-badge v-if="unreadCount > 0" :value="unreadCount" :offset="[-5, 5]"></u-badge>
          </view>
        </view>
      </view>

      <view class="notice-section">
        <view class="notice-card">
          <view class="notice-content">
            <text class="notice-title">重要通知</text>
            <text class="notice-desc">系统将于今晚进行维护</text>
          </view>
          <text class="notice-link">查看详情</text>
        </view>
      </view>

      <view class="function-grid">
        <view class="function-item" @click="goToPage('/pages-teacher/student-manage/student-manage')">
          <u-icon name="account" size="32" color="#137fec"></u-icon>
          <text class="function-title">学生管理</text>
          <text class="function-desc">管理学生信息</text>
        </view>
        <view class="function-item" @click="goToPage('/pages-teacher/question-manage/question-manage')">
          <u-icon name="file-text" size="32" color="#137fec"></u-icon>
          <text class="function-title">试题管理</text>
          <text class="function-desc">查看和编辑题库</text>
        </view>
        <view class="function-item" @click="goToPage('/pages-teacher/smart-compose/smart-compose')">
          <u-icon name="magic-wand" size="32" color="#137fec"></u-icon>
          <text class="function-title">智能组卷</text>
          <text class="function-desc">快速创建试卷</text>
        </view>
        <view class="function-item" @click="goToPage('/pages-teacher/paper-compose/paper-compose')">
          <u-icon name="edit-pen" size="32" color="#137fec"></u-icon>
          <text class="function-title">手动组卷</text>
          <text class="function-desc">自定义试卷</text>
        </view>
        <view class="function-item" @click="goToPage('/pages-teacher/publish-exam/publish-exam')">
          <u-icon name="calendar" size="32" color="#137fec"></u-icon>
          <text class="function-title">发布考试</text>
          <text class="function-desc">组织考试</text>
        </view>
        <view class="function-item" @click="goToPage('/pages-teacher/paper-review/paper-review')">
          <u-icon name="checkmark-circle" size="32" color="#137fec"></u-icon>
          <text class="function-title">试卷批改</text>
          <text class="function-desc">批改学生试卷</text>
        </view>
      </view>

      <view class="stats-section">
        <view class="stat-card">
          <text class="stat-value">{{ stats.totalStudents || 0 }}</text>
          <text class="stat-label">学生总数</text>
        </view>
        <view class="stat-card">
          <text class="stat-value">{{ stats.totalPapers || 0 }}</text>
          <text class="stat-label">试卷总数</text>
        </view>
        <view class="stat-card">
          <text class="stat-value">{{ stats.pendingReview || 0 }}</text>
          <text class="stat-label">待批改</text>
        </view>
      </view>
    </scroll-view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import NavBar from '@/components/NavBar/NavBar.vue'
import { useUserStore } from '@/store/user'
import { useNavBarHeight } from '@/utils/useNavBarHeight'

const userStore = useUserStore()
const userInfo = ref(userStore.userInfo || {})
const unreadCount = ref(0)
const stats = ref({})
const navBarRef = ref(null)
const { navBarHeight, updateNavBarHeight } = useNavBarHeight(navBarRef)

onMounted(async () => {
  await updateNavBarHeight()
  loadData()
})

const loadData = async () => {
  // TODO: 加载首页数据
  stats.value = {
    totalStudents: 120,
    totalPapers: 45,
    pendingReview: 8
  }
}

const goToPage = (url) => {
  uni.navigateTo({ url })
}

const handleNotification = () => {
  // 跳转到通知页面
  console.log('查看通知')
}
</script>

<style lang="scss" scoped>
.teacher-home {
  min-height: 100vh;
  background-color: #f6f7f8;
  display: flex;
  flex-direction: column;
}

.home-content {
  flex: 1;
  padding: 32rpx;
  overflow: hidden;
}

.welcome-section {
  margin-bottom: 32rpx;
}

.user-info {
  display: flex;
  align-items: center;

  .avatar {
    width: 96rpx;
    height: 96rpx;
    border-radius: 50%;
    margin-right: 24rpx;
  }

  .welcome-text {
    flex: 1;

    .greeting {
      font-size: 56rpx;
      font-weight: bold;
      color: #1a1a1a;
    }
  }

  .notification-btn {
    position: relative;
    width: 80rpx;
    height: 80rpx;
    display: flex;
    align-items: center;
    justify-content: center;
  }
}

.notice-section {
  margin-bottom: 32rpx;
}

.notice-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background-color: #fff;
  border-radius: 24rpx;
  padding: 32rpx;
  box-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.05);

  .notice-content {
    flex: 1;

    .notice-title {
      display: block;
      font-size: 32rpx;
      font-weight: bold;
      color: #1a1a1a;
      margin-bottom: 8rpx;
    }

    .notice-desc {
      display: block;
      font-size: 28rpx;
      color: #999;
    }
  }

  .notice-link {
    font-size: 28rpx;
    color: #137fec;
    font-weight: 500;
  }
}

.function-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 24rpx;
  margin-bottom: 32rpx;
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

  .function-title {
    font-size: 28rpx;
    font-weight: bold;
    color: #1a1a1a;
  }

  .function-desc {
    font-size: 24rpx;
    color: #999;
  }
}

.stats-section {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24rpx;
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
</style>

