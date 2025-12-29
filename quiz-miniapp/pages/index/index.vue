<template>
  <view class="index-page">
    <view class="header" :style="{ paddingTop: statusBarHeight + 'px' }">
      <view class="logo">
        <u-icon name="star-fill" size="80" color="#137fec" />
      </view>
      <text class="title">智慧教学平台</text>
      <text class="desc">选择您的身份进入系统</text>
    </view>

    <view class="role-list">
      <view class="role-item" @click="selectRole('student')">
        <view class="icon-wrap student">
          <u-icon name="account" size="48" color="#fff" />
        </view>
        <text class="role-name">学生端</text>
        <text class="role-desc">在线学习·智能练习</text>
      </view>

      <view class="role-item" @click="selectRole('teacher')">
        <view class="icon-wrap teacher">
          <u-icon name="edit-pen" size="48" color="#fff" />
        </view>
        <text class="role-name">教师端</text>
        <text class="role-desc">组卷批改·数据分析</text>
      </view>

      <view class="role-item" @click="selectRole('admin')">
        <view class="icon-wrap admin">
          <u-icon name="setting" size="48" color="#fff" />
        </view>
        <text class="role-name">管理端</text>
        <text class="role-desc">系统管理·统筹规划</text>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'

const statusBarHeight = ref(0)

onLoad(() => {
  const systemInfo = uni.getSystemInfoSync()
  statusBarHeight.value = systemInfo.statusBarHeight || 0
})

const selectRole = (role) => {
  const urlMap = {
    student: '/pages/login/login?role=student',
    teacher: '/pages/login/login?role=teacher',
    admin: '/pages/login/login?role=admin'
  }

  uni.navigateTo({
    url: urlMap[role]
  })
}
</script>

<style lang="scss" scoped>
.index-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.header {
  padding: 96rpx 48rpx 64rpx;
  text-align: center;

  .logo {
    width: 160rpx;
    height: 160rpx;
    background-color: rgba(255, 255, 255, 0.2);
    border-radius: 40rpx;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto 32rpx;
    backdrop-filter: blur(10px);
  }

  .title {
    display: block;
    font-size: 56rpx;
    font-weight: bold;
    color: #fff;
    margin-bottom: 16rpx;
  }

  .desc {
    display: block;
    font-size: 28rpx;
    color: rgba(255, 255, 255, 0.8);
  }
}

.role-list {
  padding: 0 48rpx;
  display: flex;
  flex-direction: column;
  gap: 32rpx;

  .role-item {
    background-color: rgba(255, 255, 255, 0.95);
    border-radius: 32rpx;
    padding: 48rpx;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 16rpx;
    box-shadow: 0 16rpx 48rpx rgba(0, 0, 0, 0.2);

    .icon-wrap {
      width: 128rpx;
      height: 128rpx;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;

      &.student {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      }

      &.teacher {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
      }

      &.admin {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
      }
    }

    .role-name {
      font-size: 36rpx;
      font-weight: bold;
      color: #1a1a1a;
    }

    .role-desc {
      font-size: 24rpx;
      color: #999;
    }
  }
}
</style>
