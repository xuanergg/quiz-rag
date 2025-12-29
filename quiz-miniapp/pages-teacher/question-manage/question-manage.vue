<template>
  <view class="question-manage-page" :style="{ paddingTop: navBarHeight + 'px' }">
    <NavBar ref="navBarRef" title="试题管理" :show-back="true">
      <template #right>
        <u-icon name="plus" size="20" @click="goToAdd"></u-icon>
      </template>
    </NavBar>

    <view class="search-bar">
      <u-search v-model="keyword" placeholder="搜索试题" @search="handleSearch"></u-search>
    </view>

    <view class="filter-bar">
      <view class="filter-item" @click="showSubjectFilter = true">
        <text>{{ selectedSubject || '全部学科' }}</text>
        <u-icon name="arrow-down" size="14"></u-icon>
      </view>
      <view class="filter-item" @click="showTypeFilter = true">
        <text>{{ selectedType || '全部题型' }}</text>
        <u-icon name="arrow-down" size="14"></u-icon>
      </view>
    </view>

    <scroll-view scroll-y class="question-list">
      <view
        v-for="(item, index) in questionList"
        :key="index"
        class="question-item"
        @click="goToEdit(item)"
      >
        <view class="question-header">
          <text class="question-type">{{ item.typeText }}</text>
          <view class="question-actions">
            <u-icon name="edit-pen" size="16" @click.stop="goToEdit(item)"></u-icon>
            <u-icon name="trash" size="16" color="#ef4444" @click.stop="handleDelete(item)"></u-icon>
          </view>
        </view>
        <view class="question-content">
          <rich-text :nodes="item.content"></rich-text>
        </view>
        <view class="question-meta">
          <text class="meta-item">{{ item.subject }}</text>
          <text class="meta-item">{{ item.difficulty }}</text>
        </view>
      </view>
      <u-empty v-if="questionList.length === 0" text="暂无试题"></u-empty>
    </scroll-view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import NavBar from '@/components/NavBar/NavBar.vue'
import { useNavBarHeight } from '@/utils/useNavBarHeight'

const keyword = ref('')
const questionList = ref([])
const selectedSubject = ref('')
const selectedType = ref('')
const showSubjectFilter = ref(false)
const showTypeFilter = ref(false)
const navBarRef = ref(null)
const { navBarHeight, updateNavBarHeight } = useNavBarHeight(navBarRef)

onMounted(async () => {
  await updateNavBarHeight()
  loadQuestions()
})

const loadQuestions = async () => {
  // TODO: 加载试题列表
  questionList.value = []
}

const handleSearch = () => {
  loadQuestions()
}

const goToAdd = () => {
  uni.navigateTo({ url: '/pages-teacher/question-edit/question-edit' })
}

const goToEdit = (item) => {
  uni.navigateTo({ url: `/pages-teacher/question-edit/question-edit?id=${item.id}` })
}

const handleDelete = (item) => {
  uni.showModal({
    title: '确认删除',
    content: '确定要删除这道试题吗？',
    success: (res) => {
      if (res.confirm) {
        // TODO: 删除试题
        loadQuestions()
      }
    }
  })
}
</script>

<style lang="scss" scoped>
.question-manage-page {
  min-height: 100vh;
  background-color: #f6f7f8;
  display: flex;
  flex-direction: column;
}

.search-bar {
  padding: 24rpx 32rpx;
  background-color: #fff;
  flex-shrink: 0;
}

.filter-bar {
  display: flex;
  padding: 24rpx 32rpx;
  background-color: #fff;
  gap: 24rpx;
  flex-shrink: 0;
}

.filter-item {
  display: flex;
  align-items: center;
  gap: 8rpx;
  padding: 12rpx 24rpx;
  background-color: #f3f4f6;
  border-radius: 48rpx;
  font-size: 24rpx;
  color: #666;
}

.question-list {
  flex: 1;
  padding: 32rpx;
  overflow: hidden;
}

.question-item {
  background-color: #fff;
  border-radius: 24rpx;
  padding: 32rpx;
  margin-bottom: 24rpx;
}

.question-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16rpx;

  .question-type {
    padding: 8rpx 24rpx;
    background-color: rgba(19, 127, 236, 0.2);
    border-radius: 16rpx;
    font-size: 24rpx;
    color: #137fec;
  }

  .question-actions {
    display: flex;
    gap: 16rpx;
  }
}

.question-content {
  margin-bottom: 16rpx;
  font-size: 28rpx;
  color: #1a1a1a;
  line-height: 1.6;
}

.question-meta {
  display: flex;
  gap: 16rpx;

  .meta-item {
    padding: 8rpx 16rpx;
    background-color: #f3f4f6;
    border-radius: 16rpx;
    font-size: 24rpx;
    color: #666;
  }
}
</style>

