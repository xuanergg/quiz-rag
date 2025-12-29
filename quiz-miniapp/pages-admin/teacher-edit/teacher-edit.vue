<template>
  <view class="teacher-edit-page">
    <NavBar :title="isEdit ? '编辑教师' : '新增教师'" :show-back="true"></NavBar>
    
    <scroll-view scroll-y class="edit-content">
      <view class="form-section">
        <text class="section-title">姓名</text>
        <u-input v-model="form.name" placeholder="请输入姓名"></u-input>
      </view>

      <view class="form-section">
        <text class="section-title">手机号</text>
        <u-input v-model="form.phone" placeholder="请输入手机号" type="number"></u-input>
      </view>

      <view class="form-section">
        <text class="section-title">任教信息</text>
        <u-input v-model="form.teachingInfo" placeholder="请输入任教信息"></u-input>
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
const teacherId = ref('')
const form = ref({
  name: '',
  phone: '',
  teachingInfo: ''
})

onLoad((options) => {
  if (options.id) {
    isEdit.value = true
    teacherId.value = options.id
    loadTeacher()
  }
})

const loadTeacher = async () => {
  // TODO: 加载教师数据
}

const handleSave = async () => {
  if (!form.value.name || !form.value.phone) {
    uni.showToast({ title: '请填写完整信息', icon: 'none' })
    return
  }
  
  try {
    // TODO: 保存教师信息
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
.teacher-edit-page {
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

