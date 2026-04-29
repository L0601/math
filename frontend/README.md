# Math-Chronicle 前端

基于 Vue 3 的数学史可视化应用

## 快速开始

### 1. 安装依赖

```bash
cd frontend
npm install
```

### 2. 启动开发服务器

```bash
npm run dev
```

访问：http://localhost:5173

### 3. 构建生产版本

```bash
npm run build
```

## 功能特性

- 📋 **数学家列表浏览**：分页展示、筛选、搜索
- 👤 **数学家详情页**：完整的个人信息、研究领域、教育背景
- 📊 **时光长河**：ECharts 时间轴可视化
- 📈 **数据统计**：多维度统计图表

## 技术栈

- Vue 3 (Composition API)
- Vue Router 4
- Element Plus
- ECharts
- Axios
- Vite

## 页面路由

- `/` - 首页（列表浏览）
- `/mathematician/:id` - 数学家详情
- `/timeline` - 时光长河
- `/stats` - 数据统计
