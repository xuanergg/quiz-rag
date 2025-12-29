# Quiz RAG Frontend

智能试题问答系统前端应用

## 技术栈

- **React 18** - UI框架
- **TypeScript** - 类型安全
- **Vite** - 构建工具
- **Ant Design 5** - UI组件库
- **React Router** - 路由管理
- **Axios** - HTTP客户端
- **React Markdown** - Markdown渲染
- **KaTeX** - LaTeX公式渲染

## 项目结构

```
src/
├── pages/              # 页面组件
│   ├── Login.tsx      # 登录页
│   ├── KnowledgeBase.tsx  # 知识库管理
│   └── QuestionAnswer.tsx  # 问答页
│
├── components/         # 复用组件
│   ├── Layout/        # 布局组件
│   ├── KnowledgeBase/ # 知识库组件
│   ├── QA/            # 问答组件
│   └── Common/        # 通用组件
│
├── services/           # API服务
│   ├── api.ts         # Axios实例
│   ├── auth.ts        # 认证API
│   ├── knowledgeBase.ts   # 知识库API
│   └── qa.ts          # 问答API
│
├── hooks/              # 自定义Hooks
│   ├── useAuth.ts
│   ├── useKnowledgeBase.ts
│   └── useStreamingQA.ts
│
├── utils/              # 工具函数
│   ├── constants.ts   # 常量
│   ├── request.ts     # 请求拦截器
│   └── storage.ts     # LocalStorage封装
│
├── types/              # TypeScript类型
│   ├── auth.ts
│   ├── knowledgeBase.ts
│   └── qa.ts
│
├── styles/             # 样式文件
│   └── global.css
│
├── App.tsx             # 主应用
└── main.tsx            # 入口文件
```

## 安装依赖

使用pnpm进行依赖管理：

```bash
# 安装所有依赖
pnpm install

# 添加新依赖
pnpm add package-name
```

## 开发

启动开发服务器：

```bash
pnpm dev
```

应用将在 http://localhost:5173 启动

## 构建

生产环境构建：

```bash
pnpm build
```

构建产物将输出到 `dist/` 目录

## 预览

预览生产构建：

```bash
pnpm preview
```

## 功能说明

### 登录

- 路由：`/login`
- 默认账号：admin / admin123
- 登录成功后跳转到知识库管理页

### 知识库管理

- 路由：`/kb`
- 功能：
  - 查看知识库列表
  - 创建新知识库
  - 删除知识库
  - 上传试卷文件（DOCX）
  - 查看解析状态

### 问答

- 路由：`/qa`
- 功能：
  - 选择知识库
  - 输入问题
  - 流式接收答案
  - Markdown + LaTeX渲染
  - 对话历史显示

## 核心组件

### MarkdownRenderer

支持公式和表格的Markdown渲染组件：

```tsx
import MarkdownRenderer from '@/components/QA/MarkdownRenderer'

<MarkdownRenderer content={markdownText} />
```

特性：
- LaTeX公式渲染（使用KaTeX）
- GFM表格支持
- 代码高亮

### ChatBox

聊天界面组件：

```tsx
import ChatBox from '@/components/QA/ChatBox'

<ChatBox
  messages={messages}
  onSendMessage={handleSend}
  loading={loading}
/>
```

## API集成

### 配置后端地址

在 `vite.config.ts` 中配置代理：

```typescript
export default defineConfig({
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
})
```

### 使用API服务

```typescript
import * as authService from '@/services/auth'
import * as kbService from '@/services/knowledgeBase'
import * as qaService from '@/services/qa'

// 登录
const { access_token } = await authService.login('admin', 'admin123')

// 获取知识库
const kbs = await kbService.getKnowledgeBases()

// 流式问答
await qaService.askQuestionStream(kbId, question, (chunk) => {
  console.log('收到chunk:', chunk)
})
```

## 样式定制

### 修改主题色

在 `App.tsx` 中配置Ant Design主题：

```tsx
import { ConfigProvider } from 'antd'
import zhCN from 'antd/locale/zh_CN'

<ConfigProvider
  locale={zhCN}
  theme={{
    token: {
      colorPrimary: '#1890ff',
    },
  }}
>
  {/* 应用内容 */}
</ConfigProvider>
```

### 自定义全局样式

编辑 `src/styles/global.css`

## 环境变量

创建 `.env.local` 文件：

```bash
VITE_API_BASE_URL=http://localhost:8000
```

在代码中使用：

```typescript
const apiUrl = import.meta.env.VITE_API_BASE_URL
```

## 调试

### React DevTools

安装浏览器扩展以调试React组件

### Network监控

使用浏览器开发者工具监控API请求

## 常见问题

### 公式不显示

确保已引入KaTeX样式：

```typescript
import 'katex/dist/katex.min.css'
```

### API请求失败

1. 检查后端是否启动
2. 检查代理配置
3. 查看浏览器控制台错误

### 路由404

确保使用BrowserRouter并配置正确的base路径

## 许可证

MIT
