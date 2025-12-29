<template>
  <view class="teacher-manage-page">
    <NavBar title="教师管理" :show-back="true">
      <template #right>
        <u-icon name="plus" size="20" @click="goToAdd"></u-icon>
      </template>
    </NavBar>
    
    <view class="search-bar">
      <u-search v-model="keyword" placeholder="搜索教师" @search="handleSearch"></u-search>
    </view>

    <scroll-view scroll-y class="teacher-list">
      <view
        v-for="(item, index) in teacherList"
        :key="index"
        class="teacher-item"
        @click="goToEdit(item)"
      >
        <image class="avatar" :src="item.avatar || '/static/images/default-avatar.png'" mode="aspectFill"></image>
        <view class="teacher-info">
          <text class="teacher-name">{{ item.name }}</text>
          <text class="teacher-phone">{{ item.phone }}</text>
        </view>
        <u-icon name="arrow-right" size="16"></u-icon>
      </view>
      <u-empty v-if="teacherList.length === 0" text="暂无教师"></u-empty>
    </scroll-view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import NavBar from '@/components/NavBar/NavBar.vue'

const keyword = ref('')
const teacherList = ref([])

onMounted(() => {
  loadTeachers()
})

const loadTeachers = async () => {
  // TODO: 加载教师列表
  teacherList.value = []
}

const handleSearch = () => {
  loadTeachers()
}

const goToAdd = () => {
  uni.navigateTo({ url: '/pages-admin/teacher-edit/teacher-edit' })
}

const goToEdit = (item) => {
  uni.navigateTo({ url: `/pages-admin/teacher-edit/teacher-edit?id=${item.id}` })
}
</script>

<style lang="scss" scoped>
.teacher-manage-page {
  min-height: 100vh;
  background-color: #f6f7f8;
}

.search-bar {
  padding: 24rpx 32rpx;
  background-color: #fff;
}

.teacher-list {
  height: calc(100vh - 200rpx);
  padding: 32rpx;
}

.teacher-item {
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

.teacher-info {
  flex: 1;

  .teacher-name {
    display: block;
    font-size: 32rpx;
    font-weight: 500;
    color: #1a1a1a;
    margin-bottom: 8rpx;
  }

  .teacher-phone {
    display: block;
    font-size: 24rpx;
    color: #999;
  }
}
</style>

