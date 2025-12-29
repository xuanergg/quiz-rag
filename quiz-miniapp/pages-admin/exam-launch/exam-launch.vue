<template>
  <view class="exam-launch-page">
    <NavBar title="整体考试发起" :show-back="true"></NavBar>
    
    <scroll-view scroll-y class="launch-content">
      <view class="form-section">
        <text class="section-title">选择试卷</text>
        <view class="paper-select" @click="showPaperSelect = true">
          <text v-if="selectedPaper">{{ selectedPaper.name }}</text>
          <text v-else class="placeholder">请选择试卷</text>
          <u-icon name="arrow-right" size="16"></u-icon>
        </view>
      </view>

      <view class="form-section">
        <text class="section-title">考试设置</text>
        <view class="setting-item">
          <text>考试时间</text>
          <u-input v-model="form.duration" placeholder="分钟" type="number"></u-input>
        </view>
        <view class="setting-item">
          <text>开始时间</text>
          <u-input v-model="form.startTime" placeholder="选择开始时间"></u-input>
        </view>
      </view>

      <view class="form-section">
        <text class="section-title">选择参与班级</text>
        <view class="class-list">
          <view
            v-for="(item, index) in classList"
            :key="index"
            class="class-item"
            :class="{ active: selectedClasses.includes(item.id) }"
            @click="toggleClass(item.id)"
          >
            <text>{{ item.name }}</text>
          </view>
        </view>
      </view>
    </scroll-view>

    <view class="launch-footer">
      <u-button type="primary" text="发布考试" @click="handleLaunch"></u-button>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import NavBar from '@/components/NavBar/NavBar.vue'

const selectedPaper = ref(null)
const form = ref({
  duration: '',
  startTime: ''
})
const classList = ref([])
const selectedClasses = ref([])
const showPaperSelect = ref(false)

const toggleClass = (id) => {
  const index = selectedClasses.value.indexOf(id)
  if (index > -1) {
    selectedClasses.value.splice(index, 1)
  } else {
    selectedClasses.value.push(id)
  }
}

const handleLaunch = async () => {
  if (!selectedPaper.value) {
    uni.showToast({ title: '请选择试卷', icon: 'none' })
    return
  }
  
  if (selectedClasses.value.length === 0) {
    uni.showToast({ title: '请选择班级', icon: 'none' })
    return
  }
  
  try {
    // TODO: 发布考试
    uni.showToast({ title: '发布成功', icon: 'success' })
    setTimeout(() => {
      uni.navigateBack()
    }, 1500)
  } catch (error) {
    uni.showToast({ title: error.message || '发布失败', icon: 'none' })
  }
}
</script>

<style lang="scss" scoped>
.exam-launch-page {
  min-height: 100vh;
  background-color: #f6f7f8;
  padding-bottom: 120rpx;
}

.launch-content {
  height: calc(100vh - 88rpx - 120rpx);
  padding: 32rpx;
}

.form-section {
  background-color: #fff;
  border-radius: 24rpx;
  padding: 32rpx;
  margin-bottom: 24rpx;
}

.section-title {
  display: block;
  font-size: 32rpx;
  font-weight: bold;
  color: #1a1a1a;
  margin-bottom: 24rpx;
}

.paper-select {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 24rpx;
  background-color: #f3f4f6;
  border-radius: 16rpx;

  .placeholder {
    color: #999;
  }
}

.setting-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 24rpx;

  text {
    font-size: 28rpx;
    color: #666;
    width: 200rpx;
  }
}

.class-list {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
}

.class-item {
  padding: 16rpx 32rpx;
  background-color: #f3f4f6;
  border-radius: 48rpx;
  font-size: 28rpx;
  color: #666;

  &.active {
    background-color: #137fec;
    color: #fff;
  }
}

.launch-footer {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 32rpx;
  background-color: #fff;
  border-top: 1rpx solid #f0f0f0;
}
</style>

