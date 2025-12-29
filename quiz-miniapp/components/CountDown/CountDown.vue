<template>
  <view class="countdown">
    <text class="countdown-text" :class="{ warning: isWarning }">{{ displayTime }}</text>
  </view>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'

const props = defineProps({
  // 倒计时总秒数
  seconds: {
    type: Number,
    default: 0,
    required: true
  },
  // 是否自动开始
  autoStart: {
    type: Boolean,
    default: true
  },
  // 警告阈值（秒），低于此值显示警告样式
  warningThreshold: {
    type: Number,
    default: 300 // 5分钟
  }
})

const emit = defineEmits(['finish', 'tick'])

const currentSeconds = ref(props.seconds)
const timer = ref(null)
const isRunning = ref(props.autoStart)

const displayTime = computed(() => {
  const hours = Math.floor(currentSeconds.value / 3600)
  const minutes = Math.floor((currentSeconds.value % 3600) / 60)
  const seconds = currentSeconds.value % 60
  
  if (hours > 0) {
    return `${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`
  } else {
    return `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`
  }
})

const isWarning = computed(() => {
  return currentSeconds.value > 0 && currentSeconds.value <= props.warningThreshold
})

const start = () => {
  if (isRunning.value || currentSeconds.value <= 0) return
  
  isRunning.value = true
  timer.value = setInterval(() => {
    if (currentSeconds.value > 0) {
      currentSeconds.value--
      emit('tick', currentSeconds.value)
      
      if (currentSeconds.value === 0) {
        stop()
        emit('finish')
      }
    } else {
      stop()
      emit('finish')
    }
  }, 1000)
}

const stop = () => {
  if (timer.value) {
    clearInterval(timer.value)
    timer.value = null
  }
  isRunning.value = false
}

const reset = (seconds = props.seconds) => {
  stop()
  currentSeconds.value = seconds
  if (props.autoStart) {
    start()
  }
}

const pause = () => {
  stop()
}

const resume = () => {
  if (currentSeconds.value > 0) {
    start()
  }
}

onMounted(() => {
  if (props.autoStart && currentSeconds.value > 0) {
    start()
  }
})

onUnmounted(() => {
  stop()
})

defineExpose({
  start,
  stop,
  reset,
  pause,
  resume,
  currentSeconds: computed(() => currentSeconds.value)
})
</script>

<style lang="scss" scoped>
.countdown {
  display: inline-flex;
  align-items: center;
  
  &-text {
    font-size: 32rpx;
    font-weight: 500;
    color: #137fec;
    font-variant-numeric: tabular-nums;
    
    &.warning {
      color: #ef4444;
      animation: pulse 1s ease-in-out infinite;
    }
  }
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.7;
  }
}
</style>

