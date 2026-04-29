# 项目文件结构

```
math/                             # 项目根目录
│
├── 📁 src/                       # 源代码（核心模块）
│   ├── __init__.py
│   ├── utils/                    # 工具类
│   │   ├── __init__.py
│   │   └── database.py           # 数据库操作（建表、增删改查）
│   ├── crawler/                  # 爬虫模块
│   │   ├── __init__.py
│   │   ├── list_crawler.py       # 列表页爬虫（阶段1）
│   │   └── detail_crawler.py     # 详情页爬虫（阶段2）
│   └── parser/                   # 解析模块
│       ├── __init__.py
│       └── ai_parser.py          # AI解析器（阶段3）
│
├── 📁 scripts/                   # 运行脚本
│   ├── clear_db.py               # 清空数据库
│   └── run_all_letter_a.py       # 完整运行脚本（推荐使用）⭐
│
├── 📁 tests/                     # 测试文件
│   ├── test_stage1.py            # 测试阶段1
│   ├── test_stage2.py            # 测试阶段2
│   ├── test_ai_one.py            # 测试AI解析（单个）⭐
│   ├── example_ai_call.py        # AI调用完整示例
│   ├── simple_ai_example.py      # AI调用简单示例
│   ├── check_models.py           # 检查可用模型
│   └── fetch_sample.py           # 抓取样例页面
│
├── 📁 samples/                   # 样例数据
│   ├── list_page_letter_a.html   # 列表页HTML样例
│   └── detail_page_abel.html     # 详情页HTML样例
│
├── 📁 docs/                      # 文档
│   └── analysis.md               # 页面格式分析文档
│
├── main.py                       # 主程序入口（命令行工具）⭐
├── README.md                     # 项目说明文档
├── PROJECT_STRUCTURE.md          # 项目结构说明（本文件）
├── requirements.txt              # Python依赖列表
└── mathematicians.db             # SQLite数据库文件
```

## 📂 目录说明

### src/ - 核心源代码
**所有核心功能代码**，按模块分类：

- **utils/** - 工具类
  - `database.py` - 数据库操作类
    - 建表、增删改查
    - 每个字段都有详细注释

- **crawler/** - 爬虫模块
  - `list_crawler.py` - 列表页爬虫
    - 抓取a-z的数学家列表
    - 提取基本信息（姓名、年份、URL）
  - `detail_crawler.py` - 详情页爬虫
    - 抓取每个数学家的详情页
    - 提取详细信息（出生地、简介、图片等）
    - 保存原始HTML用于AI解析

- **parser/** - 解析模块
  - `ai_parser.py` - AI解析器
    - 使用Gemini API解析传记文本
    - 提取结构化数据（中文名、大学、研究领域等）
    - 自动限流（每分钟15次）

### scripts/ - 运行脚本
**便捷的运行脚本**，快速执行常见任务：

- `clear_db.py` - 清空数据库数据（保留表结构）
- `run_all_letter_a.py` - ⭐ 一键运行完整流程
  - 步骤1：清空数据库
  - 步骤2：抓取列表页（字母A）
  - 步骤3：抓取详情页（所有）
  - 步骤4：AI解析（所有）

### tests/ - 测试文件
**测试和示例代码**：

- `test_stage1.py` - 测试列表页抓取（只抓字母a）
- `test_stage2.py` - 测试详情页抓取（只抓3条）
- `test_ai_one.py` - ⭐ 测试AI解析（只解析1个，显示详细输出）
- `example_ai_call.py` - 完整的AI调用示例（交互式）
- `simple_ai_example.py` - 最简单的AI调用示例
- `check_models.py` - 检查可用的Gemini模型

### samples/ - 样例数据
**样例HTML文件**，用于分析和测试

### docs/ - 文档
**项目文档**：
- `analysis.md` - 网页格式分析

### 根目录文件
- `main.py` - ⭐ 主程序（命令行工具）
- `README.md` - 项目使用说明
- `requirements.txt` - Python依赖
- `mathematicians.db` - SQLite数据库

## 🚀 快速开始

### 方式1：使用运行脚本（推荐）⭐

```bash
# 一键运行完整流程（清空数据 -> 抓取 -> AI解析）
python3 scripts/run_all_letter_a.py
```

### 方式2：使用主程序（分步执行）

```bash
# 阶段1：抓取列表页
python3 main.py --stage1 --letters a-a

# 阶段2：抓取详情页
python3 main.py --stage2 --limit 100

# 阶段3：AI解析
python3 main.py --stage3 --limit 10

# 查看统计
python3 main.py --stats
```

### 方式3：测试和调试

```bash
# 测试AI解析单个数学家（显示详细输出）
cd tests
python3 test_ai_one.py

# 检查可用的AI模型
python3 check_models.py
```

## 📋 文件清单

### 核心代码（7个文件）
```
src/
├── utils/database.py          # 数据库操作
├── crawler/list_crawler.py    # 列表页爬虫
├── crawler/detail_crawler.py  # 详情页爬虫
└── parser/ai_parser.py        # AI解析器
+ 3个__init__.py
```

### 运行脚本（2个文件）
```
scripts/
├── clear_db.py                # 清空数据库
└── run_all_letter_a.py        # 完整运行（推荐）⭐
```

### 测试文件（7个文件）
```
tests/
├── test_stage1.py
├── test_stage2.py
├── test_ai_one.py             # 常用 ⭐
├── example_ai_call.py
├── simple_ai_example.py
├── check_models.py
└── fetch_sample.py
```

### 主程序（1个文件）
```
main.py                        # 命令行工具 ⭐
```

## 💡 推荐使用方式

### 日常使用
```bash
# 最简单：直接运行脚本
python3 scripts/run_all_letter_a.py
```

### 开发测试
```bash
# 测试单个功能
cd tests
python3 test_ai_one.py
```

### 批量处理
```bash
# 处理多个字母
python3 main.py --all --letters a-c
```

## 🔧 PyCharm配置（消除IDE警告）

右键点击 `src` 目录 -> **Mark Directory as** -> **Sources Root**

这样IDE就能正确识别导入路径，红色警告会消失。

## 📊 项目特色

✅ **模块化设计** - 代码按功能分类，结构清晰
✅ **详细注释** - 每个函数、每个字段都有注释
✅ **测试完善** - 提供多种测试脚本
✅ **一键运行** - 提供完整的运行脚本
✅ **易于扩展** - 可以轻松添加新功能
✅ **文档齐全** - README、结构说明、格式分析
