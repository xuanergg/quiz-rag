/**
 * Mock 数据拦截器
 */
import Mock from 'mockjs'

// 拦截登录请求
Mock.mock(/\/api\/v1\/auth\/login/, 'post', (options) => {
  const body = JSON.parse(options.body)
  const { phone, code, role } = body
  
  // 简单验证
  if (!phone || !code) {
    return {
      code: 400,
      message: '手机号或验证码不能为空'
    }
  }
  
  // 模拟验证码检查
  if (code !== '123456') {
    return {
      code: 401,
      message: '验证码错误'
    }
  }
  
  // 返回模拟登录成功的响应
  return {
    code: 200,
    message: '登录成功',
    data: {
      token: Mock.Random.string('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', 32),
      userInfo: {
        id: Mock.Random.guid(),
        phone: phone,
        name: Mock.Random.cname(),
        avatar: Mock.Random.image('100x100', Mock.Random.color(), '#FFF', 'png', 'Avatar'),
        role: role,
        created_at: Mock.Random.datetime()
      }
    }
  }
})

// 拦截微信登录请求
Mock.mock(/\/api\/v1\/auth\/wechat-login/, 'post', (options) => {
  const body = JSON.parse(options.body)
  const { code, role } = body
  
  if (!code) {
    return {
      code: 400,
      message: '微信授权码不能为空'
    }
  }
  
  // 返回模拟微信登录成功的响应
  return {
    code: 200,
    message: '登录成功',
    data: {
      token: Mock.Random.string('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', 32),
      userInfo: {
        id: Mock.Random.guid(),
        openid: Mock.Random.string('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', 28),
        nickname: Mock.Random.cname(),
        avatar: Mock.Random.image('100x100', Mock.Random.color(), '#FFF', 'png', 'WX'),
        role: role,
        created_at: Mock.Random.datetime()
      }
    }
  }
})

// 拦截发送验证码请求
Mock.mock(/\/api\/v1\/auth\/send-code/, 'post', (options) => {
  const body = JSON.parse(options.body)
  const { phone } = body
  
  if (!phone) {
    return {
      code: 400,
      message: '手机号不能为空'
    }
  }
  
  // 返回模拟发送验证码成功的响应
  return {
    code: 200,
    message: '验证码已发送，请注意查收短信',
    data: {
      code: '123456' // 实际开发中不应该返回真实验证码
    }
  }
})

// 拦截获取用户信息请求
Mock.mock(/\/api\/v1\/auth\/user-info/, 'get', () => {
  return {
    code: 200,
    message: '获取用户信息成功',
    data: {
      id: Mock.Random.guid(),
      phone: '13800138000',
      name: Mock.Random.cname(),
      avatar: Mock.Random.image('100x100', Mock.Random.color(), '#FFF', 'png', 'User'),
      role: 'student',
      created_at: Mock.Random.datetime()
    }
  }
})

// 拦截退出登录请求
Mock.mock(/\/api\/v1\/auth\/logout/, 'post', () => {
  return {
    code: 200,
    message: '退出登录成功'
  }
})

// 拦截其他API请求示例
Mock.mock(/\/api\/v1\/students\/exams/, 'get', () => {
  return {
    code: 200,
    message: '获取考试列表成功',
    data: {
      exams: [
        {
          id: Mock.Random.guid(),
          title: Mock.Random.ctitle(5, 10),
          subject: Mock.Random.cword(2, 4) + '学科',
          date: Mock.Random.date('yyyy-MM-dd'),
          duration: Mock.Random.integer(60, 180),
          total_score: 100,
          status: Mock.Random.pick(['未开始', '进行中', '已结束'])
        },
        {
          id: Mock.Random.guid(),
          title: Mock.Random.ctitle(5, 10),
          subject: Mock.Random.cword(2, 4) + '学科',
          date: Mock.Random.date('yyyy-MM-dd'),
          duration: Mock.Random.integer(60, 180),
          total_score: 100,
          status: Mock.Random.pick(['未开始', '进行中', '已结束'])
        }
      ]
    }
  }
})

console.log('Mock拦截器已启动')