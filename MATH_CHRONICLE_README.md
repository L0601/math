# Math-Chronicle (数林史话)

🎓 AI 驱动的交互式数学文明图谱

基于 MacTutor History of Mathematics 数据，构建的数学史可视化应用。

## 📸 项目简介

Math-Chronicle 是一个前后端分离的 Web 应用：
- **前端**：Vue 3 + Element Plus + ECharts
- **后端**：FastAPI + SQLite
- **数据**：3305 位数学家的详细信息

## 🚀 快速启动

### 方式一：分别启动（推荐开发）

#### 1. 启动后端（Terminal 1）

```bash
# 安装后端依赖
cd backend
pip install -r requirements.txt

# 启动后端服务（端口8000）
python main.py
```

访问 API 文档：http://localhost:8000/docs

#### 2. 启动前端（Terminal 2）

```bash
# 安装前端依赖
cd frontend
npm install

# 启动前端服务（端口5173）
npm run dev
```

访问前端应用：http://localhost:5173

### 方式二：一键启动脚本（待创建）

```bash
# 待实现
./start.sh
```

## 📁 项目结构

```
math-chronicle/
├── backend/                    # 后端 FastAPI
│   ├── api/                   # API 路由
│   ├── models/                # 数据模型
│   ├── database.py            # 数据库操作
│   ├── main.py                # 入口文件
│   └── requirements.txt       # Python 依赖
│
├── frontend/                   # 前端 Vue 3
│   ├── src/
│   │   ├── api/               # API 调用
│   │   ├── views/             # 页面组件
│   │   ├── router/            # 路由配置
│   │   └── main.js            # 入口文件
│   └── package.json           # Node 依赖
│
├── mathematicians.db          # SQLite 数据库
└── src/                       # 原爬虫代码
```

## 🎯 核心功能

### 1. 数学家列表浏览
- ✅ 分页展示 3000+ 数学家
- ✅ 多维度筛选（世纪、国家、领域）
- ✅ 实时搜索（支持中英文）
- ✅ 精美卡片展示

### 2. 数学家详情页
- ✅ 完整个人信息
- ✅ 研究领域标签
- ✅ 教育背景
- ✅ 原始资料链接

### 3. 时光长河（时间轴可视化）
- ✅ ECharts 柱状图
- ✅ 按年份分布统计
- ✅ 交互式缩放
- ✅ 悬停显示详情

### 4. 数据统计
- ✅ 总体统计卡片
- ✅ 按世纪分布（折线图）
- ✅ 按国家分布（条形图）
- ✅ 数据处理状态（饼图）

## 🛠️ 技术栈

### 后端
- **FastAPI** - 现代、高性能的 Python Web 框架
- **SQLite** - 轻量级嵌入式数据库
- **Pydantic** - 数据验证
- **Uvicorn** - ASGI 服务器

### 前端
- **Vue 3** - 渐进式 JavaScript 框架（Composition API）
- **Vite** - 新一代前端构建工具
- **Element Plus** - 企业级 UI 组件库
- **ECharts** - 数据可视化图表库
- **Vue Router** - 官方路由管理器
- **Axios** - HTTP 客户端

## 📊 数据说明

### 数据来源
- 网站：[MacTutor History of Mathematics](https://mathshistory.st-andrews.ac.uk/)
- 数量：3305 位数学家
- 时间跨度：公元前 500 年 - 2025 年

### 数据字段
- 基本信息：姓名（中英文）、生卒年份、性别
- 地理信息：国家、出生地、死亡地
- 学术信息：研究领域、就读大学
- 补充信息：一句话简介、头像图片

### 数据完整度
- ✅ 已完成 AI 解析：10 条（含完整中文信息）
- ⏳ 待 AI 解析：42 条
- ⏳ 待抓取详情页：3253 条

## 🎨 界面预览

### 列表页
- 响应式卡片布局
- 头像 + 姓名（中英文）
- 生卒年份 + 世纪标签
- 国家 + 研究领域标签

### 详情页
- 大头像展示
- 完整信息表格
- 研究领域标签云
- 原始资料链接

### 时间轴页
- ECharts 柱状图
- 可缩放时间轴
- 悬停提示

### 统计页
- 总数卡片
- 世纪分布折线图
- 国家分布条形图
- 状态饼图

## 🔧 开发说明

### API 接口

#### 列表接口
```
GET /api/mathematicians/list?page=1&limit=20&search=欧拉
```

#### 详情接口
```
GET /api/mathematicians/123
```

#### 搜索接口
```
GET /api/mathematicians/search/quick?q=Abel
```

#### 统计接口
```
GET /api/mathematicians/stats/overview
```

### 环境要求
- Python 3.9+
- Node.js 16+
- npm 8+

## 📝 待优化（TODO）

### 方案 A 已完成 ✅
- [x] 后端 FastAPI 基础 API
- [x] 前端 Vue3 列表页 + 详情页
- [x] ECharts 时间轴可视化
- [x] 统计页面

### 方案 B（下一步）
- [ ] D3.js 知识图谱
- [ ] 师承关系可视化
- [ ] 按领域分类导航
- [ ] 按地域分类导航
- [ ] 继续 AI 解析剩余数据

### 方案 C（未来规划）
- [ ] Three.js 3D 星空效果
- [ ] AI 对话式探索
- [ ] 数学公式渲染（KaTeX）
- [ ] 社交分享功能

## 📄 许可

本项目仅用于学习和研究目的。

数据来源：[MacTutor History of Mathematics](https://mathshistory.st-andrews.ac.uk/)

---

**Made with ❤️ by Math-Chronicle Team**
