<template>
  <view class="paper-compose-page">
    <NavBar title="组卷" :show-back="true"></NavBar>
    
    <scroll-view scroll-y class="compose-content">
      <view class="form-section">
        <text class="section-title">试卷名称</text>
        <u-input v-model="form.name" placeholder="请输入试卷名称"></u-input>
      </view>

      <view class="form-section">
        <text class="section-title">试卷描述</text>
        <u-textarea v-model="form.description" placeholder="请输入试卷描述"></u-textarea>
      </view>

      <view class="form-section">
        <text class="section-title">题目列表</text>
        <view v-for="(item, index) in questionList" :key="index" class="question-item">
          <text>{{ index + 1 }}. {{ item.content }}</text>
          <u-icon name="close" size="16" @click="removeQuestion(index)"></u-icon>
        </view>
        <u-button type="primary" size="mini" text="添加题目" @click="showQuestionSelect = true"></u-button>
      </view>
    </scroll-view>

    <view class="compose-footer">
      <u-button type="primary" text="保存试卷" @click="handleSave"></u-button>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import NavBar from '@/components/NavBar/NavBar.vue'

const form = ref({
  name: '',
  description: ''
})
const questionList = ref([])
const showQuestionSelect = ref(false)

const removeQuestion = (index) => {
  questionList.value.splice(index, 1)
}

const handleSave = async () => {
  if (!form.value.name) {
    uni.showToast({ title: '请输入试卷名称', icon: 'none' })
    return
  }
  
  try {
    // TODO: 保存试卷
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
.paper-compose-page {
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

.question-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16rpx;
  background-color: #f3f4f6;
  border-radius: 16rpx;
  margin-bottom: 16rpx;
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

