# 知识点向量检索系统使用指南

## 概述

本系统使用 Milvus 向量数据库实现知识点的语义匹配，确保试卷结构化时从数据范围内精准筛选知识点，而不是让 AI 自己总结。

## 系统架构

```
CSV 知识点数据 → 向量化 → Milvus 存储 → 题目查询 → 语义检索 → 返回匹配知识点
```

### 核心特性

✅ **严格数据范围**：知识点 100% 来自 CSV 数据，不由 AI 创造
✅ **语义匹配**：通过向量相似度算法自动筛选，不是 LLM 主观判断
✅ **相似度阈值**：可设置阈值过滤不相关知识点（默认 0.5）
✅ **高性能检索**：Milvus 专为向量检索优化，快速准确

## 使用流程

### 步骤 1: 准备知识点数据

确保 CSV 文件格式如下：

```csv
模块主题,知识块,知识标签
第一单元 匀变速直线运动的规律,第1讲　运动的描述,质点、参考系
第一单元 匀变速直线运动的规律,第1讲　运动的描述,位移、路程
第一单元 匀变速直线运动的规律,第1讲　运动的描述,平均速度、瞬时速度
...
```

### 步骤 2: 导入知识点到 Milvus

在 `backend` 目录下运行导入脚本：

```bash
cd backend

# 首次导入（会创建新的 collection）
python scripts/import_knowledge_points.py \
  --csv ../doc/1765174242042物理知识点数据.csv

# 强制重建（如果需要更新数据）
python scripts/import_knowledge_points.py \
  --csv ../doc/1765174242042物理知识点数据.csv \
  --force
```

**导入过程**：
1. 读取 CSV 文件
2. 将每个知识点（模块+知识块+知识标签）向量化
3. 存入 Milvus collection: `knowledge_points`

**预期输出**：
```
开始读取 CSV 文件: ../doc/1765174242042物理知识点数据.csv
✓ 读取完成，共 207 个知识点
开始向量化知识点...
向量化进度: 100%|████████████| 3/3 [00:05<00:00,  1.67s/it]
✓ 向量化完成，有效数据: 207 个
准备插入 207 条数据...
✓✓✓ 成功导入 207 个知识点到 Milvus
```

### 步骤 3: 测试知识点检索

运行测试脚本验证功能：

```bash
# 查看统计信息
python scripts/test_knowledge_point_search.py --stats

# 完整测试（包括检索测试）
python scripts/test_knowledge_point_search.py
```

**测试输出示例**：
```
【测试 1】
题目描述: 一个物体做匀加速直线运动，初速度为零，加速度为2m/s²
------------------------------------------------------------
检索结果 (相似度阈值: 0.5):
  1. 加速度
     相似度: 0.823
     模块: 第一单元 匀变速直线运动的规律
     知识块: 第1讲　运动的描述
  2. 匀变速直线运动推论
     相似度: 0.765
     模块: 第一单元 匀变速直线运动的规律
     知识块: 第2讲　匀变速直线运动的规律与应用
  3. 速度时间公式
     相似度: 0.712
     模块: 第一单元 匀变速直线运动的规律
     知识块: 第2讲　匀变速直线运动的规律与应用
```

### 步骤 4: 使用试卷解析服务

现在 `QuizParserService` 会自动使用 Milvus 检索知识点：

```python
from app.services.quiz_parser import get_quiz_parser

# 初始化解析器
parser = get_quiz_parser()

# 解析试卷（会自动使用 Milvus 检索知识点）
result = parser.parse_quiz(
    file_path="试卷.docx",
    subject="物理",
    exam_title="2025年高三物理模拟试卷"
)

# 查看匹配的知识点
print(result['metadata']['knowledge_points'])
```

## 配置说明

### 相似度阈值调整

在 `backend/app/services/quiz_parser.py:196` 修改阈值：

```python
similarity_threshold = 0.5  # 默认 0.5，范围 0-1
```

**阈值建议**：
- `0.3-0.4`：宽松，匹配更多知识点（可能包含不太相关的）
- `0.5-0.6`：平衡，推荐使用
- `0.7-0.8`：严格，只匹配高度相关的知识点

### 检索数量调整

在 `backend/app/services/quiz_parser.py:190` 修改 `top_k`：

```python
top_k=20,  # 检索前20个最相似的，然后通过阈值过滤
```

## 文件说明

### 新增文件

| 文件路径 | 说明 |
|---------|------|
| `backend/scripts/import_knowledge_points.py` | 知识点导入脚本 |
| `backend/scripts/test_knowledge_point_search.py` | 测试脚本 |
| `doc/KNOWLEDGE_POINT_MILVUS_GUIDE.md` | 本文档 |

### 修改文件

| 文件路径 | 修改内容 |
|---------|---------|
| `backend/app/services/quiz_parser.py` | 修改 `_query_knowledge_points` 方法使用 Milvus |

**关键修改**：
- **quiz_parser.py:15** - 导入 `get_milvus_client`
- **quiz_parser.py:35-37** - 初始化 Milvus 客户端
- **quiz_parser.py:152-222** - 重写知识点检索逻辑

## 对比：旧方案 vs 新方案

| 维度 | 旧方案（MongoDB） | 新方案（Milvus） |
|-----|------------------|-----------------|
| **数据来源** | MongoDB chunks 集合 | CSV 导入的知识点 |
| **匹配方式** | 返回所有知识点给 LLM | 向量语义检索 |
| **准确性** | 依赖 LLM 主观判断 | 算法计算相似度 |
| **可控性** | 低（LLM 可能创造） | 高（严格从数据中选） |
| **性能** | 查询全部后由 LLM 处理 | 向量检索快速精准 |
| **阈值控制** | ✗ 无法设置 | ✓ 可设置相似度阈值 |

## 常见问题

### Q1: 导入失败，提示 Milvus 连接错误

**A**: 检查 Milvus 服务是否启动，以及 `.env` 中的 Milvus 配置：

```bash
MILVUS_HOST=localhost
MILVUS_PORT=19530
MILVUS_USERNAME=root
MILVUS_PASSWORD=Milvus
```

### Q2: 检索不到知识点

**A**: 可能原因：
1. Collection 未创建 → 先运行导入脚本
2. 相似度阈值过高 → 降低阈值（如 0.3）
3. CSV 数据未导入 → 检查导入日志

### Q3: 知识点匹配不准确

**A**: 调整方案：
1. **降低阈值**：从 0.5 降到 0.4 或 0.3
2. **增加 top_k**：从 20 增加到 30 或 50
3. **优化查询文本**：修改 quiz_parser.py:172 的 `content_sample` 长度

### Q4: 如何更新知识点数据

**A**: 重新导入：

```bash
python scripts/import_knowledge_points.py \
  --csv 新的CSV文件.csv \
  --force  # 强制重建
```

### Q5: 可以用于其他学科吗

**A**: 可以！只需：
1. 准备该学科的知识点 CSV
2. 创建新的 collection（修改 `collection_name`）
3. 导入新学科的知识点
4. 在 `quiz_parser.py` 中根据学科选择不同的 collection

## 性能优化建议

1. **批量向量化**：导入时已使用批量 API（batch_size=100）
2. **向量维度**：使用默认的 embedding 模型维度（通常 1024 或 1536）
3. **索引优化**：Milvus 使用 IVF_FLAT 索引，适合中等规模数据
4. **缓存策略**：可以缓存常见题目类型的知识点检索结果

## 监控和日志

查看日志以监控知识点检索：

```bash
# 查看试卷解析日志
tail -f logs/quiz_parser.log | grep "知识点"

# 关键日志：
# - "正在向量化查询文本..."
# - "在 Milvus 中检索知识点..."
# - "从 Milvus 检索到 X 个相关知识点"
# - "匹配知识点: XXX (相似度: 0.XXX)"
```

## 总结

通过使用 Milvus 向量数据库，本系统实现了：

✓ **严格的数据范围控制**：知识点仅来自 CSV 数据
✓ **语义级别的匹配**：不依赖 LLM 主观判断
✓ **灵活的阈值控制**：可根据需求调整精确度
✓ **高性能检索**：快速找到最相关的知识点

完全满足"不要自己总结知识点，而是在查询出来的数据范围内筛选"的需求！




现在你可以这样导入新的化学知识点数据：

# 进入 backend 目录
cd backend

# 导入 Excel 文件（强制重建 collection）
python scripts/import_knowledge_points.py --file ../doc/1765330522040化学知识点数据.xlsx --force

# 或者不强制重建（追加数据）
python scripts/import_knowledge_points.py --file ../doc/1765174242042物理知识点数据.xlsx




# 批量导入多个文件
python scripts/import_knowledge_points.py --file 文件1.xlsx 文件2.xlsx --force

# 单文件导入
python scripts/import_knowledge_points.py --file 文件.xlsx --subject physics

我从mongo 把
original_content

structured_content 两个字段
粘贴到了[original_content.md](original_content.md)
[structured_content.md](structured_content.md)

还是对不上啊

修改:
async def process_quiz(
quiz_id: str,
file_path: str,
subject: str,
exam_title: Optional[str] = None,
use_pdf_mode: bool = False
):
"""
后台处理试卷（结构化提取）
功能

参考 :
[test.py](../backend/uploads/test.py)的代码 
最后输出的images_info.json
output.md




文档结构化处理流程
1. 上传试卷文件
   用户通过 /quiz 接口上传 DOCX/DOC 格式的试卷文件
   系统将文件保存到本地磁盘，并在 MongoDB 中创建试卷记录
   启动后台任务 process_quiz 进行处理
2. 文档解析阶段
   使用 DocumentParserService 解析文档
   支持 DOCX 和 DOC 格式（DOC 会自动转换为 DOCX）
   处理 WMF/EMF 图片格式，将其转换为 PNG
   使用 Docling 提取文档内容，包括文本、公式和图片
   使用 Pix2Text 识别图片中的公式
3. 试卷结构化处理
   由 QuizParserService 类负责，主要包括以下几个步骤：
   3.1 提取试卷标题
   从 Markdown 内容中提取标题（支持1-6级标题）
   如果找不到标题，则使用 LLM 智能提取
   最后降级方案是使用文件名作为标题
   3.2 查询相关知识点
   使用 Milvus 向量检索查询与试卷相关的知识点
   通过 Reranker 模型对候选知识点进行重排和验证
   3.3 内容保护和结构化
   对于较长的文档（超过5000字符）进行分题处理，较短文档整体处理：
   分题处理 (_structurize_quiz_by_questions):
   将所有图片/图表替换为占位符 [[[IMAGE_N]]]
   将所有 LaTeX 公式替换为占位符 [[[LATEX_N]]]
   将试卷按题目分割
   逐题处理，使用轻量级模型进行结构化
   合并所有题目的结果
   还原 LaTeX 占位符和图片占位符
   整体处理 (_structurize_quiz):
   将所有图片/图表替换为占位符 [[[IMAGE_N]]]
   将所有 LaTeX 公式替换为占位符 [[[LATEX_N]]]
   使用大模型进行整体结构化处理
   还原占位符
   3.4 结构化处理规则
   使用 QUIZ_STRUCTURIZER_PROMPT 指导 LLM 进行结构化处理，核心规则包括：
   占位符保护：必须100%保留 [[[IMAGE_N]]] 和 [[[LATEX_N]]] 占位符
   题目结构：
   单选/多选题使用【题干】字段
   简答题（有子题）使用【母题干】+【子题干】格式
   知识点匹配：每道题只选1个最匹配的知识点
   空字段处理：特定字段必须留空
4. 后处理和优化
   自动修正常见错误 (_auto_correct_output)
   为每道题单独检索知识点 (_update_questions_knowledge_points)
   内容完整性验证
5. 结果存储和返回
   将结构化结果保存到 MongoDB
   提供 /quiz/{quiz_id} 接口获取处理结果
   提供 /quiz/{quiz_id}/structured-fields 接口获取结构化字段