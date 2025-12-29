<template>
  <view class="student-manage-page">
    <NavBar title="学生管理" :show-back="true"></NavBar>
    
    <view class="search-bar">
      <u-search v-model="keyword" placeholder="搜索学生" @search="handleSearch"></u-search>
    </view>

    <scroll-view scroll-y class="student-list">
      <view
        v-for="(item, index) in studentList"
        :key="index"
        class="student-item"
        @click="goToDetail(item)"
      >
        <image class="avatar" :src="item.avatar || '/static/images/default-avatar.png'" mode="aspectFill"></image>
        <view class="student-info">
          <text class="student-name">{{ item.name }}</text>
          <text class="student-id">学号：{{ item.studentId }}</text>
        </view>
        <u-icon name="arrow-right" size="16"></u-icon>
      </view>
      <u-empty v-if="studentList.length === 0" text="暂无学生"></u-empty>
    </scroll-view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import NavBar from '@/components/NavBar/NavBar.vue'

const keyword = ref('')
const studentList = ref([])

onMounted(() => {
  loadStudents()
})

const loadStudents = async () => {
  // TODO: 加载学生列表
  studentList.value = []
}

const handleSearch = () => {
  loadStudents()
}

const goToDetail = (item) => {
  // 跳转到学生详情
  console.log('查看学生详情:', item)
}
</script>

<style lang="scss" scoped>
.student-manage-page {
  min-height: 100vh;
  background-color: #f6f7f8;
}

.search-bar {
  padding: 24rpx 32rpx;
  background-color: #fff;
}

.student-list {
  height: calc(100vh - 200rpx);
  padding: 32rpx;
}

.student-item {
  display: flex;
  align-items: center;
  background-color: #fff;
  border-radius: 24rpx;
  padding: 32rpx;
  margin-bottom: 24rpx;
  gap: 24rpx;
}

.avatar {
  width: 96rpx;
  height: 96rpx;
  border-radius: 50%;
}

.student-info {
  flex: 1;

  .student-name {
    display: block;
    font-size: 32rpx;
    font-weight: 500;
    color: #1a1a1a;
    margin-bottom: 8rpx;
  }

  .student-id {
    display: block;
    font-size: 24rpx;
    color: #999;
  }
}
</style>

