<template>
  <u-popup
    v-model="show"
    mode="bottom"
    :border-radius="20"
    :closeable="false"
    :safe-area-inset-bottom="true"
    @close="handleClose"
  >
    <view class="filter-modal">
      <view class="filter-header">
        <view class="filter-header-left" @click="handleCancel">
          <text>取消</text>
        </view>
        <view class="filter-header-title">
          <text>{{ title }}</text>
        </view>
        <view class="filter-header-right" @click="handleConfirm">
          <text>确定</text>
        </view>
      </view>
      
      <view class="filter-content">
        <view class="filter-sidebar" v-if="showSidebar">
          <view
            v-for="(item, index) in sidebarList"
            :key="index"
            class="filter-sidebar-item"
            :class="{ active: currentSidebarIndex === index }"
            @click="handleSidebarClick(index, item)"
          >
            <text>{{ item.label }}</text>
            <u-icon v-if="currentSidebarIndex === index" name="arrow-right" size="16" color="#137fec"></u-icon>
          </view>
        </view>
        
        <view class="filter-main">
          <view class="filter-options">
            <view
              v-for="(item, index) in mainList"
              :key="index"
              class="filter-option-item"
              @click="handleOptionClick(item, index)"
            >
              <u-checkbox
                v-model="item.checked"
                :name="item.value"
                shape="circle"
                active-color="#137fec"
              ></u-checkbox>
              <text class="filter-option-label">{{ item.label }}</text>
            </view>
          </view>
        </view>
      </view>
    </view>
  </u-popup>
</template>

<script setup>
import { ref, watch, computed } from 'vue'

const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false
  },
  title: {
    type: String,
    default: '选择筛选条件'
  },
  options: {
    type: Array,
    default: () => []
  },
  showSidebar: {
    type: Boolean,
    default: true
  },
  multiple: {
    type: Boolean,
    default: true
  }
})

const emit = defineEmits(['update:modelValue', 'confirm', 'cancel'])

const show = ref(props.modelValue)
const currentSidebarIndex = ref(0)
const sidebarList = ref([])
const mainList = ref([])

watch(() => props.modelValue, (val) => {
  show.value = val
  if (val) {
    initData()
  }
})

watch(() => props.options, () => {
  if (show.value) {
    initData()
  }
}, { deep: true })

const initData = () => {
  if (props.showSidebar && props.options.length > 0) {
    // 有侧边栏的情况
    sidebarList.value = props.options.map((item, index) => ({
      ...item,
      index
    }))
    updateMainList(0)
  } else {
    // 无侧边栏的情况
    mainList.value = props.options.map(item => ({
      ...item,
      checked: item.checked || false
    }))
  }
}

const updateMainList = (index) => {
  currentSidebarIndex.value = index
  const currentItem = sidebarList.value[index]
  if (currentItem && currentItem.children) {
    mainList.value = currentItem.children.map(item => ({
      ...item,
      checked: item.checked || false
    }))
  }
}

const handleSidebarClick = (index, item) => {
  updateMainList(index)
}

const handleOptionClick = (item, index) => {
  if (!props.multiple) {
    // 单选模式，先清除其他选中
    mainList.value.forEach(opt => {
      opt.checked = false
    })
  }
  item.checked = !item.checked
}

const handleConfirm = () => {
  let selected = []
  if (props.showSidebar) {
    // 有侧边栏，收集所有选中的项
    props.options.forEach(category => {
      if (category.children) {
        category.children.forEach(item => {
          if (item.checked) {
            selected.push(item)
          }
        })
      }
    })
  } else {
    // 无侧边栏
    selected = mainList.value.filter(item => item.checked)
  }
  
  emit('confirm', selected)
  handleClose()
}

const handleCancel = () => {
  emit('cancel')
  handleClose()
}

const handleClose = () => {
  show.value = false
  emit('update:modelValue', false)
}
</script>

<style lang="scss" scoped>
.filter-modal {
  background-color: #f6f7f8;
  max-height: 70vh;
  display: flex;
  flex-direction: column;
}

.filter-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 112rpx;
  padding: 0 32rpx;
  border-bottom: 1px solid #e2e8f0;
  background-color: #fff;
  
  &-left, &-right {
    width: 112rpx;
    font-size: 28rpx;
    color: #64748b;
  }
  
  &-right {
    text-align: right;
    color: #137fec;
    font-weight: 500;
  }
  
  &-title {
    flex: 1;
    text-align: center;
    font-size: 32rpx;
    font-weight: 600;
    color: #1e293b;
  }
}

.filter-content {
  flex: 1;
  display: flex;
  overflow: hidden;
}

.filter-sidebar {
  width: 40%;
  background-color: #f1f5f9;
  overflow-y: auto;
  
  &-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    height: 96rpx;
    padding: 0 32rpx;
    font-size: 28rpx;
    color: #64748b;
    background-color: transparent;
    
    &.active {
      background-color: rgba(19, 127, 236, 0.1);
      color: #137fec;
      font-weight: 500;
    }
  }
}

.filter-main {
  flex: 1;
  background-color: #fff;
  overflow-y: auto;
}

.filter-options {
  padding: 32rpx;
}

.filter-option-item {
  display: flex;
  align-items: center;
  padding: 24rpx 0;
  
  .filter-option-label {
    margin-left: 24rpx;
    font-size: 28rpx;
    color: #1e293b;
  }
}
</style>

