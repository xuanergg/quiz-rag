<script setup>
import { onLaunch, onShow, onHide } from '@dcloudio/uni-app'

onLaunch(() => {
  console.log('App Launch')
})

onShow(() => {
  console.log('App Show')
})

onHide(() => {
  console.log('App Hide')
})
</script>

<style lang="scss">
@import 'uview-plus/index.scss';

page {
  background-color: #f6f7f8;
}

/* 全局主色调 */
$primary-color: #137fec;
$bg-light: #f6f7f8;

/* 通用样式 */
.primary-color {
  color: $primary-color;
}

.bg-primary {
  background-color: $primary-color;
}

/* 通用间距 */
.p-32 {
  padding: 32rpx;
}

.px-32 {
  padding-left: 32rpx;
  padding-right: 32rpx;
}

.py-32 {
  padding-top: 32rpx;
  padding-bottom: 32rpx;
}

.mt-32 {
  margin-top: 32rpx;
}

.mb-32 {
  margin-bottom: 32rpx;
}

/* 通用圆角 */
.rounded-16 {
  border-radius: 16rpx;
}

.rounded-24 {
  border-radius: 24rpx;
}

.rounded-full {
  border-radius: 9999rpx;
}

/* 通用阴影 */
.shadow-sm {
  box-shadow: 0 4rpx 16rpx rgba(0, 0, 0, 0.05);
}

.shadow-md {
  box-shadow: 0 8rpx 24rpx rgba(0, 0, 0, 0.1);
}
</style>
