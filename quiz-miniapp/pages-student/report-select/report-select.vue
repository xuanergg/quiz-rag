<template>
  <view class="report-select-page">
    <NavBar title="成绩报告" :show-back="true"></NavBar>
    
    <view class="filter-bar">
      <view class="filter-item" @click="showTypeFilter = true">
        <text>{{ selectedType || '全部类型' }}</text>
        <u-icon name="arrow-down" size="14"></u-icon>
      </view>
      <view class="filter-item" @click="showTimeFilter = true">
        <text>{{ selectedTime || '全部时间' }}</text>
        <u-icon name="arrow-down" size="14"></u-icon>
      </view>
    </view>

    <scroll-view scroll-y class="report-list">
      <view
        v-for="(report, index) in reportList"
        :key="index"
        class="report-item"
        @click="goToReport(report)"
      >
        <view class="report-info">
          <text class="report-name">{{ report.name }}</text>
          <text class="report-time">{{ formatDate(report.time, 'YYYY-MM-DD HH:mm') }}</text>
        </view>
        <view class="report-score" :class="report.score >= 60 ? 'pass' : 'fail'">
          <text>{{ report.score }}分</text>
        </view>
      </view>
      <u-empty v-if="reportList.length === 0" text="暂无成绩报告"></u-empty>
    </scroll-view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import NavBar from '@/components/NavBar/NavBar.vue'
import { getReportList } from '@/api/student'
import { formatDate } from '@/utils/format'

const reportList = ref([])
const selectedType = ref('')
const selectedTime = ref('')
const showTypeFilter = ref(false)
const showTimeFilter = ref(false)

onMounted(() => {
  loadReports()
})

const loadReports = async () => {
  try {
    const res = await getReportList({
      type: selectedType.value,
      time: selectedTime.value
    })
    reportList.value = res.list || []
  } catch (error) {
    uni.showToast({ title: error.message || '加载失败', icon: 'none' })
  }
}

const goToReport = (report) => {
  uni.navigateTo({
    url: `/pages-student/report-select/report-detail?id=${report.id}`
  })
}
</script>

<style lang="scss" scoped>
.report-select-page {
  min-height: 100vh;
  background-color: #f6f7f8;
}

.filter-bar {
  display: flex;
  padding: 24rpx 32rpx;
  background-color: #fff;
  gap: 24rpx;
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

.report-list {
  height: calc(100vh - 200rpx);
  padding: 32rpx;
}

.report-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background-color: #fff;
  border-radius: 24rpx;
  padding: 32rpx;
  margin-bottom: 24rpx;
}

.report-info {
  flex: 1;

  .report-name {
    display: block;
    font-size: 32rpx;
    font-weight: 500;
    color: #1a1a1a;
    margin-bottom: 8rpx;
  }

  .report-time {
    display: block;
    font-size: 24rpx;
    color: #999;
  }
}

.report-score {
  padding: 16rpx 32rpx;
  border-radius: 48rpx;
  font-size: 32rpx;
  font-weight: bold;

  &.pass {
    background-color: rgba(34, 197, 94, 0.1);
    color: #22c55e;
  }

  &.fail {
    background-color: rgba(239, 68, 68, 0.1);
    color: #ef4444;
  }
}
</style>

