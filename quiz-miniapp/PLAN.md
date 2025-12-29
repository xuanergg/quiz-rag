Quiz Miniapp 完整实现计划
项目概述
基于 uni-app（Vue3 + Composition API）+ uView Plus 实现完整的智慧教学平台微信小程序，包含学生端、教师端、管理端三个端的所有页面和功能。

技术栈
框架: uni-app (Vue3 + Composition API)
UI组件库: uView Plus 3.2.0
状态管理: Pinia 2.1.0
样式: SCSS
API: uni.request (封装)
项目结构
quiz-miniapp/
├── api/                    # API 服务层
│   ├── index.js           # API 统一导出
│   ├── request.js         # uni.request 封装
│   ├── auth.js            # 认证相关 API
│   ├── student.js         # 学生端 API
│   ├── teacher.js         # 教师端 API
│   └── admin.js           # 管理端 API
├── store/                  # Pinia 状态管理
│   ├── index.js           # Store 入口
│   ├── user.js            # 用户状态
│   ├── student.js         # 学生端状态
│   ├── teacher.js         # 教师端状态
│   └── admin.js           # 管理端状态
├── utils/                  # 工具函数
│   ├── index.js           # 工具函数导出
│   ├── storage.js         # 本地存储封装
│   ├── format.js          # 格式化函数
│   └── validate.js        # 验证函数
├── components/             # 公共组件
│   ├── NavBar/            # 自定义导航栏
│   ├── QuestionCard/      # 题目卡片
│   ├── PaperCard/         # 试卷卡片
│   ├── FilterModal/       # 筛选弹窗
│   └── CountDown/         # 倒计时组件
├── pages/                  # 主包页面
│   ├── index/             # 欢迎页
│   └── login/             # 登录页（角色选择）
├── pages-student/          # 学生端分包
│   ├── home/              # 首页（4个版本合并）
│   ├── exam/              # 在线做题
│   ├── library/           # 试题卷库列表
│   ├── search/            # 搜题
│   ├── practice-config/   # 定制练习配置
│   ├── report-select/      # 成绩报告选择
│   ├── profile/           # 我的页面
│   └── wrong-questions/   # 错题集
├── pages-teacher/          # 教师端分包
│   ├── home/              # 首页
│   ├── question-manage/   # 试题管理
│   ├── question-edit/     # 编辑试题
│   ├── paper-compose/     # 组卷
│   ├── smart-compose/     # 智能组卷配置（2个版本合并）
│   ├── publish-exam/      # 发布考试
│   ├── student-manage/    # 学生管理（2个版本合并）
│   ├── answer-status/     # 查看答题情况（2个版本合并）
│   ├── paper-review/      # 试卷批改
│   ├── class-detail/      # 班级详情
│   ├── score-analysis/    # 学生成绩分析（3个版本合并）
│   └── wrong-analysis/    # 学生错题集（2个版本合并）
└── pages-admin/            # 管理端分包
├── home/              # 首页（仪表盘）
├── teacher-manage/    # 教师管理
├── teacher-edit/      # 编辑教师
├── student-manage/    # 学生管理（2个版本合并）
├── exam-launch/       # 整体考试发起
├── answer-overview/   # 学生答题总览（2个版本合并）
├── review-overview/   # 阅卷总览（2个版本合并）
└── teaching-config/   # 设置任教信息
实施步骤
第一阶段：基础设施搭建
API 服务层
封装 uni.request 为统一的请求工具
实现请求拦截器（token、loading、错误处理）
实现响应拦截器（统一错误处理、token 刷新）
创建各端 API 服务模块
状态管理（Pinia）
用户状态管理（登录状态、用户信息、角色）
学生端状态（试卷列表、答题记录、错题集）
教师端状态（试题库、试卷、学生数据）
管理端状态（统计数据、用户管理）
工具函数
本地存储封装（uni.setStorageSync/getStorageSync）
时间格式化、数字格式化
表单验证工具
路由跳转工具
公共组件
自定义导航栏组件（支持返回、标题、右侧操作）
题目卡片组件（支持单选、多选、填空、简答）
试卷卡片组件
筛选弹窗组件（知识点多级选择）
倒计时组件
第二阶段：学生端页面实现
登录注册页 (pages/login/login.vue)
手机号 + 验证码登录
微信一键登录
角色选择（学生/教师/管理员）
学生端首页 (pages-student/home/home.vue)
合并 4 个版本的首页设计
轮播图/通知
快捷功能入口
最近练习/考试列表
学习统计卡片
在线做题页 (pages-student/exam/exam.vue)
题目展示（支持单选、多选、填空、简答、计算题）
答题卡功能
收藏功能
倒计时
上一题/下一题导航
提交答案
试题卷库列表 (pages-student/library/library.vue)
试卷列表展示
筛选功能（学科、难度、类型）
搜索功能
试卷详情
搜题页 (pages-student/search/search.vue)
文字搜索
拍照搜题（调用相机）
搜索结果展示
题目详情
定制练习配置 (pages-student/practice-config/practice-config.vue)
学科选择
知识点选择（多级）
题目数量设置
难度设置
开始练习
成绩报告选择 (pages-student/report-select/report-select.vue)
考试/练习列表
筛选功能
查看报告
我的页面 (pages-student/profile/profile.vue)
用户信息展示
学习统计
功能入口（错题集、收藏、设置等）
错题集 (pages-student/wrong-questions/wrong-questions.vue)
错题列表
多级筛选（学科、知识点、时间）
错题详情（题目、答案、解析）
重新练习功能
第三阶段：教师端页面实现
教师端首页 (pages-teacher/home/home.vue)
欢迎信息
通知公告
功能入口（学生管理、试题管理、智能组卷等）
统计数据
试题管理 (pages-teacher/question-manage/question-manage.vue)
试题列表
筛选和搜索
新增/编辑/删除试题
编辑试题 (pages-teacher/question-edit/question-edit.vue)
题目类型选择
题目内容编辑（富文本）
选项设置
答案设置
解析设置
知识点标签
组卷 (pages-teacher/paper-compose/paper-compose.vue)
试卷基本信息
手动添加题目
题目排序
预览功能
智能组卷配置 (pages-teacher/smart-compose/smart-compose.vue)
合并 2 个版本的设计
试卷基本信息
组卷策略配置（知识点、难度、题型分布）
预览和确认
发布考试 (pages-teacher/publish-exam/publish-exam.vue)
选择试卷
考试设置（时间、班级、防作弊等）
发布
学生管理 (pages-teacher/student-manage/student-manage.vue)
合并 2 个版本的设计
学生列表
搜索和筛选
学生详情
查看答题情况 (pages-teacher/answer-status/answer-status.vue)
合并 2 个版本的设计
答题统计
学生答题列表
题目正确率分析
试卷批改 (pages-teacher/paper-review/paper-review.vue)
待批改列表
题目批改界面
评分功能
批改完成
班级详情 (pages-teacher/class-detail/class-detail.vue)
班级信息
学生列表
成绩分析入口
错题分析入口
学生成绩分析 (pages-teacher/score-analysis/score-analysis.vue)
合并 3 个版本的设计
成绩统计图表
学生排名
知识点掌握情况
导出功能
学生错题集 (pages-teacher/wrong-analysis/wrong-analysis.vue)
合并 2 个版本的设计
错题统计
错题列表
错题分析
第四阶段：管理端页面实现
管理端首页 (pages-admin/home/home.vue)
仪表盘设计
统计数据卡片
图表展示
快捷操作
教师管理 (pages-admin/teacher-manage/teacher-manage.vue)
教师列表
搜索和筛选
新增/编辑/删除
编辑教师 (pages-admin/teacher-edit/teacher-edit.vue)
教师信息表单
权限设置
任教信息设置
学生管理 (pages-admin/student-manage/student-manage.vue)
合并 2 个版本的设计
学生列表
搜索和筛选
批量操作
整体考试发起 (pages-admin/exam-launch/exam-launch.vue)
考试配置
选择参与班级/学生
发布考试
学生答题总览 (pages-admin/answer-overview/answer-overview.vue)
合并 2 个版本的设计
答题统计
数据可视化
导出功能
阅卷总览 (pages-admin/review-overview/review-overview.vue)
合并 2 个版本的设计
阅卷进度
批改统计
待批改列表
设置任教信息 (pages-admin/teaching-config/teaching-config.vue)
教师-班级关联
学科设置
课程设置
第五阶段：功能完善和优化
路由守卫
登录状态检查
角色权限验证
页面访问控制
错误处理
全局错误处理
网络错误提示
业务错误提示
性能优化
图片懒加载
列表虚拟滚动（长列表）
数据缓存策略
用户体验优化
Loading 状态
空状态展示
下拉刷新
上拉加载更多
关键实现细节
API 封装
// api/request.js
// 统一封装 uni.request，支持拦截器、错误处理、loading 等
状态管理
// store/user.js
// 管理用户登录状态、用户信息、角色等
组件复用
题目展示组件支持多种题型
列表组件支持筛选、搜索、分页
表单组件统一验证和提交逻辑
样式规范
使用 uView Plus 组件库
统一颜色变量（primary: #137fec）
统一间距和圆角规范
响应式设计
参考文件
所有页面的设计参考 doc/stitch_/ 目录下对应的 HTML 文件，需要将 HTML 结构转换为 uni-app 的 Vue 组件，并使用 uView Plus 组件库实现。

注意事项
所有页面使用 Vue3 Composition API
使用 <script setup> 语法
样式使用 SCSS，遵循 uView Plus 设计规范
图片资源放在 static/images/ 目录
API 接口需要与后端对接，先使用 mock 数据
支持微信小程序环境，注意 API 兼容性