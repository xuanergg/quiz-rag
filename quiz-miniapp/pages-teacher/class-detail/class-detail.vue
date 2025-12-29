<template>
  <view class="class-detail-page">
    <NavBar title="班级详情" :show-back="true"></NavBar>
    
    <view class="class-info">
      <text class="class-name">{{ classInfo.name }}</text>
      <text class="class-code">班级代码：{{ classInfo.code }}</text>
    </view>

    <view class="function-section">
      <view class="function-item" @click="goToScoreAnalysis">
        <u-icon name="bar-chart" size="32" color="#137fec"></u-icon>
        <text>成绩分析</text>
      </view>
      <view class="function-item" @click="goToWrongAnalysis">
        <u-icon name="close-circle" size="32" color="#137fec"></u-icon>
        <text>错题分析</text>
      </view>
    </view>

    <scroll-view scroll-y class="student-list">
      <view
        v-for="(item, index) in studentList"
        :key="index"
        class="student-item"
      >
        <image class="avatar" :src="item.avatar || '/static/images/default-avatar.png'" mode="aspectFill"></image>
        <view class="student-info">
          <text class="student-name">{{ item.name }}</text>
          <text class="student-id">学号：{{ item.studentId }}</text>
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
const classInfo = ref({})
const studentList = ref([])

onLoad((options) => {
  if (options.id) {
    classId.value = options.id
    loadClassDetail()
  }
})

const loadClassDetail = async () => {
  // TODO: 加载班级详情
  classInfo.value = {
    name: '计算机科学1班',
    code: 'CS2024-01'
  }
  studentList.value = []
}

const goToScoreAnalysis = () => {
  uni.navigateTo({
    url: `/pages-teacher/score-analysis/score-analysis?classId=${classId.value}`
  })
}

const goToWrongAnalysis = () => {
  uni.navigateTo({
    url: `/pages-teacher/wrong-analysis/wrong-analysis?classId=${classId.value}`
  })
}
</script>

<style lang="scss" scoped>
.class-detail-page {
  min-height: 100vh;
  background-color: #f6f7f8;
}

.class-info {
  background-color: #fff;
  padding: 32rpx;
  margin-bottom: 24rpx;

  .class-name {
    display: block;
    font-size: 40rpx;
    font-weight: bold;
    color: #1a1a1a;
    margin-bottom: 8rpx;
  }

  .class-code {
    display: block;
    font-size: 28rpx;
    color: #999;
  }
}

.function-section {
  display: flex;
  padding: 0 32rpx;
  gap: 24rpx;
  margin-bottom: 24rpx;
}

.function-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16rpx;
  background-color: #fff;
  border-radius: 24rpx;
  padding: 32rpx;

  text {
    font-size: 28rpx;
    color: #666;
  }
}

.student-list {
  height: calc(100vh - 400rpx);
  padding: 32rpx;
}

.student-item {
  display: flex;
  align-items: center;
  background-color: #fff;
  border-radius: 24rpx;
  padding: 32rpx;
  margin-bottom: 24rpx;
  gap: 24rpx;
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
</style>

