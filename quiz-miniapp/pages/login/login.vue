<template>
  <view class="login-page">
    <view class="header" :style="{ paddingTop: statusBarHeight + 'px' }">
      <view class="logo">
        <u-icon name="star-fill" size="64" color="#137fec" />
      </view>
      <text class="title">智慧教学平台</text>
      <text class="subtitle">开启你的学习之旅</text>
    </view>

    <view class="form">
      <view class="input-group">
        <text class="label">手机号</text>
        <view class="input-wrapper">
          <text class="prefix">+86</text>
          <input
            v-model="phone"
            type="number"
            placeholder="请输入手机号"
            class="input"
          />
        </view>
      </view>

      <view class="input-group">
        <text class="label">验证码</text>
        <view class="input-wrapper">
          <input
            v-model="code"
            type="number"
            placeholder="请输入验证码"
            class="input"
          />
          <text class="code-btn" @click="sendCode">{{ codeText }}</text>
        </view>
      </view>

      <button class="login-btn" @click="handleLogin">登录 / 注册</button>

      <view class="divider">
        <view class="line"></view>
        <text>或</text>
        <view class="line"></view>
      </view>

      <button class="wechat-btn" @click="handleWechatLogin">
        <u-icon name="weixin" size="24" color="#07C160" />
        微信一键登录
      </button>
    </view>

    <view class="footer">
      <text>登录/注册即代表您已同意</text>
      <text class="link">《用户协议》</text>
      <text>和</text>
      <text class="link">《隐私政策》</text>
    </view>
  </view>
</template>

<script setup>
import { ref, onUnmounted } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { useUserStore } from '@/store/user'
import { sendCode as apiSendCode, loginByPhone, loginByWechat } from '@/api/auth'
import { validatePhone, validateCode } from '@/utils/validate'

const userStore = useUserStore()
const statusBarHeight = ref(0)
const phone = ref('')
const code = ref('')
const codeText = ref('获取验证码')
const countdown = ref(60)
const role = ref('student') // 默认学生角色
let timer = null

onLoad((options) => {
  const systemInfo = uni.getSystemInfoSync()
  statusBarHeight.value = systemInfo.statusBarHeight || 0
  if (options.role) {
    role.value = options.role
  }
})

onUnmounted(() => {
  if (timer) {
    clearInterval(timer)
  }
})

const sendCode = async () => {
  if (!validatePhone(phone.value)) {
    uni.showToast({ title: '请输入正确的手机号', icon: 'none' })
    return
  }

  if (countdown.value < 60) return

  try {
    await apiSendCode(phone.value)
    uni.showToast({ title: '验证码已发送', icon: 'success' })
    
  countdown.value = 60
    codeText.value = `${countdown.value}s`
  timer = setInterval(() => {
    countdown.value--
    if (countdown.value <= 0) {
      clearInterval(timer)
      codeText.value = '获取验证码'
      countdown.value = 60
    } else {
      codeText.value = `${countdown.value}s`
    }
  }, 1000)
  } catch (error) {
    uni.showToast({ title: error.message || '发送失败', icon: 'none' })
  }
}

const handleLogin = async () => {
  if (!validatePhone(phone.value)) {
    uni.showToast({ title: '请输入正确的手机号', icon: 'none' })
    return
  }

  if (!validateCode(code.value)) {
    uni.showToast({ title: '请输入6位验证码', icon: 'none' })
    return
  }

  try {
    await userStore.loginByPhone(phone.value, code.value, role.value)
  uni.showToast({ title: '登录成功', icon: 'success' })
    
  setTimeout(() => {
      // 根据角色跳转
      if (role.value === 'student') {
    uni.reLaunch({ url: '/pages-student/home/home' })
      } else if (role.value === 'teacher') {
        uni.reLaunch({ url: '/pages-teacher/home/home' })
      } else if (role.value === 'admin') {
        uni.reLaunch({ url: '/pages-admin/home/home' })
      }
  }, 1500)
  } catch (error) {
    uni.showToast({ title: error.message || '登录失败', icon: 'none' })
  }
}

const handleWechatLogin = async () => {
  try {
    // 获取微信登录码
    const loginRes = await new Promise((resolve, reject) => {
      uni.login({
        provider: 'weixin',
        success: resolve,
        fail: reject
      })
    })

    if (loginRes.code) {
      await userStore.loginByWechat(loginRes.code, role.value)
      uni.showToast({ title: '登录成功', icon: 'success' })
      
      setTimeout(() => {
        if (role.value === 'student') {
          uni.reLaunch({ url: '/pages-student/home/home' })
        } else if (role.value === 'teacher') {
          uni.reLaunch({ url: '/pages-teacher/home/home' })
        } else if (role.value === 'admin') {
          uni.reLaunch({ url: '/pages-admin/home/home' })
        }
      }, 1500)
    }
  } catch (error) {
    uni.showToast({ title: error.message || '微信登录失败', icon: 'none' })
  }
}
</script>

<style lang="scss" scoped>
.login-page {
  min-height: 100vh;
  background-color: #f6f7f8;
  display: flex;
  flex-direction: column;
}

.header {
  padding: 96rpx 48rpx 48rpx;
  text-align: center;

  .logo {
    width: 128rpx;
    height: 128rpx;
    background-color: rgba(19, 127, 236, 0.1);
    border-radius: 32rpx;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto 32rpx;
  }

  .title {
    display: block;
    font-size: 48rpx;
    font-weight: bold;
    color: #1a1a1a;
    margin-bottom: 16rpx;
  }

  .subtitle {
    display: block;
    font-size: 28rpx;
    color: #999;
  }
}

.form {
  padding: 0 48rpx;
  margin-top: 64rpx;

  .input-group {
    margin-bottom: 32rpx;

    .label {
      display: block;
      font-size: 28rpx;
      color: #333;
      margin-bottom: 16rpx;
    }

    .input-wrapper {
      display: flex;
      align-items: center;
      background-color: #fff;
      border-radius: 16rpx;
      overflow: hidden;
      height: 96rpx;

      .prefix {
        padding: 0 32rpx;
        color: #666;
        border-right: 1rpx solid #e5e5e5;
      }

      .input {
        flex: 1;
        padding: 0 24rpx;
        font-size: 28rpx;
      }

      .code-btn {
        padding: 0 32rpx;
        color: #137fec;
        font-size: 26rpx;
        border-left: 1rpx solid #e5e5e5;
      }
    }
  }

  .login-btn {
    width: 100%;
    height: 96rpx;
    background-color: #137fec;
    color: #fff;
    font-size: 32rpx;
    font-weight: bold;
    border-radius: 16rpx;
    margin-top: 64rpx;
    border: none;
  }

  .divider {
    display: flex;
    align-items: center;
    gap: 24rpx;
    margin: 48rpx 0;

    .line {
      flex: 1;
      height: 1rpx;
      background-color: #e5e5e5;
    }

    text {
      font-size: 24rpx;
      color: #999;
    }
  }

  .wechat-btn {
    width: 100%;
    height: 96rpx;
    background-color: #fff;
    color: #333;
    font-size: 28rpx;
    font-weight: bold;
    border-radius: 16rpx;
    border: 1rpx solid #e5e5e5;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 16rpx;
  }
}

.footer {
  margin-top: auto;
  padding: 48rpx;
  text-align: center;
  font-size: 22rpx;
  color: #999;

  .link {
    color: #137fec;
  }
}
</style>
