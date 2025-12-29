# 智慧教学平台小程序

基于 uni-app + Vue3 + uView Plus 开发的智慧教学平台微信小程序

## 项目结构

```
quiz-miniapp/
├── pages/                    # 主包页面
│   ├── index/               # 首页（角色选择）
│   └── login/               # 登录页
├── pages-student/           # 学生端分包
│   ├── home/               # 学生首页
│   ├── exam/               # 在线做题
│   ├── library/            # 试题卷库
│   ├── search/             # 搜题
│   ├── practice-config/    # 定制练习配置
│   ├── report-select/      # 成绩报告选择
│   ├── profile/            # 我的
│   └── wrong-questions/    # 错题集
├── pages-teacher/           # 教师端分包
│   ├── home/               # 教师首页
│   ├── question-manage/    # 试题管理
│   ├── question-edit/      # 编辑试题
│   ├── paper-compose/      # 组卷
│   ├── smart-compose/      # 智能组卷
│   ├── publish-exam/       # 发布考试
│   ├── student-manage/     # 学生管理
│   ├── answer-status/      # 查看答题情况
│   ├── paper-review/       # 试卷批改
│   ├── class-detail/       # 班级详情
│   ├── score-analysis/     # 成绩分析
│   └── wrong-analysis/     # 错题分析
├── pages-admin/             # 管理端分包
│   ├── home/               # 管理端首页(仪表盘)
│   ├── teacher-manage/     # 教师管理
│   ├── teacher-edit/       # 编辑教师
│   ├── student-manage/     # 学生管理
│   ├── exam-launch/        # 考试发起
│   ├── answer-overview/    # 答题总览
│   ├── review-overview/    # 阅卷总览
│   └── teaching-config/    # 任教信息设置
├── components/              # 公共组件
├── utils/                   # 工具函数
├── store/                   # 状态管理(Pinia)
├── api/                     # API接口
├── static/                  # 静态资源
├── App.vue                  # 应用入口
├── main.js                  # 主入口文件
├── pages.json              # 页面配置
├── manifest.json           # 应用配置
└── vite.config.js          # Vite配置

```

## 功能特性

### 学生端
- ✅ 在线做题（单选、多选、判断、填空、简答）
- ✅ 试题卷库浏览与筛选
- ✅ 智能搜题
- ✅ 定制练习配置
- ✅ 成绩报告查看
- ✅ 错题集管理
- ✅ 个人中心

### 教师端
- ✅ 试题管理（增删改查）
- ✅ 智能组卷
- ✅ 考试发布
- ✅ 学生管理
- ✅ 答题情况查看
- ✅ 试卷批改
- ✅ 班级管理
- ✅ 成绩分析
- ✅ 错题分析

### 管理端
- ✅ 系统仪表盘
- ✅ 教师管理
- ✅ 学生管理
- ✅ 整体考试发起
- ✅ 答题总览
- ✅ 阅卷总览
- ✅ 任教信息配置

## 技术栈

- **框架**: uni-app (Vue 3 + Composition API)
- **UI 组件**: uView Plus
- **状态管理**: Pinia
- **构建工具**: Vite
- **样式**: SCSS

## 快速开始

### 安装依赖

```bash
cd quiz-miniapp
npm install
```

### 开发模式

```bash
# 微信小程序
npm run dev:mp-weixin
```

### 构建生产

```bash
# 微信小程序
npm run build:mp-weixin
```

## 设计规范

### 颜色规范
- 主色调: `#137fec` (蓝色)
- 背景色: `#f6f7f8` (浅灰)
- 文字主色: `#1a1a1a`
- 文字次色: `#666666`
- 文字辅助: `#999999`

### 间距规范
- 超小: `8rpx`
- 小: `16rpx`
- 中: `24rpx`
- 大: `32rpx`
- 超大: `48rpx`

### 圆角规范
- 小: `8rpx`
- 中: `16rpx`
- 大: `24rpx`
- 超大: `32rpx`
- 圆形: `9999rpx`

## API 接口说明

所有 API 接口统一前缀: `/api`

代理配置见 `vite.config.js`

## 注意事项

1. 请在 `manifest.json` 中配置正确的微信小程序 `appid`
2. 开发前请先安装微信开发者工具
3. 本项目使用分包加载优化性能
4. 所有页面均采用自定义导航栏

## 开发进度

- [x] 项目初始化
- [x] 页面结构搭建
- [ ] API 接口对接
- [ ] 功能完善
- [ ] 测试优化

## License

MIT
