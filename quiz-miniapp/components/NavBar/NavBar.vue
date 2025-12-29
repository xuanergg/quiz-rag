<template>
  <view class="navbar" :style="{ paddingTop: statusBarHeight + 'px' }">
    <view class="navbar-content">
      <!-- 左侧 -->
      <view class="navbar-left" @click="handleBack" v-if="showBack">
        <u-icon name="arrow-left" size="20" color="#333"></u-icon>
      </view>
      <view class="navbar-left" v-else-if="leftSlot">
        <slot name="left"></slot>
      </view>
      
      <!-- 中间标题 -->
      <view class="navbar-center">
        <slot name="center">
          <text class="navbar-title">{{ title }}</text>
        </slot>
      </view>
      
      <!-- 右侧 -->
      <view class="navbar-right">
        <slot name="right"></slot>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const props = defineProps({
  title: {
    type: String,
    default: ''
  },
  showBack: {
    type: Boolean,
    default: true
  },
  leftSlot: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['back'])

const statusBarHeight = ref(0)

// 导航栏内容高度 (44px)
const navBarContentHeight = 44

// 导航栏总高度（状态栏高度 + 导航栏内容高度）
const navBarTotalHeight = computed(() => {
  return statusBarHeight.value + navBarContentHeight
})

// 暴露给父组件使用
defineExpose({
  navBarTotalHeight
})

onMounted(() => {
  // 获取状态栏高度
  const systemInfo = uni.getSystemInfoSync()
  statusBarHeight.value = systemInfo.statusBarHeight || 0
})

const handleBack = () => {
  emit('back')
  uni.navigateBack()
}
</script>

<style lang="scss" scoped>
.navbar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 999;
  background-color: #fff;
  border-bottom: 1px solid #f0f0f0;
}

.navbar-content {
  display: flex;
  align-items: center;
  height: 44px;
  padding: 0 16px;
}

.navbar-left {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.navbar-center {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}

.navbar-title {
  font-size: 18px;
  font-weight: 600;
  color: #333;
}

.navbar-right {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>

