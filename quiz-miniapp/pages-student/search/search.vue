<template>
  <view class="search-page">
    <NavBar title="搜题" :show-back="true"></NavBar>
    
    <view class="search-section">
      <view class="search-tabs">
        <view
          v-for="(tab, index) in tabs"
          :key="index"
          class="tab-item"
          :class="{ active: currentTab === tab.value }"
          @click="switchTab(tab.value)"
        >
          <text>{{ tab.label }}</text>
        </view>
      </view>

      <view v-if="currentTab === 'text'" class="text-search">
        <u-search
          v-model="keyword"
          placeholder="输入题目关键词"
          :show-action="true"
          @search="handleTextSearch"
        ></u-search>
      </view>

      <view v-else class="image-search">
        <view class="camera-btn" @click="takePhoto">
          <u-icon name="camera" size="48" color="#137fec"></u-icon>
          <text>拍照搜题</text>
        </view>
        <view v-if="imageUrl" class="preview-image">
          <image :src="imageUrl" mode="aspectFit"></image>
          <view class="remove-btn" @click="removeImage">
            <u-icon name="close" size="20" color="#fff"></u-icon>
          </view>
        </view>
      </view>
    </view>

    <scroll-view scroll-y class="result-list" v-if="searchResults.length > 0">
      <view
        v-for="(item, index) in searchResults"
        :key="index"
        class="result-item"
        @click="goToQuestion(item)"
      >
        <view class="result-content">
          <rich-text :nodes="item.content"></rich-text>
        </view>
        <view class="result-meta">
          <text class="result-subject">{{ item.subject }}</text>
          <text class="result-type">{{ item.type }}</text>
        </view>
      </view>
    </scroll-view>

    <u-empty v-if="!loading && searchResults.length === 0 && hasSearched" text="未找到相关题目"></u-empty>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import NavBar from '@/components/NavBar/NavBar.vue'
import { searchQuestion } from '@/api/student'

const currentTab = ref('text')
const keyword = ref('')
const imageUrl = ref('')
const searchResults = ref([])
const loading = ref(false)
const hasSearched = ref(false)

const tabs = [
  { label: '文字搜索', value: 'text' },
  { label: '拍照搜题', value: 'image' }
]

const switchTab = (value) => {
  currentTab.value = value
  searchResults.value = []
  hasSearched.value = false
}

const handleTextSearch = async () => {
  if (!keyword.value.trim()) {
    uni.showToast({ title: '请输入搜索关键词', icon: 'none' })
    return
  }
  
  loading.value = true
  hasSearched.value = true
  
  try {
    const res = await searchQuestion(keyword.value)
    searchResults.value = res.list || []
  } catch (error) {
    uni.showToast({ title: error.message || '搜索失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

const takePhoto = () => {
  uni.chooseImage({
    count: 1,
    sourceType: ['camera'],
    success: (res) => {
      imageUrl.value = res.tempFilePaths[0]
      handleImageSearch(res.tempFilePaths[0])
    }
  })
}

const handleImageSearch = async (imagePath) => {
  // 上传图片并搜索
  loading.value = true
  hasSearched.value = true
  
  try {
    // TODO: 上传图片到服务器
    const res = await searchQuestion('', imagePath)
    searchResults.value = res.list || []
  } catch (error) {
    uni.showToast({ title: error.message || '搜索失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

const removeImage = () => {
  imageUrl.value = ''
  searchResults.value = []
  hasSearched.value = false
}

const goToQuestion = (item) => {
  // 跳转到题目详情
  console.log('查看题目:', item)
}
</script>

<style lang="scss" scoped>
.search-page {
  min-height: 100vh;
  background-color: #f6f7f8;
}

.search-section {
  background-color: #fff;
  padding: 32rpx;
}

.search-tabs {
  display: flex;
  gap: 24rpx;
  margin-bottom: 32rpx;
}

.tab-item {
  padding: 16rpx 32rpx;
  background-color: #f3f4f6;
  border-radius: 48rpx;
  font-size: 28rpx;
  color: #666;

  &.active {
    background-color: #137fec;
    color: #fff;
  }
}

.camera-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 400rpx;
  background-color: #f3f4f6;
  border-radius: 24rpx;
  gap: 16rpx;

  text {
    font-size: 28rpx;
    color: #666;
  }
}

.preview-image {
  position: relative;
  margin-top: 32rpx;
  border-radius: 24rpx;
  overflow: hidden;

  image {
    width: 100%;
    max-height: 600rpx;
  }

  .remove-btn {
    position: absolute;
    top: 16rpx;
    right: 16rpx;
    width: 48rpx;
    height: 48rpx;
    background-color: rgba(0, 0, 0, 0.5);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
  }
}

.result-list {
  height: calc(100vh - 400rpx);
  padding: 32rpx;
}

.result-item {
  background-color: #fff;
  border-radius: 24rpx;
  padding: 32rpx;
  margin-bottom: 24rpx;
  box-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.05);
}

.result-content {
  margin-bottom: 16rpx;
  font-size: 28rpx;
  color: #1a1a1a;
  line-height: 1.6;
}

.result-meta {
  display: flex;
  gap: 16rpx;

  text {
    padding: 8rpx 16rpx;
    background-color: #f3f4f6;
    border-radius: 16rpx;
    font-size: 24rpx;
    color: #666;
  }
}
</style>

