<template>
  <view class="question-card">
    <view class="question-header">
      <view class="question-type" :class="`type-${question.type}`">
        {{ getTypeText(question.type) }}
      </view>
      <view class="question-number" v-if="showNumber">
        第 {{ index + 1 }} 题
      </view>
    </view>
    
    <view class="question-content">
      <text class="question-text">{{ question.content }}</text>
      <image 
        v-if="question.image" 
        :src="question.image" 
        mode="widthFix"
        class="question-image"
      />
    </view>
    
    <!-- 单选题 -->
    <view v-if="question.type === 'single'" class="options">
      <view 
        v-for="(option, idx) in question.options" 
        :key="idx"
        class="option-item"
        :class="{ 'selected': selectedAnswer === option.value }"
        @click="handleSelect(option.value)"
      >
        <view class="option-label">{{ option.label }}</view>
        <text class="option-text">{{ option.text }}</text>
      </view>
    </view>
    
    <!-- 多选题 -->
    <view v-if="question.type === 'multiple'" class="options">
      <view 
        v-for="(option, idx) in question.options" 
        :key="idx"
        class="option-item"
        :class="{ 'selected': Array.isArray(selectedAnswer) && selectedAnswer.includes(option.value) }"
        @click="handleSelect(option.value)"
      >
        <view class="option-label">{{ option.label }}</view>
        <text class="option-text">{{ option.text }}</text>
      </view>
    </view>
    
    <!-- 填空题 -->
    <view v-if="question.type === 'fill'" class="fill-blank">
      <u-input
        v-model="fillAnswer"
        type="textarea"
        :placeholder="question.placeholder || '请输入答案'"
        :maxlength="question.maxLength"
        @input="handleFillInput"
      />
    </view>
    
    <!-- 简答题 -->
    <view v-if="question.type === 'essay'" class="essay-answer">
      <u-input
        v-model="essayAnswer"
        type="textarea"
        :placeholder="question.placeholder || '请输入答案'"
        :maxlength="question.maxLength || 1000"
        :height="200"
        @input="handleEssayInput"
      />
    </view>
    
    <!-- 显示答案（查看模式） -->
    <view v-if="showAnswer && question.answer" class="answer-section">
      <view class="answer-label">正确答案：</view>
      <text class="answer-text">{{ formatAnswer(question.answer) }}</text>
    </view>
    
    <!-- 显示解析 -->
    <view v-if="showAnalysis && question.analysis" class="analysis-section">
      <view class="analysis-label">解析：</view>
      <text class="analysis-text">{{ question.analysis }}</text>
    </view>
  </view>
</template>

<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  question: {
    type: Object,
    required: true
  },
  index: {
    type: Number,
    default: 0
  },
  showNumber: {
    type: Boolean,
    default: true
  },
  showAnswer: {
    type: Boolean,
    default: false
  },
  showAnalysis: {
    type: Boolean,
    default: false
  },
  modelValue: {
    type: [String, Array],
    default: null
  }
})

const emit = defineEmits(['update:modelValue', 'change'])

const selectedAnswer = ref(props.modelValue)
const fillAnswer = ref('')
const essayAnswer = ref('')

watch(() => props.modelValue, (val) => {
  selectedAnswer.value = val
  if (props.question.type === 'fill') {
    fillAnswer.value = val || ''
  } else if (props.question.type === 'essay') {
    essayAnswer.value = val || ''
  }
}, { immediate: true })

const getTypeText = (type) => {
  const typeMap = {
    single: '单选题',
    multiple: '多选题',
    fill: '填空题',
    essay: '简答题',
    calculation: '计算题'
  }
  return typeMap[type] || '题目'
}

const handleSelect = (value) => {
  if (props.question.type === 'single') {
    selectedAnswer.value = value
    emit('update:modelValue', value)
    emit('change', value)
  } else if (props.question.type === 'multiple') {
    if (!Array.isArray(selectedAnswer.value)) {
      selectedAnswer.value = []
    }
    const index = selectedAnswer.value.indexOf(value)
    if (index > -1) {
      selectedAnswer.value.splice(index, 1)
    } else {
      selectedAnswer.value.push(value)
    }
    emit('update:modelValue', [...selectedAnswer.value])
    emit('change', [...selectedAnswer.value])
  }
}

const handleFillInput = (value) => {
  emit('update:modelValue', value)
  emit('change', value)
}

const handleEssayInput = (value) => {
  emit('update:modelValue', value)
  emit('change', value)
}

const formatAnswer = (answer) => {
  if (Array.isArray(answer)) {
    return answer.join('、')
  }
  return answer
}
</script>

<style lang="scss" scoped>
.question-card {
  background: #fff;
  border-radius: 16rpx;
  padding: 32rpx;
  margin-bottom: 24rpx;
}

.question-header {
  display: flex;
  align-items: center;
  gap: 16rpx;
  margin-bottom: 24rpx;
}

.question-type {
  padding: 8rpx 16rpx;
  border-radius: 8rpx;
  font-size: 24rpx;
  font-weight: 500;
  
  &.type-single {
    background: rgba(19, 127, 236, 0.1);
    color: #137fec;
  }
  
  &.type-multiple {
    background: rgba(19, 127, 236, 0.1);
    color: #137fec;
  }
  
  &.type-fill {
    background: rgba(255, 152, 0, 0.1);
    color: #ff9800;
  }
  
  &.type-essay {
    background: rgba(156, 39, 176, 0.1);
    color: #9c27b0;
  }
}

.question-number {
  font-size: 24rpx;
  color: #999;
}

.question-content {
  margin-bottom: 32rpx;
}

.question-text {
  font-size: 32rpx;
  line-height: 1.6;
  color: #333;
}

.question-image {
  width: 100%;
  margin-top: 16rpx;
  border-radius: 8rpx;
}

.options {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.option-item {
  display: flex;
  align-items: center;
  padding: 24rpx;
  border: 2rpx solid #e0e0e0;
  border-radius: 16rpx;
  background: #fff;
  transition: all 0.3s;
  
  &.selected {
    border-color: #137fec;
    background: rgba(19, 127, 236, 0.1);
  }
}

.option-label {
  width: 48rpx;
  height: 48rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  background: #f5f5f5;
  color: #666;
  font-size: 24rpx;
  margin-right: 16rpx;
}

.option-item.selected .option-label {
  background: #137fec;
  color: #fff;
}

.option-text {
  flex: 1;
  font-size: 28rpx;
  color: #333;
}

.fill-blank,
.essay-answer {
  margin-top: 16rpx;
}

.answer-section,
.analysis-section {
  margin-top: 32rpx;
  padding: 24rpx;
  background: #f5f5f5;
  border-radius: 8rpx;
}

.answer-label,
.analysis-label {
  font-size: 28rpx;
  font-weight: 600;
  color: #333;
  margin-bottom: 8rpx;
}

.answer-text,
.analysis-text {
  font-size: 28rpx;
  line-height: 1.6;
  color: #666;
}
</style>

