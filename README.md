# AI 模拟面试与能力提升软件

## 项目简介

本项目是浙江工商大学软件服务外包实验室 2026 新生实训赛题。平台面向计算机相关专业学生，提供岗位化情景模拟、多模态（文字 / 语音）互动面试以及多维度的深度评估反馈。

核心能力：

- **岗位化面试**：内置 Java 后端、Web 前端两套岗位题库与知识库。
- **多模态交互**：支持文字输入、语音输入（ASR）与语音自动播报（TTS），中英文双语。
- **灵活面试配置**：无限模式 / 完全模拟模式、正常 / 严厉风格、初级 / 中级 / 高级 / 不限难度。
- **简历驱动**：上传简历（PDF / Word / TXT）自动提取文本，结合本地知识库生成针对性追问。
- **深度评估报告**：面试结束后从多个维度打分，生成可视化报告（ECharts 雷达图等）与历史记录。
- **账号体系**：注册登录，头像、简历、面试报告按账号持久化，支持跨设备同步。

## 技术栈

- **前端**：Vue 3 + Vite + vue-router + axios + ECharts
- **后端**：FastAPI (Python) + uvicorn + SQLite
- **大模型**：通义千问（阿里云百炼 DashScope，OpenAI 兼容模式）
- **语音交互**：Web Speech API（SpeechRecognition / SpeechSynthesis）
- **简历解析**：pypdf、python-docx
- **检索增强（RAG）**：TF-IDF + 余弦相似度，纯 Python 标准库实现

## 目录结构

```text
├── backend/                        # 后端源代码（何琴）
│   ├── main.py                     # FastAPI 应用、接口、大模型与业务逻辑
│   ├── requirements.txt            # Python 依赖
│   ├── .env                        # 环境变量（ALIYUN_API_KEY，需自行配置）
│   └── interview.db                # SQLite 数据库（运行时生成）
├── frontend/                       # 前端源代码（何琴；面试页Interview的语音播报、语音输入、对话区上下滚动与一键回顶部由陈好负责）
│   ├── src/
│   │   ├── views/                  # 页面：Home / Interview / Report
│   │   ├── components/             # 公共组件
│   │   ├── router/                 # 路由配置
│   │   └── main.js                 # 入口
│   ├── dist/                       # 构建产物（由 npm run build 生成）
│   └── vite.config.js              # Vite 配置（含 /api 开发代理）
├── knowledge_base/                 # 本地知识库与题库（孙恬）
│   ├── questions/                  # 面试题库（JSON + Markdown）
│   ├── knowledge/                  # 分岗位知识库 Markdown（RAG 语料）
│   ├── rag/                        # RAG 检索逻辑（检索器、分词、加载器）
│   └── data/                       # 题库生成脚本
├── docs/                           # 工程开发过程文档（章斯杰）
│   └── （需求分析、方案设计、测试记录等）
└── README.md                       # 项目说明文档
```

提交材料路径说明（按赛题第六章要求）：

1. 项目源代码：见 `backend/` 与 `frontend/` 目录。
2. 本地知识库资料：见 `knowledge_base/` 目录。
3. 工程开发过程文档：见 `docs/` 目录（包含需求分析、方案设计、测试记录等）。
4. Git 远程仓库链接：https://github.com/QH03117/AI.git

## 快速开始

### 1. 配置大模型密钥

在 `backend/.env` 中配置通义千问 API Key：

```text
ALIYUN_API_KEY=你的阿里云百炼APIKey
```

### 2. 安装后端依赖

```bash
cd backend
pip install -r requirements.txt
```

### 3. 构建前端

```bash
cd frontend
npm install
npm run build
```

构建产物位于 `frontend/dist/`，后端启动时会自动托管该目录，前后端可通过同一端口访问。

### 4. 启动服务

```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000
```

浏览器访问 <http://localhost:8000> 即可使用。

### 开发模式（前后端分离调试）

后端仍按上述方式启动；前端另开终端运行：

```bash
cd frontend
npm run dev
```

访问 <http://localhost:5173>。`vite.config.js` 已将 `/api` 请求代理到 `http://127.0.0.1:8000`。

> 本地知识库检索自测：在 `knowledge_base/` 目录下运行 `python -m rag.demo`。

## 面试配置项

| 配置项 | 可选值 | 说明 |
| --- | --- | --- |
| 岗位 `job_type` | `java_backend`、`web_frontend` | 决定题库与知识库方向 |
| 模式 `mode` | `infinite`、`full_mock` | 无限追问 / 完整模拟（有限题量、有限时间） |
| 风格 `style` | `normal`、`strict` | 正常友善 / 严厉高压 |
| 难度 `difficulty` | 初级、中级、高级、不限 | 优先围绕该难度提问 |
| 语言 `lang` | `zh`、`en` | 中英文面试 |

## 主要接口

后端基于 FastAPI，主要接口如下（完整交互文档可在服务启动后访问 `/docs`）：

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | `/api/auth/register` | 用户注册 |
| POST | `/api/auth/login` | 用户登录 |
| GET / POST | `/api/user/preferences/{user_id}` | 读取 / 保存头像偏好 |
| GET | `/api/user/resumes/{user_id}` | 获取用户简历列表 |
| POST | `/api/user/resumes/import` | 迁移旧本地简历 |
| DELETE | `/api/user/resumes/{user_id}/{resume_id}` | 删除简历 |
| POST | `/api/interview/upload-resume` | 上传并解析简历 |
| POST | `/api/interview/start` | 开始面试（生成欢迎语与首题） |
| POST | `/api/interview/chat` | 面试对话 |
| POST | `/api/interview/report` | 生成评估报告 |
| GET | `/api/reports/{user_id}` | 获取历史报告列表 |
| GET | `/api/interview/messages` | 按会话 ID 获取历史对话 |
| GET | `/{full_path:path}` | 托管前端静态页面 |

数据库使用 SQLite（`backend/interview.db`），包含 `users`、`messages`、`user_preferences`、`user_resumes`、`reports` 等表，启动时自动建表并对旧数据做字段迁移。

## 知识库与 RAG

`knowledge_base/` 提供两套岗位（Java 后端、Web 前端）的题库与知识库：

- 题库按题型分为技术知识、项目经历、场景题、行为题四类。
- 知识库按岗位整理技术栈、常见考点与优秀回答范例。
- 后端通过 `rag.retriever.KnowledgeRetriever` 按岗位检索相关片段，拼入大模型 Prompt，实现检索增强生成（RAG）。
- 检索采用 TF-IDF + 余弦相似度，纯 Python 标准库实现，无额外第三方依赖。

题库内容由 `data/build_question_bank.py` 维护；修改题目后重新运行该脚本即可重新生成 JSON 与 Markdown。详见 `knowledge_base/README.md`。

## 注意事项

- **语音功能需安全上下文**：浏览器的语音识别与播报要求页面运行于 HTTPS 或 `localhost`。若通过内网穿透（如 cpolar）以 `http://` 公网地址访问，麦克风与语音播报会被浏览器禁用，请改用其提供的 `https://` 地址分享给访客。
- **语音识别浏览器兼容**：主要支持 Chrome / Edge，Safari 部分支持，Firefox 基本不支持。
- **语音播报依赖系统语音包**：如播报失败，需确认操作系统已安装对应语言（中文）的语音包。
- **大模型调用**：需保证 `ALIYUN_API_KEY` 有效且账户有可用额度，否则面试对话与报告生成会失败。