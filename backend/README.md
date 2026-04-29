# Math-Chronicle 后端

基于 FastAPI 的数学史 API 服务

## 快速开始

### 1. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 启动服务

```bash
python main.py
```

或使用 uvicorn：

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 3. 访问API文档

启动后访问：http://localhost:8000/docs

## API接口

### 数学家列表
```
GET /api/mathematicians/list
参数：
  - page: 页码（默认1）
  - limit: 每页数量（默认20）
  - century: 世纪筛选
  - country: 国家筛选
  - research_area: 领域筛选
  - search: 搜索关键词
```

### 数学家详情
```
GET /api/mathematicians/{id}
```

### 快速搜索
```
GET /api/mathematicians/search/quick?q=关键词
```

### 统计数据
```
GET /api/mathematicians/stats/overview
```

## 技术栈

- FastAPI 0.104.1
- Python 3.9+
- SQLite
- Pydantic
