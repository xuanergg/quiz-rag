<template>
  <view class="paper-review-page">
    <NavBar title="试卷批改" :show-back="true"></NavBar>
    
    <scroll-view scroll-y class="review-list">
      <view
        v-for="(item, index) in reviewList"
        :key="index"
        class="review-item"
        @click="goToReview(item)"
      >
        <view class="review-info">
          <text class="student-name">{{ item.studentName }}</text>
          <text class="paper-name">{{ item.paperName }}</text>
          <text class="submit-time">{{ formatDate(item.submitTime, 'YYYY-MM-DD HH:mm') }}</text>
        </view>
        <view class="review-status" :class="item.status">
          <text>{{ item.statusText }}</text>
        </view>
      </view>
      <u-empty v-if="reviewList.length === 0" text="暂无待批改试卷"></u-empty>
    </scroll-view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import NavBar from '@/components/NavBar/NavBar.vue'
import { formatDate } from '@/utils/format'

const reviewList = ref([])

onMounted(() => {
  loadReviewList()
})

const loadReviewList = async () => {
  // TODO: 加载待批改列表
  reviewList.value = []
}

const goToReview = (item) => {
  uni.navigateTo({
    url: `/pages-teacher/paper-review/review-detail?id=${item.id}`
  })
}
</script>

<style lang="scss" scoped>
.paper-review-page {
  min-height: 100vh;
  background-color: #f6f7f8;
}

.review-list {
  height: calc(100vh - 88rpx);
  padding: 32rpx;
}

.review-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background-color: #fff;
  border-radius: 24rpx;
  padding: 32rpx;
  margin-bottom: 24rpx;
}

.review-info {
  flex: 1;

  .student-name {
    display: block;
    font-size: 32rpx;
    font-weight: 500;
    color: #1a1a1a;
    margin-bottom: 8rpx;
  }

  .paper-name {
    display: block;
    font-size: 28rpx;
    color: #666;
    margin-bottom: 8rpx;
  }

  .submit-time {
    display: block;
    font-size: 24rpx;
    color: #999;
  }
}

.review-status {
  padding: 16rpx 32rpx;
  border-radius: 48rpx;
  font-size: 24rpx;

  &.pending {
    background-color: rgba(245, 158, 11, 0.1);
    color: #f59e0b;
  }

  &.reviewed {
    background-color: rgba(34, 197, 94, 0.1);
    color: #22c55e;
  }
}
</style>

