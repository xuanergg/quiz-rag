<template>
  <view class="paper-card" @click="handleClick">
    <view class="paper-header">
      <text class="paper-title">{{ paper.title }}</text>
      <view class="paper-tag" v-if="paper.tag">
        {{ paper.tag }}
      </view>
    </view>
    
    <view class="paper-info">
      <view class="info-item" v-if="paper.subject">
        <u-icon name="book" size="14" color="#999"></u-icon>
        <text class="info-text">{{ paper.subject }}</text>
      </view>
      <view class="info-item" v-if="paper.questionCount">
        <u-icon name="list" size="14" color="#999"></u-icon>
        <text class="info-text">{{ paper.questionCount }} 题</text>
      </view>
      <view class="info-item" v-if="paper.duration">
        <u-icon name="clock" size="14" color="#999"></u-icon>
        <text class="info-text">{{ paper.duration }} 分钟</text>
      </view>
    </view>
    
    <view class="paper-footer">
      <view class="paper-meta">
        <text class="meta-text" v-if="paper.createTime">
          {{ formatDate(paper.createTime, 'YYYY-MM-DD') }}
        </text>
        <text class="meta-text" v-if="paper.difficulty">
          难度：{{ paper.difficulty }}
        </text>
      </view>
      <view class="paper-action">
        <u-icon name="arrow-right" size="16" color="#999"></u-icon>
      </view>
    </view>
  </view>
</template>

<script setup>
import { formatDate } from '@/utils/format'

const props = defineProps({
  paper: {
    type: Object,
    required: true
  }
})

const emit = defineEmits(['click'])

const handleClick = () => {
  emit('click', props.paper)
}
</script>

<style lang="scss" scoped>
.paper-card {
  background: #fff;
  border-radius: 16rpx;
  padding: 32rpx;
  margin-bottom: 24rpx;
  box-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.05);
}

.paper-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16rpx;
}

.paper-title {
  flex: 1;
  font-size: 32rpx;
  font-weight: 600;
  color: #333;
}

.paper-tag {
  padding: 4rpx 12rpx;
  background: rgba(19, 127, 236, 0.1);
  color: #137fec;
  border-radius: 4rpx;
  font-size: 20rpx;
}

.paper-info {
  display: flex;
  align-items: center;
  gap: 24rpx;
  margin-bottom: 16rpx;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 8rpx;
}

.info-text {
  font-size: 24rpx;
  color: #999;
}

.paper-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 16rpx;
  border-top: 1rpx solid #f0f0f0;
}

.paper-meta {
  display: flex;
  align-items: center;
  gap: 16rpx;
}

.meta-text {
  font-size: 24rpx;
  color: #999;
}

.paper-action {
  display: flex;
  align-items: center;
}
</style>

