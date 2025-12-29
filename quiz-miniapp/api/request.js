/**
 * uni.request 统一封装
 * 支持请求拦截器、响应拦截器、错误处理、loading 等
 */

// API 基础地址，可以通过 manifest.json 配置或环境变量设置
// 开发环境：http://localhost:8000/api/v1
// 生产环境：https://your-api-domain.com/api/v1
const BASE_URL = 'http://localhost:8000/api/v1'

// 是否使用 mock 数据
const USE_MOCK = true // 在生产环境中应该设为 false

// 请求拦截器配置
const requestInterceptor = (config) => {
  // 添加 token
  const token = uni.getStorageSync('token')
  if (token) {
    config.header = config.header || {}
    config.header.Authorization = `Bearer ${token}`
  }
  
  // 添加通用 header
  config.header = {
    'Content-Type': 'application/json',
    ...config.header
  }
  
  return config
}

// 响应拦截器配置
const responseInterceptor = (response) => {
  const { statusCode, data } = response
  
  // HTTP 状态码检查
  if (statusCode === 200) {
    // 业务状态码检查
    if (data.code === 200 || data.success) {
      return Promise.resolve(data.data || data)
    } else {
      // 业务错误处理
      const errorMsg = data.message || data.msg || '请求失败'
      
      // 401 未授权，清除 token 并跳转登录
      if (data.code === 401) {
        uni.removeStorageSync('token')
        uni.removeStorageSync('userInfo')
        uni.reLaunch({
          url: '/pages/login/login'
        })
      }
      
      uni.showToast({
        title: errorMsg,
        icon: 'none',
        duration: 2000
      })
      
      return Promise.reject(new Error(errorMsg))
    }
  } else {
    // HTTP 错误处理
    let errorMsg = '网络错误'
    switch (statusCode) {
      case 401:
        errorMsg = '未授权，请重新登录'
        uni.removeStorageSync('token')
        uni.removeStorageSync('userInfo')
        uni.reLaunch({
          url: '/pages/login/login'
        })
        break
      case 403:
        errorMsg = '拒绝访问'
        break
      case 404:
        errorMsg = '请求地址不存在'
        break
      case 500:
        errorMsg = '服务器内部错误'
        break
      default:
        errorMsg = `请求失败(${statusCode})`
    }
    
    uni.showToast({
      title: errorMsg,
      icon: 'none',
      duration: 2000
    })
    
    return Promise.reject(new Error(errorMsg))
  }
}

/**
 * 统一请求方法
 * @param {Object} options 请求配置
 * @param {String} options.url 请求地址
 * @param {String} options.method 请求方法，默认 GET
 * @param {Object} options.data 请求数据
 * @param {Boolean} options.showLoading 是否显示 loading，默认 true
 * @param {String} options.loadingText loading 文字
 * @returns {Promise}
 */
const request = (options = {}) => {
  return new Promise((resolve, reject) => {
    const {
      url,
      method = 'GET',
      data = {},
      showLoading = true,
      loadingText = '加载中...'
    } = options
    
    // 显示 loading
    if (showLoading) {
      uni.showLoading({
        title: loadingText,
        mask: true
      })
    }
    
    // 请求拦截
    const config = requestInterceptor({
      url: url.startsWith('http') ? url : `${BASE_URL}${url}`,
      method,
      data,
      header: options.header || {}
    })
    
    // 如果使用 mock，则不发起真实请求
    if (USE_MOCK) {
      // 给 mock 一些时间来处理
      setTimeout(() => {
        // 这里简单模拟一下，实际项目中可以更精细地处理
        uni.hideLoading()
        uni.showToast({
          title: '当前为演示模式，未真正请求服务器',
          icon: 'none',
          duration: 2000
        })
        // 模拟成功登录响应
        const mockResponse = {
          statusCode: 200,
          data: {
            code: 200,
            message: '登录成功',
            data: {
              token: 'mock_token_' + Date.now(),
              userInfo: {
                id: 'mock_user_id',
                phone: config.data.phone || '',
                name: '测试用户',
                avatar: '',
                role: config.data.role || 'student',
                created_at: new Date().toISOString()
              }
            }
          }
        }
        
        // 响应拦截
        responseInterceptor(mockResponse)
          .then(resolve)
          .catch(reject)
      }, 500)
    } else {
      // 发起真实请求
      uni.request({
        ...config,
        success: (res) => {
          // 隐藏 loading
          if (showLoading) {
            uni.hideLoading()
          }
          
          // 响应拦截
          responseInterceptor(res)
            .then(resolve)
            .catch(reject)
        },
        fail: (err) => {
          // 隐藏 loading
          if (showLoading) {
            uni.hideLoading()
          }
          
          // 网络错误处理
          uni.showToast({
            title: '网络连接失败，请检查网络',
            icon: 'none',
            duration: 2000
          })
          
          reject(err)
        }
      })
    }
  })
}

/**
 * GET 请求
 */
export const get = (url, params = {}, options = {}) => {
  return request({
    url,
    method: 'GET',
    data: params,
    ...options
  })
}

/**
 * POST 请求
 */
export const post = (url, data = {}, options = {}) => {
  return request({
    url,
    method: 'POST',
    data,
    ...options
  })
}

/**
 * PUT 请求
 */
export const put = (url, data = {}, options = {}) => {
  return request({
    url,
    method: 'PUT',
    data,
    ...options
  })
}

/**
 * DELETE 请求
 */
export const del = (url, params = {}, options = {}) => {
  return request({
    url,
    method: 'DELETE',
    data: params,
    ...options
  })
}

export default {
  request,
  get,
  post,
  put,
  delete: del
}

