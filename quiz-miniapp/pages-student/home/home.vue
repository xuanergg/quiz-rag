<template>
  <view class="student-home" :style="{ paddingTop: navBarHeight + 'px' }">
    <NavBar ref="navBarRef" title="学生端" :show-back="false">
      <template #right>
        <u-icon name="bell" size="20" @click="handleNotification"></u-icon>
      </template>
    </NavBar>

    <scroll-view scroll-y class="home-content">
      <!-- 欢迎区域 -->
      <view class="welcome-section">
        <view class="welcome-header">
          <view class="avatar">
            <image :src="userInfo.avatar || '/static/images/default-avatar.png'" mode="aspectFill"></image>
          </view>
          <view class="welcome-text">
            <text class="greeting">欢迎, {{ userInfo.name || '同学' }}!</text>
          </view>
          <view class="notification-btn" @click="handleNotification">
            <u-icon name="bell" size="20"></u-icon>
            <u-badge v-if="unreadCount > 0" :value="unreadCount" :offset="[-5, 5]"></u-badge>
          </view>
        </view>

        <!-- 搜索框 -->
        <view class="search-box" @click="goToSearch">
          <u-icon name="search" size="18" color="#999"></u-icon>
          <text class="search-placeholder">搜题目、搜答案...</text>
        </view>
      </view>

      <!-- 轮播通知 -->
      <view class="notice-section">
        <swiper class="notice-swiper" :indicator-dots="true" :autoplay="true" :interval="3000" :duration="500">
          <swiper-item v-for="(notice, index) in notices" :key="index" @click="handleNoticeClick(notice)">
            <view class="notice-item" :class="notice.type">
              <view class="notice-content">
                <text class="notice-title">{{ notice.title }}</text>
                <text class="notice-desc">{{ notice.desc }}</text>
              </view>
              <view class="notice-btn">查看详情</view>
            </view>
          </swiper-item>
        </swiper>
      </view>

      <!-- 我的课程 -->
      <view class="section">
        <view class="section-header">
          <text class="section-title">我的课程</text>
        </view>
        <scroll-view scroll-x class="category-scroll">
          <view class="category-list">
            <view
              v-for="(category, index) in categories"
              :key="index"
              class="category-item"
              :class="{ active: currentCategory === category.value }"
              @click="switchCategory(category.value)"
            >
              <text>{{ category.label }}</text>
            </view>
          </view>
        </scroll-view>

        <view class="course-list">
          <view
            v-for="(course, index) in courses"
            :key="index"
            class="course-card"
            @click="goToCourse(course)"
          >
            <image class="course-image" :src="course.image" mode="aspectFill"></image>
            <view class="course-info">
              <text class="course-name">{{ course.name }}</text>
              <text class="course-teacher">{{ course.teacher }}</text>
              <view class="course-progress">
                <u-line-progress :percentage="course.progress" :show-percent="false" active-color="#137fec"></u-line-progress>
                <text class="progress-text">{{ course.progress }}% 完成</text>
              </view>
              <u-button type="primary" size="mini" text="继续学习" @click.stop="continueCourse(course)"></u-button>
            </view>
          </view>
        </view>
      </view>

      <!-- 继续学习 -->
      <view class="section">
        <view class="section-header">
          <text class="section-title">继续学习</text>
        </view>
        <scroll-view scroll-x class="continue-scroll">
          <view class="continue-list">
            <view
              v-for="(item, index) in continueList"
              :key="index"
              class="continue-item"
              @click="goToContent(item)"
            >
              <view class="continue-image">
                <image :src="item.image" mode="aspectFill"></image>
                <view class="play-overlay">
                  <u-icon :name="item.type === 'video' ? 'play-circle-fill' : 'file-text'" size="40" color="#fff"></u-icon>
                </view>
              </view>
              <text class="continue-title">{{ item.title }}</text>
              <text class="continue-type">{{ item.typeName }}</text>
            </view>
          </view>
        </scroll-view>
      </view>

      <!-- 快捷功能 -->
      <view class="section">
        <view class="section-header">
          <text class="section-title">快捷功能</text>
        </view>
        <view class="function-grid">
          <view class="function-item" @click="goToPage('/pages-student/library/library')">
            <u-icon name="file-text" size="32" color="#137fec"></u-icon>
            <text>试题卷库</text>
          </view>
          <view class="function-item" @click="goToPage('/pages-student/practice-config/practice-config')">
            <u-icon name="edit-pen" size="32" color="#137fec"></u-icon>
            <text>定制练习</text>
          </view>
          <view class="function-item" @click="goToPage('/pages-student/wrong-questions/wrong-questions')">
            <u-icon name="close-circle" size="32" color="#137fec"></u-icon>
            <text>错题集</text>
          </view>
          <view class="function-item" @click="goToPage('/pages-student/report-select/report-select')">
            <u-icon name="bar-chart" size="32" color="#137fec"></u-icon>
            <text>成绩报告</text>
          </view>
        </view>
      </view>

      <!-- 最近练习 -->
      <view class="section">
        <view class="section-header">
          <text class="section-title">最近练习</text>
        </view>
        <view class="practice-list">
          <view
            v-for="(practice, index) in recentPractices"
            :key="index"
            class="practice-item"
            @click="goToPractice(practice)"
          >
            <view class="practice-info">
              <text class="practice-name">{{ practice.name }}</text>
              <text class="practice-time">{{ formatDate(practice.time, 'MM-DD HH:mm') }}</text>
            </view>
            <view class="practice-score" :class="practice.score >= 60 ? 'pass' : 'fail'">
              <text>{{ practice.score }}分</text>
            </view>
          </view>
        </view>
      </view>
    </scroll-view>

    <!-- 底部导航 -->
    <view class="bottom-nav">
      <view class="nav-item active" @click="goToPage('/pages-student/home/home')">
        <u-icon name="home" size="24" color="#137fec"></u-icon>
        <text>首页</text>
      </view>
      <view class="nav-item" @click="goToPage('/pages-student/library/library')">
        <u-icon name="file-text" size="24"></u-icon>
        <text>卷库</text>
      </view>
      <view class="nav-item" @click="goToPage('/pages-student/search/search')">
        <u-icon name="search" size="24"></u-icon>
        <text>搜题</text>
      </view>
      <view class="nav-item" @click="goToPage('/pages-student/profile/profile')">
        <u-icon name="account" size="24"></u-icon>
        <text>我的</text>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useUserStore } from '@/store/user'
import { getHomeData, getStudyStats } from '@/api/student'
import { formatDate } from '@/utils/format'
import NavBar from '@/components/NavBar/NavBar.vue'
import { useNavBarHeight } from '@/utils/useNavBarHeight'

const userStore = useUserStore()
const userInfo = ref(userStore.userInfo || {})
const unreadCount = ref(0)
const currentCategory = ref('all')
const notices = ref([])
const categories = ref([
  { label: '全部', value: 'all' },
  { label: '数学', value: 'math' },
  { label: '英语', value: 'english' },
  { label: '物理', value: 'physics' },
  { label: '计算机科学', value: 'cs' }
])
const courses = ref([])
const continueList = ref([])
const recentPractices = ref([])
const navBarRef = ref(null)
const { navBarHeight, updateNavBarHeight } = useNavBarHeight(navBarRef)

onMounted(async () => {
  await updateNavBarHeight()
  await loadHomeData()
})

const loadHomeData = async () => {
  try {
    const data = await getHomeData()
    notices.value = data.notices || []
    courses.value = data.courses || []
    continueList.value = data.continueList || []
    recentPractices.value = data.recentPractices || []
    unreadCount.value = data.unreadCount || 0
  } catch (error) {
    console.error('加载首页数据失败:', error)
  }
}

const switchCategory = (value) => {
  currentCategory.value = value
  // 重新加载课程列表
  loadHomeData()
}

const goToSearch = () => {
  uni.navigateTo({ url: '/pages-student/search/search' })
}

const goToPage = (url) => {
  uni.navigateTo({ url })
}

const goToCourse = (course) => {
  // 跳转到课程详情
  console.log('跳转到课程:', course)
}

const continueCourse = (course) => {
  // 继续学习课程
  console.log('继续学习:', course)
}

const goToContent = (item) => {
  // 跳转到内容
  console.log('跳转到内容:', item)
}

const goToPractice = (practice) => {
  // 跳转到练习详情
  uni.navigateTo({ url: `/pages-student/report-select/report-select?id=${practice.id}` })
}

const handleNotification = () => {
  uni.navigateTo({ url: '/pages-student/profile/profile?tab=notification' })
}

const handleNoticeClick = (notice) => {
  if (notice.link) {
    uni.navigateTo({ url: notice.link })
  }
}
</script>

<style lang="scss" scoped>
.student-home {
  min-height: 100vh;
  background-color: #f6f7f8;
  padding-bottom: 100rpx;
  display: flex;
  flex-direction: column;
}

.home-content {
  flex: 1;
  overflow: hidden;
}

.welcome-section {
  padding: 32rpx;
  background-color: #fff;
}

.welcome-header {
  display: flex;
  align-items: center;
  margin-bottom: 24rpx;

  .avatar {
    width: 80rpx;
    height: 80rpx;
    border-radius: 50%;
    overflow: hidden;
    margin-right: 24rpx;

    image {
      width: 100%;
      height: 100%;
    }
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

.search-box {
  display: flex;
  align-items: center;
  height: 96rpx;
  background-color: #fff;
  border-radius: 48rpx;
  padding: 0 32rpx;
  box-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.05);

  .search-placeholder {
    margin-left: 16rpx;
    font-size: 28rpx;
    color: #999;
  }
}

.notice-section {
  padding: 32rpx;
  height: 240rpx;
}

.notice-swiper {
  height: 100%;
}

.notice-item {
  height: 100%;
  border-radius: 24rpx;
  padding: 32rpx;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  position: relative;
  overflow: hidden;

  &.blue {
    background: linear-gradient(135deg, rgba(19, 127, 236, 0.9), rgba(19, 127, 236, 0.7));
  }

  &.amber {
    background: linear-gradient(135deg, rgba(245, 158, 11, 0.9), rgba(245, 158, 11, 0.7));
  }

  .notice-content {
    .notice-title {
      display: block;
      font-size: 36rpx;
      font-weight: bold;
      color: #fff;
      margin-bottom: 16rpx;
    }

    .notice-desc {
      display: block;
      font-size: 28rpx;
      color: rgba(255, 255, 255, 0.9);
    }
  }

  .notice-btn {
    width: fit-content;
    padding: 16rpx 32rpx;
    background-color: #fff;
    border-radius: 48rpx;
    font-size: 24rpx;
    color: #137fec;
    font-weight: 500;
  }
}

.section {
  margin-bottom: 32rpx;
}

.section-header {
  padding: 0 32rpx 24rpx;

  .section-title {
    font-size: 44rpx;
    font-weight: bold;
    color: #1a1a1a;
  }
}

.category-scroll {
  white-space: nowrap;
}

.category-list {
  display: flex;
  padding: 0 32rpx;
  gap: 24rpx;
}

.category-item {
  padding: 16rpx 32rpx;
  background-color: #e5e7eb;
  border-radius: 48rpx;
  font-size: 28rpx;
  color: #666;
  white-space: nowrap;

  &.active {
    background-color: #137fec;
    color: #fff;
  }
}

.course-list {
  padding: 0 32rpx;
}

.course-card {
  display: flex;
  background-color: #fff;
  border-radius: 24rpx;
  margin-bottom: 24rpx;
  overflow: hidden;
  box-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.05);

  .course-image {
    width: 192rpx;
    height: 144rpx;
    flex-shrink: 0;
  }

  .course-info {
    flex: 1;
    padding: 32rpx;
    display: flex;
    flex-direction: column;
    justify-content: space-between;

    .course-name {
      font-size: 36rpx;
      font-weight: bold;
      color: #1a1a1a;
      margin-bottom: 8rpx;
    }

    .course-teacher {
      font-size: 28rpx;
      color: #999;
      margin-bottom: 16rpx;
    }

    .course-progress {
      display: flex;
      align-items: center;
      gap: 16rpx;
      margin-bottom: 16rpx;

      .progress-text {
        font-size: 24rpx;
        color: #999;
        white-space: nowrap;
      }
    }
  }
}

.continue-scroll {
  white-space: nowrap;
}

.continue-list {
  display: flex;
  padding: 0 32rpx;
  gap: 32rpx;
}

.continue-item {
  width: 240rpx;
  flex-shrink: 0;

  .continue-image {
    width: 100%;
    height: 180rpx;
    border-radius: 24rpx;
    overflow: hidden;
    position: relative;
    margin-bottom: 16rpx;

    image {
      width: 100%;
      height: 100%;
    }

    .play-overlay {
      position: absolute;
      top: 50%;
      left: 50%;
      transform: translate(-50%, -50%);
      width: 80rpx;
      height: 80rpx;
      background-color: rgba(0, 0, 0, 0.4);
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
    }
  }

  .continue-title {
    display: block;
    font-size: 28rpx;
    font-weight: 500;
    color: #1a1a1a;
    margin-bottom: 8rpx;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .continue-type {
    display: block;
    font-size: 24rpx;
    color: #999;
  }
}

.function-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 32rpx;
  padding: 0 32rpx;
}

.function-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16rpx;
  padding: 32rpx 0;

  text {
    font-size: 24rpx;
    color: #666;
  }
}

.practice-list {
  padding: 0 32rpx;
}

.practice-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background-color: #fff;
  border-radius: 24rpx;
  padding: 32rpx;
  margin-bottom: 24rpx;
  box-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.05);

  .practice-info {
    flex: 1;

    .practice-name {
      display: block;
      font-size: 32rpx;
      font-weight: 500;
      color: #1a1a1a;
      margin-bottom: 8rpx;
    }

    .practice-time {
      display: block;
      font-size: 24rpx;
      color: #999;
    }
  }

  .practice-score {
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
}

.bottom-nav {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  height: 100rpx;
  background-color: #fff;
  border-top: 1rpx solid #e5e7eb;
  display: flex;
  justify-content: space-around;
  align-items: center;
  z-index: 100;
}

.nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
  flex: 1;

  text {
    font-size: 20rpx;
    color: #999;
  }

  &.active text {
    color: #137fec;
  }
}
</style>

