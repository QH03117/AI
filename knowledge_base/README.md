# knowledge_base · 岗位题库与知识库

本目录为 AI 模拟面试平台的**本地题库与知识库**（任务一：题库与知识库构建），同时提供基础 RAG 检索逻辑，供后端检索相关考点、面试题与回答范例，拼入大模型 Prompt。

## 目录结构

```text
knowledge_base/
├── README.md                         # 本说明
├── questions/                        # 面试题库
│   ├── question_bank.json            # 机读结构化题库（后端/RAG 直接读取）
│   ├── java_backend.md               # Java 后端题库（人读）
│   └── web_frontend.md               # Web 前端题库（人读）
├── knowledge/                        # Markdown 知识库（RAG 语料）
│   ├── java_backend/
│   │   ├── tech_stack.md             # 核心技术栈
│   │   ├── key_points.md             # 常见面试考点
│   │   └── answer_examples.md         # 优秀回答范例
│   └── web_frontend/
│       ├── tech_stack.md
│       ├── key_points.md
│       └── answer_examples.md
├── rag/                              # 基础 RAG 检索逻辑
│   ├── __init__.py
│   ├── tokenizer.py                  # 轻量分词（英文词 + 中文 bigram）
│   ├── loader.py                     # 知识库 / 题库切片加载
│   ├── retriever.py                  # TF-IDF + 余弦相似度检索器
│   └── demo.py                       # 检索自测示例
├── data/
│   └── build_question_bank.py        # 由结构化数据生成题库 JSON 与 Markdown
└── questions/...
```

## 岗位与题库

当前覆盖两套岗位：

| 岗位代码 `job_code` | 岗位名称 | 说明 |
| --- | --- | --- |
| `java_backend` | Java 后端开发工程师 | 后端接口、数据库、缓存、并发与稳定性 |
| `web_frontend` | Web 前端开发工程师 | 页面实现、交互、性能与兼容性 |

每套岗位题库包含四类题型（`category`）：

| `category` | 含义 | 示例 |
| --- | --- | --- |
| `technical` | 技术知识 | HashMap 底层、事件循环、响应式原理 |
| `project` | 项目经历深挖 | 介绍核心项目、最难问题、性能优化 |
| `scenario` | 场景题 | 接口变慢排查、秒杀防超卖、白屏排查 |
| `behavioral` | 行为题 | 分歧处理、抗压、主动性、求职动机 |

### 题库 JSON 字段（`question_bank.json`）

```json
{
  "jobs": [
    {
      "job_code": "java_backend",
      "job_name": "Java 后端开发工程师",
      "description": "岗位说明",
      "questions": [
        {
          "id": "jb-tech-01",
          "category": "technical",
          "difficulty": "初级",
          "question": "题目",
          "points": "考点",
          "reference": "参考答案要点"
        }
      ]
    }
  ]
}
```

> 题库内容由 `data/build_question_bank.py` 维护；修改题目后重新运行该脚本即可重新生成 JSON 与 Markdown。

## RAG 检索接入

后端（FastAPI）在 `backend/` 中接入示例：

```python
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "knowledge_base"))

from rag.retriever import KnowledgeRetriever

# 启动时初始化一次，复用检索器
retriever = KnowledgeRetriever()

def build_prompt(user_question: str, job_type: str) -> str:
    # 1. 按岗位检索相关考点 / 范例 / 题目
    context = retriever.retrieve_context(user_question, job_type=job_type, top_k=3)
    # 2. 把检索到的本地资料拼入 Prompt，再调用大模型
    return f"参考以下资料回答候选人问题：\n{context}\n\n候选人问题：{user_question}"
```

### 检索器主要接口

- `KnowledgeRetriever()`：加载全部知识库与题库切片。
- `retriever.search(query, job_type=None, doc_type=None, category=None, top_k=3)`：返回命中片段（含 `score`、`content`、`source`、`job_code`、`category` 等）。
- `retriever.build_context(hits, max_items=3)`：把命中片段拼成可注入 Prompt 的上下文文本。
- `retriever.retrieve_context(query, job_type=None, top_k=3)`：直接返回拼接后的上下文文本。

`doc_type` 取值：`knowledge`（知识库）、`question`（题库题目）。

## 本地自测

在 `knowledge_base/` 目录下运行：

```bash
python -m rag.demo
```

会打印各岗位问题的检索命中结果与上下文预览。

## 设计说明

- 检索采用 **TF-IDF + 余弦相似度**，纯 Python 标准库实现，无额外第三方依赖，便于直接部署。
- 中文分词采用单字 + 二元组（bigram），在词表受限的面试题库上匹配稳定；后续可替换为向量 Embedding 检索以提升语义匹配。
- 知识库 Markdown 按段落切片，题库每题一个切片，岗位标签用于面试时按方向过滤。
