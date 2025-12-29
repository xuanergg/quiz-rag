<template>
  <view class="teaching-config-page">
    <NavBar title="设置任教信息" :show-back="true"></NavBar>
    
    <scroll-view scroll-y class="config-content">
      <view class="form-section">
        <text class="section-title">选择教师</text>
        <view class="teacher-select" @click="showTeacherSelect = true">
          <text v-if="selectedTeacher">{{ selectedTeacher.name }}</text>
          <text v-else class="placeholder">请选择教师</text>
          <u-icon name="arrow-right" size="16"></u-icon>
        </view>
      </view>

      <view class="form-section">
        <text class="section-title">选择班级</text>
        <view class="class-select" @click="showClassSelect = true">
          <text v-if="selectedClass">{{ selectedClass.name }}</text>
          <text v-else class="placeholder">请选择班级</text>
          <u-icon name="arrow-right" size="16"></u-icon>
        </view>
      </view>

      <view class="form-section">
        <text class="section-title">选择学科</text>
        <view class="subject-list">
          <view
            v-for="(subject, index) in subjects"
            :key="index"
            class="subject-item"
            :class="{ active: selectedSubject === subject.value }"
            @click="selectedSubject = subject.value"
          >
            <text>{{ subject.label }}</text>
          </view>
        </view>
      </view>
    </scroll-view>

    <view class="config-footer">
      <u-button type="primary" text="保存" @click="handleSave"></u-button>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import NavBar from '@/components/NavBar/NavBar.vue'

const selectedTeacher = ref(null)
const selectedClass = ref(null)
const selectedSubject = ref('')
const showTeacherSelect = ref(false)
const showClassSelect = ref(false)

const subjects = [
  { label: '数学', value: 'math' },
  { label: '英语', value: 'english' },
  { label: '物理', value: 'physics' }
]

const handleSave = async () => {
  if (!selectedTeacher.value || !selectedClass.value || !selectedSubject.value) {
    uni.showToast({ title: '请填写完整信息', icon: 'none' })
    return
  }
  
  try {
    // TODO: 保存任教信息
    uni.showToast({ title: '保存成功', icon: 'success' })
    setTimeout(() => {
      uni.navigateBack()
    }, 1500)
  } catch (error) {
    uni.showToast({ title: error.message || '保存失败', icon: 'none' })
  }
}
</script>

<style lang="scss" scoped>
.teaching-config-page {
  min-height: 100vh;
  background-color: #f6f7f8;
  padding-bottom: 120rpx;
}

.config-content {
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

.teacher-select, .class-select {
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

.subject-list {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
}

.subject-item {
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

.config-footer {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 32rpx;
  background-color: #fff;
  border-top: 1rpx solid #f0f0f0;
}
</style>

