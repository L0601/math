## Getting started

To make it easy for you to get started with GitLab, here's a list of recommended next steps.

Already a pro? Just edit this README.md and make it your own. Want to make it easy? [Use the template at the bottom](#editing-this-readme)!

## Add your files

- [ ] [Create](https://docs.gitlab.com/ee/user/project/repository/web_editor.html#create-a-file) or [upload](https://docs.gitlab.com/ee/user/project/repository/web_editor.html#upload-a-file) files
- [ ] [Add files using the command line](https://docs.gitlab.com/topics/git/add_files/#add-files-to-a-git-repository) or push an existing Git repository with the following command:

```
cd existing_repo
git remote add origin https://git.signalpluslab.com/litiancheng/demo.git
git branch -M master
git push -uf origin master
```

## Integrate with your tools

- [ ] [Set up project integrations](https://git.signalpluslab.com/litiancheng/demo/-/settings/integrations)

## Collaborate with your team

- [ ] [Invite team members and collaborators](https://docs.gitlab.com/ee/user/project/members/)
- [ ] [Create a new merge request](https://docs.gitlab.com/ee/user/project/merge_requests/creating_merge_requests.html)
- [ ] [Automatically close issues from merge requests](https://docs.gitlab.com/ee/user/project/issues/managing_issues.html#closing-issues-automatically)
- [ ] [Enable merge request approvals](https://docs.gitlab.com/ee/user/project/merge_requests/approvals/)
- [ ] [Set auto-merge](https://docs.gitlab.com/user/project/merge_requests/auto_merge/)

## Test and Deploy

Use the built-in continuous integration in GitLab.

- [ ] [Get started with GitLab CI/CD](https://docs.gitlab.com/ee/ci/quick_start/)
- [ ] [Analyze your code for known vulnerabilities with Static Application Security Testing (SAST)](https://docs.gitlab.com/ee/user/application_security/sast/)
- [ ] [Deploy to Kubernetes, Amazon EC2, or Amazon ECS using Auto Deploy](https://docs.gitlab.com/ee/topics/autodevops/requirements.html)
- [ ] [Use pull-based deployments for improved Kubernetes management](https://docs.gitlab.com/ee/user/clusters/agent/)
- [ ] [Set up protected environments](https://docs.gitlab.com/ee/ci/environments/protected_environments.html)

***

# Editing this README

When you're ready to make this README your own, just edit this file and use the handy template below (or feel free to structure it however you want - this is just a starting point!). Thanks to [makeareadme.com](https://www.makeareadme.com/) for this template.

## Suggestions for a good README

Every project is different, so consider which of these sections apply to yours. The sections used in the template are suggestions for most open source projects. Also keep in mind that while a README can be too long and detailed, too long is better than too short. If you think your README is too long, consider utilizing another form of documentation rather than cutting out information.

## Name
Choose a self-explaining name for your project.

## Description
Let people know what your project can do specifically. Provide context and add a link to any reference visitors might be unfamiliar with. A list of Features or a Background subsection can also be added here. If there are alternatives to your project, this is a good place to list differentiating factors.

## Badges
On some READMEs, you may see small images that convey metadata, such as whether or not all the tests are passing for the project. You can use Shields to add some to your README. Many services also have instructions for adding a badge.

## Visuals
Depending on what you are making, it can be a good idea to include screenshots or even a video (you'll frequently see GIFs rather than actual videos). Tools like ttygif can help, but check out Asciinema for a more sophisticated method.

## Installation
Within a particular ecosystem, there may be a common way of installing things, such as using Yarn, NuGet, or Homebrew. However, consider the possibility that whoever is reading your README is a novice and would like more guidance. Listing specific steps helps remove ambiguity and gets people to using your project as quickly as possible. If it only runs in a specific context like a particular programming language version or operating system or has dependencies that have to be installed manually, also add a Requirements subsection.

## Usage
Use examples liberally, and show the expected output if you can. It's helpful to have inline the smallest example of usage that you can demonstrate, while providing links to more sophisticated examples if they are too long to reasonably include in the README.

## Support
Tell people where they can go to for help. It can be any combination of an issue tracker, a chat room, an email address, etc.

## Roadmap
If you have ideas for releases in the future, it is a good idea to list them in the README.

## Contributing
State if you are open to contributions and what your requirements are for accepting them.

For people who want to make changes to your project, it's helpful to have some documentation on how to get started. Perhaps there is a script that they should run or some environment variables that they need to set. Make these steps explicit. These instructions could also be useful to your future self.

You can also document commands to lint the code or run tests. These steps help to ensure high code quality and reduce the likelihood that the changes inadvertently break something. Having instructions for running tests is especially helpful if it requires external setup, such as starting a Selenium server for testing in a browser.

## Authors and acknowledgment
Show your appreciation to those who have contributed to the project.

## License
For open source projects, say how it is licensed.

## Project status
If you have run out of energy or time for your project, put a note at the top of the README saying that development has slowed down or stopped completely. Someone may choose to fork your project or volunteer to step in as a maintainer or owner, allowing your project to keep going. You can also make an explicit request for maintainers.
=======
# 数学家数据抓取项目

从 [MacTutor History of Mathematics](https://mathshistory.st-andrews.ac.uk/) 网站抓取数学家数据，使用AI（Gemini）解析并结构化存储。

## 📋 项目架构

### 三阶段处理流程

```
阶段1: 列表页抓取
  ↓ 抓取 a-z 列表页，提取基本信息（姓名、年份、URL）
  ↓ 状态: pending

阶段2: 详情页抓取
  ↓ 抓取每位数学家的详情页，提取详细信息和完整HTML
  ↓ 状态: pending_ai

阶段3: AI解析
  ↓ 使用Gemini AI解析传记文本，提取结构化数据
  ↓ 状态: completed
```

### 数据库表结构

#### mathematicians 表
存储数学家的完整信息

| 字段 | 类型 | 说明 |
|-----|------|------|
| id | INTEGER | 主键 |
| name_en | TEXT | 英文姓名 |
| name_cn | TEXT | 中文姓名（AI解析） |
| birth_year | INTEGER | 出生年份 |
| death_year | INTEGER | 死亡年份 |
| century | INTEGER | 所属世纪 |
| birth_date | TEXT | 完整出生日期 |
| birth_place_en | TEXT | 出生地（英文） |
| death_date | TEXT | 完整死亡日期 |
| death_place_en | TEXT | 死亡地（英文） |
| summary_en | TEXT | 一句话简介 |
| image_url | TEXT | 头像图片URL |
| raw_html | TEXT | 原始HTML（用于AI解析） |
| gender | TEXT | 性别 |
| country_en | TEXT | 国家（英文） |
| country_cn | TEXT | 国家（中文） |
| university_en | TEXT | 大学（英文） |
| university_cn | TEXT | 大学（中文） |
| research_areas_en | TEXT | 研究领域（英文） |
| research_areas_cn | TEXT | 研究领域（中文） |
| status | TEXT | 处理状态 |
| website | TEXT | 数据来源 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

#### relations 表
存储数学家之间的关系（师承、合作等）

| 字段 | 类型 | 说明 |
|-----|------|------|
| id | INTEGER | 主键 |
| mathematician_a_id | INTEGER | 数学家A的ID |
| mathematician_b_id | INTEGER | 数学家B的ID |
| relation_type | TEXT | 关系类型（mentor/student/colleague/collaborator） |
| description | TEXT | 关系描述 |
| created_at | TIMESTAMP | 创建时间 |

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 初始化数据库

```bash
python main.py --init
```

### 3. 设置Gemini API密钥

```bash
请在 `common/ai_config.py` 中配置 `api_key`
```

或在运行时通过 `--api-key` 参数指定。

### 4. 运行爬虫

#### 方式1：分阶段执行（推荐）

```bash
# 阶段1: 抓取列表页（a-z）
python main.py --stage1

# 阶段2: 抓取详情页（每次100条）
python main.py --stage2 --limit 100

# 阶段3: AI解析（每次10条，注意限频）
python main.py --stage3 --limit 10
```

#### 方式2：一键执行（测试模式）

```bash
# 只抓取字母a，处理5条
python main.py --all --letters a-a --limit 5
```

### 5. 查看统计

```bash
python main.py --stats
```

## 📖 详细用法

### 阶段1：抓取列表页

```bash
# 抓取所有字母（a-z）
python main.py --stage1

# 只抓取部分字母
python main.py --stage1 --letters a-c

# 只抓取单个字母
python main.py --stage1 --letters a-a
```

### 阶段2：抓取详情页

```bash
# 抓取100条详情页，每次请求间隔2秒
python main.py --stage2 --limit 100 --delay 2.0

# 快速测试，只抓取5条
python main.py --stage2 --limit 5
```

### 阶段3：AI解析

```bash
# 解析10条（每分钟最多15次API调用）
python main.py --stage3 --limit 10 --api-key YOUR_KEY

# 使用环境变量中的API密钥
请在 `common/ai_config.py` 中配置 `api_key`
python main.py --stage3 --limit 10
```

## 🎯 AI Prompt 设计

AI解析使用固定的Prompt模板，输出严格的JSON格式：

```json
{
  "name_cn": "尼尔斯·阿贝尔",
  "gender": "male",
  "country_en": "Norway",
  "country_cn": "挪威",
  "university_en": "University of Christiania",
  "university_cn": "克里斯蒂安尼亚大学",
  "research_areas_en": "algebraic equations;elliptic functions",
  "research_areas_cn": "代数方程;椭圆函数",
  "mentors": [
    {"name": "Bernt Holmboe", "name_cn": "伯恩特·霍姆伯", "relation": "teacher"}
  ],
  "students": [],
  "collaborators": [
    {"name": "August Crelle", "name_cn": "奥古斯特·克雷勒", "relation": "friend"}
  ]
}
```

## ⚙️ 配置说明

### 限流控制

- **阶段2（详情页抓取）**: 默认每次请求间隔2秒，避免对服务器造成压力
- **阶段3（AI解析）**: 每分钟最多15次API调用，自动限流

### 重试机制

- 数据库中记录了 `retry_count` 字段
- 失败的记录状态会标记为 `failed`，并记录 `error_message`
- 可以根据需要重新处理失败的记录

## 📊 数据查询示例

### SQL查询

```sql
-- 查看处理进度
SELECT status, COUNT(*) FROM mathematicians GROUP BY status;

-- 查询已完成的数学家
SELECT name_en, name_cn, country_cn, research_areas_cn
FROM mathematicians
WHERE status = 'completed'
ORDER BY birth_year DESC;

-- 查询19世纪的数学家
SELECT name_en, name_cn, birth_year, death_year
FROM mathematicians
WHERE century = 19 AND status = 'completed';

-- 查询师承关系
SELECT
  a.name_en as mentor,
  b.name_en as student,
  r.description
FROM relations r
JOIN mathematicians a ON r.mathematician_a_id = a.id
JOIN mathematicians b ON r.mathematician_b_id = b.id
WHERE r.relation_type = 'mentor';
```

## 🐛 常见问题

### 1. SSL证书错误

项目已配置跳过SSL验证（`verify=False`），如果仍有问题，可以尝试：

```bash
pip install --upgrade certifi
```

### 2. Gemini API限流

如果遇到 `429 Too Many Requests` 错误，说明调用过快，可以：
- 减少 `--limit` 参数（默认10）
- 等待一段时间后重试

### 3. 数据库锁定

如果遇到 `database is locked` 错误，确保没有其他程序在访问数据库。

## 📝 文件说明

```
.
├── README.md                  # 项目说明文档
├── requirements.txt           # Python依赖
├── database.py                # 数据库操作模块
├── stage1_crawler.py          # 阶段1: 列表页爬虫
├── stage2_crawler.py          # 阶段2: 详情页爬虫
├── stage3_ai_parser.py        # 阶段3: AI解析器
├── main.py                    # 主程序入口
├── test_stage1.py             # 测试阶段1
├── test_stage2.py             # 测试阶段2
├── analysis.md                # 页面格式分析
└── mathematicians.db          # SQLite数据库（运行后生成）
```

## 🔄 后续优化

1. **关系提取**: 完善师承关系和合作关系的提取与关联
2. **图片下载**: 可选下载数学家头像到本地
3. **增量更新**: 支持增量抓取新增的数学家
4. **数据导出**: 导出为JSON/CSV等格式
5. **可视化**: 生成数学家关系图谱
6. **多AI支持**: 支持切换不同的AI模型（Claude、GPT等）

## 📄 许可

本项目仅用于学习和研究目的，数据来源于 [MacTutor History of Mathematics](https://mathshistory.st-andrews.ac.uk/)。
