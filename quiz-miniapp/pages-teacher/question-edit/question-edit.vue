<template>
  <view class="question-edit-page">
    <NavBar :title="isEdit ? '编辑试题' : '新增试题'" :show-back="true"></NavBar>
    
    <scroll-view scroll-y class="edit-content">
      <view class="form-section">
        <text class="section-title">题目类型</text>
        <u-radio-group v-model="form.type">
          <u-radio name="single" label="单选题"></u-radio>
          <u-radio name="multiple" label="多选题"></u-radio>
          <u-radio name="fill" label="填空题"></u-radio>
          <u-radio name="short" label="简答题"></u-radio>
        </u-radio-group>
      </view>

      <view class="form-section">
        <text class="section-title">题目内容</text>
        <u-textarea v-model="form.content" placeholder="请输入题目内容" :maxlength="1000"></u-textarea>
      </view>

      <view class="form-section" v-if="form.type === 'single' || form.type === 'multiple'">
        <text class="section-title">选项</text>
        <view v-for="(option, index) in form.options" :key="index" class="option-item">
          <u-input v-model="option.text" :placeholder="`选项 ${option.label}`"></u-input>
          <u-icon name="close" size="20" @click="removeOption(index)" v-if="form.options.length > 2"></u-icon>
        </view>
        <u-button type="primary" size="mini" text="添加选项" @click="addOption"></u-button>
      </view>

      <view class="form-section">
        <text class="section-title">正确答案</text>
        <u-input v-model="form.answer" placeholder="请输入正确答案"></u-input>
      </view>

      <view class="form-section">
        <text class="section-title">解析</text>
        <u-textarea v-model="form.analysis" placeholder="请输入题目解析" :maxlength="500"></u-textarea>
      </view>

      <view class="form-section">
        <text class="section-title">学科</text>
        <u-input v-model="form.subject" placeholder="请输入学科"></u-input>
      </view>

      <view class="form-section">
        <text class="section-title">难度</text>
        <u-radio-group v-model="form.difficulty">
          <u-radio name="easy" label="简单"></u-radio>
          <u-radio name="medium" label="中等"></u-radio>
          <u-radio name="hard" label="困难"></u-radio>
        </u-radio-group>
      </view>
    </scroll-view>

    <view class="edit-footer">
      <u-button type="primary" text="保存" @click="handleSave"></u-button>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import NavBar from '@/components/NavBar/NavBar.vue'

const isEdit = ref(false)
const questionId = ref('')
const form = ref({
  type: 'single',
  content: '',
  options: [
    { label: 'A', text: '' },
    { label: 'B', text: '' }
  ],
  answer: '',
  analysis: '',
  subject: '',
  difficulty: 'medium'
})

onLoad((options) => {
  if (options.id) {
    isEdit.value = true
    questionId.value = options.id
    loadQuestion()
  }
})

const loadQuestion = async () => {
  // TODO: 加载题目数据
}

const addOption = () => {
  const labels = ['A', 'B', 'C', 'D', 'E', 'F']
  const nextLabel = labels[form.value.options.length]
  form.value.options.push({ label: nextLabel, text: '' })
}

const removeOption = (index) => {
  form.value.options.splice(index, 1)
}

const handleSave = async () => {
  if (!form.value.content) {
    uni.showToast({ title: '请输入题目内容', icon: 'none' })
    return
  }
  
  try {
    // TODO: 保存题目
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
.question-edit-page {
  min-height: 100vh;
  background-color: #f6f7f8;
  padding-bottom: 120rpx;
}

.edit-content {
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

.option-item {
  display: flex;
  align-items: center;
  gap: 16rpx;
  margin-bottom: 16rpx;
}

.edit-footer {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 32rpx;
  background-color: #fff;
  border-top: 1rpx solid #f0f0f0;
}
</style>

