<template>
  <view class="smart-compose-page">
    <NavBar title="智能组卷" :show-back="true"></NavBar>
    
    <scroll-view scroll-y class="compose-content">
      <view class="form-section">
        <text class="section-title">试卷名称</text>
        <u-input v-model="form.name" placeholder="请输入试卷名称"></u-input>
      </view>

      <view class="form-section">
        <text class="section-title">组卷策略</text>
        <view class="strategy-item">
          <text>知识点分布</text>
          <u-input v-model="form.knowledgePoints" placeholder="选择知识点"></u-input>
        </view>
        <view class="strategy-item">
          <text>难度分布</text>
          <u-input v-model="form.difficulty" placeholder="选择难度"></u-input>
        </view>
        <view class="strategy-item">
          <text>题型分布</text>
          <u-input v-model="form.questionTypes" placeholder="选择题型"></u-input>
        </view>
      </view>
    </scroll-view>

    <view class="compose-footer">
      <u-button type="primary" text="生成试卷" @click="handleGenerate"></u-button>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import NavBar from '@/components/NavBar/NavBar.vue'

const form = ref({
  name: '',
  knowledgePoints: '',
  difficulty: '',
  questionTypes: ''
})

const handleGenerate = async () => {
  if (!form.value.name) {
    uni.showToast({ title: '请输入试卷名称', icon: 'none' })
    return
  }
  
  try {
    // TODO: 生成试卷
    uni.showToast({ title: '生成成功', icon: 'success' })
    setTimeout(() => {
      uni.navigateBack()
    }, 1500)
  } catch (error) {
    uni.showToast({ title: error.message || '生成失败', icon: 'none' })
  }
}
</script>

<style lang="scss" scoped>
.smart-compose-page {
  min-height: 100vh;
  background-color: #f6f7f8;
  padding-bottom: 120rpx;
}

.compose-content {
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

.strategy-item {
  margin-bottom: 24rpx;

  text {
    display: block;
    font-size: 28rpx;
    color: #666;
    margin-bottom: 16rpx;
  }
}

.compose-footer {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 32rpx;
  background-color: #fff;
  border-top: 1rpx solid #f0f0f0;
}
</style>

