# 网页格式分析

## 一、列表页格式分析 (letter-a.html)

### 1. 数学家列表结构
每个数学家的HTML格式如下：
```html
<li><a href="../Aaboe/">Aaboe, Asger</a> (1922 - 2007)</li>
<li><a href="../Abel/">Abel, Niels Henrik</a> (1802 - 1829)</li>
```

**可提取信息：**
- **链接路径**: `../Aaboe/` → 拼接成完整URL: `https://mathshistory.st-andrews.ac.uk/Biographies/Aaboe/`
- **姓名**: `Aaboe, Asger` (格式：姓, 名)
- **年份**: `(1922 - 2007)` (出生年 - 死亡年)
- 在世的数学家格式: `(1945 - )` 只有出生年

### 2. 字母导航
侧边栏提供a-z的导航：
```html
<td><a href="./">A</a></td>
<td><a href="../letter-b/">B</a></td>
<td><a href="../letter-c/">C</a></td>
...
<td><a href="../letter-z/">Z</a></td>
```

**URL规律:**
- A字母: `https://mathshistory.st-andrews.ac.uk/Biographies/letter-a/`
- B字母: `https://mathshistory.st-andrews.ac.uk/Biographies/letter-b/`
- 以此类推...

---

## 二、详情页格式分析 (detail_page_abel.html)

### 1. 基本信息 (Quick Info)

**HTML结构：**
```html
<h1>Niels Henrik Abel</h1>

<dt>Born</dt>
<dd>5 August 1802 <br/> <a href="...">Frindöe (near Stavanger), Norway</a></dd>

<dt>Died</dt>
<dd>6 April 1829 <br/> Froland, Norway</dd>

<dt>Summary</dt>
<dd><span class="markup"><strong>Niels Abel</strong> was a Norwegian mathematician who proved...</span></dd>
```

**可提取信息：**
- 英文全名：`Niels Henrik Abel`
- 出生日期：`5 August 1802`
- 出生地：`Frindöe (near Stavanger), Norway` → 提取国家：Norway
- 死亡日期：`6 April 1829`
- 死亡地：`Froland, Norway`
- 简介：Summary部分的文本

### 2. 图片信息

```html
<img class="biography-thumbnail" src="thumbnail.jpg" alt="Thumbnail of Niels Abel" />
```

**图片URL：** `https://mathshistory.st-andrews.ac.uk/Biographies/Abel/thumbnail.jpg`

### 3. 传记正文 (Biography)

位于 `<div class="col-md-12"><h3>Biography</h3>` 下的 `<span class="markup">` 标签内
- 包含完整的传记文本
- 包含师承关系、合作关系等信息（需要AI解析）

### 4. 参考文献 (References)

```html
<ol name="references">
  <li id="reference-1">...</li>
  <li id="reference-2">...</li>
  ...
</ol>
```

---

## 三、数据提取策略

### 方案1：BeautifulSoup解析（推荐）
```python
from bs4 import BeautifulSoup

# 列表页解析
soup = BeautifulSoup(html, 'html.parser')
items = soup.select('ul li a[href*="../"]')
for item in items:
    name = item.text.strip()
    href = item['href']
    year_text = item.parent.text  # 获取包含年份的文本
```

### 方案2：正则表达式
```python
import re

# 提取列表项
pattern = r'<li><a href="\.\./(.*?)/">(.*?)</a>\s*\((.*?)\)</li>'
matches = re.findall(pattern, html)
```

---

## 四、工作流程建议

### 阶段1：爬取列表页 → 入库（待处理状态）
1. 循环 a-z，抓取所有列表页
2. 解析每个数学家的基本信息：
   - 英文名
   - 出生年-死亡年
   - 详情页URL
3. 存入数据库，状态设为 `pending`（待处理）

### 阶段2：爬取详情页 → 更新原始数据
1. 从数据库读取 `pending` 状态的记录
2. 抓取详情页HTML
3. 提取基本信息（出生地、死亡地、图片URL等）
4. 将完整HTML存入 `raw_html` 字段
5. 状态更新为 `pending_ai`（待AI解析）

### 阶段3：AI解析 → 结构化数据
1. 从数据库读取 `pending_ai` 状态的记录
2. 将 Biography 部分文本喂给 Gemini
3. 使用固定Prompt让AI输出JSON格式：
   ```json
   {
     "name_cn": "尼尔斯·阿贝尔",
     "birth_death_cn": "1802-1829",
     "country": "挪威",
     "country_cn": "挪威",
     "university": "University of Christiania",
     "university_cn": "克里斯蒂安尼亚大学",
     "research_areas": "algebraic equations, elliptic functions",
     "research_areas_cn": "代数方程、椭圆函数",
     "mentors": [...],
     "students": [...],
     "collaborators": [...]
   }
   ```
4. 解析JSON，更新数据库
5. 状态更新为 `completed`（已完成）

---

## 五、注意事项

1. **限频控制**: 每分钟15次AI调用，需要实现限流器
2. **错误处理**: 网络错误、解析错误需要重试机制
3. **数据清洗**: 年份可能格式不一致（如 "1802 BC"）
4. **关系提取**: 师承关系、合作关系需要AI仔细解析
5. **图片下载**: 可选，是否下载图片到本地