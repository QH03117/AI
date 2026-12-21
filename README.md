# AI 模拟面试与能力提升软件

## 项目简介

本项目是浙江工商大学软件服务外包实验室 2026 新生实训赛题。平台面向计算机相关专业学生，提供岗位化情景模拟、多模态（文字 / 语音）互动面试以及多维度的深度评估反馈。

核心能力：

- **岗位化面试**：内置 Java 后端、Web 前端两套岗位题库与知识库。
- **多模态交互**：支持文字输入、语音输入（ASR）与语音自动播报（TTS），中英文双语。
- **灵活面试配置**：无限模式 / 完全模拟模式、正常 / 严厉风格、初级 / 中级 / 高级 / 不限难度。
- **简历驱动**：上传简历（PDF / Word / TXT）自动提取文本，结合本地知识库生成针对性追问。
- **深度评估报告**：面试结束后从多个维度打分，生成可视化报告（ECharts 雷达图等），支持展示本次面试对话记录与历史记录。
- **账号体系**：注册登录，头像、简历、面试报告按账号持久化，支持跨设备同步。
- **稳健性设计**：大模型调用自动重试；报告生成防杜撰、防虚高。

## 技术栈

- **前端**：Vue 3 + Vite + vue-router + axios + ECharts
- **后端**：FastAPI (Python) + uvicorn + SQLite
- **大模型**：通义千问（阿里云百炼 DashScope，OpenAI 兼容模式）
- **语音交互**：Web Speech API（SpeechRecognition / SpeechSynthesis）
- **简历解析**：pypdf、python-docx
- **检索增强（RAG）**：TF-IDF + 余弦相似度，纯 Python 标准库实现

## 团队分工

| 成员 | 负责内容 |
| --- | --- |
| **何琴**（队长） | 整体架构与统筹、Git 协作与部署；后端 FastAPI、SQLite 持久化、注册登录、用户偏好/头像/简历接口、阿里云通义千问接入、多轮对话与智能追问、中英文模式、难度与全真模拟模式、简历解析、RAG 集成、严格评分与报告生成；前端工程搭建、双主题与国际化、首页核心逻辑、登录/注册、自定义头像、简历管理、历史报告弹窗、报告页雷达图与报告展示、前后端联调整合。 |
| **陈好** | 前端交互优化：`Home.vue` 简历输入界面美化、历史界面模式选择标签并解决标签引入后的历史记录重复问题、历史对话可删除按钮；`Interview.vue` 语音输入与语音播报、输入框自动换行、非正式退出时自动生成报告、对话区一键回顶/回底；`Report.vue` 展示本次面试历史对话记录。 |
| **孙恬** | 本地知识库与题库构建：`knowledge_base/questions` 题库（JSON / Markdown）、`knowledge_base/knowledge` 分岗位知识库 Markdown、`knowledge_base/rag` 检索模块与题库生成脚本。 |
| **章斯杰** | 工程开发过程文档：需求分析、方案设计、任务记录、测试记录等 `docs/` 材料。 |

## 目录结构

```text
├── backend/                        # 后端源代码（何琴）
│   ├── main.py                     # FastAPI 应用、接口、大模型与业务逻辑
│   ├── requirements.txt            # Python 依赖
│   ├── .env                        # 环境变量（ALIYUN_API_KEY，需自行配置）
│   └── interview.db                # SQLite 数据库（运行时生成）
├── frontend/                       # 前端源代码（何琴，陈好）
│   ├── src/
│   │   ├── views/                  # 页面：Home / Interview / Report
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
│   ├── 需求文档.md
│   ├── 设计文档.md
│   ├── 测试记录.md
│   ├── 任务记录.md
│   └── resumes/                    # 简历样本（含正常样本与异常样本）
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

如首次安装，可执行：

```bash
python -m pip install fastapi uvicorn openai python-dotenv python-multipart pypdf python-docx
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
| 模式 `mode` | `infinite`、`full_mock` | 无限追问 / 全真模拟（30–60 分钟、6–13 题，到达条件后考生回答完当前问题即结束） |
| 风格 `style` | `normal`、`strict` | 正常友善 / 严厉高压 |
| 难度 `difficulty` | 初级、中级、高级、不限 | 优先围绕该难度抽题与追问 |
| 语言 `lang` | `zh`、`en` | 中英文面试；英文模式强制全英文回答，若模型输出中文会自动重试纠正 |

## 主要接口

后端基于 FastAPI，主要接口如下（完整交互文档可在服务启动后访问 `/docs`）：

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | `/api/auth/register` | 用户注册（用户名唯一，重复会报错） |
| POST | `/api/auth/login` | 用户登录 |
| GET | `/api/user/preferences/{user_id}` | 获取用户头像偏好（我的头像 / AI 面试官头像） |
| POST | `/api/user/preferences` | 保存头像偏好 |
| GET | `/api/user/resumes/{user_id}` | 获取用户简历列表 |
| POST | `/api/user/resumes/import` | 迁移旧版本地简历到服务端 |
| DELETE | `/api/user/resumes/{user_id}/{resume_id}` | 删除简历 |
| POST | `/api/interview/upload-resume` | 上传并解析简历（支持关联 user_id 写入数据库） |
| POST | `/api/interview/start` | 开始面试（随机抽题、生成多样化开场白/首题） |
| POST | `/api/interview/chat` | 面试对话（多轮记忆、智能追问、限流重试） |
| POST | `/api/interview/report` | 生成评估报告（严格评分、防杜撰、防虚高、自动重试） |
| GET | `/api/reports/{user_id}` | 获取历史报告列表（含模式/风格/难度标签） |
| GET | `/api/interview/messages` | 按 `session_id` 获取历史对话（用于跨端查看报告对话） |
| GET | `/{full_path:path}` | 托管前端静态页面 |

## 数据库说明

数据库使用 SQLite（`backend/interview.db`），启动时自动建表并对旧数据做字段迁移：

- `users`：账号、密码哈希、创建时间（`username` 唯一）
- `messages`：按 `session_id` 保存面试对话与系统 Prompt/元数据
- `reports`：评估报告，含 `total_score`、`report_json`、`difficulty`、`mode`、`style`
- `user_preferences`：用户头像与 AI 面试官头像偏好
- `user_resumes`：用户上传的简历（`id`、`user_id`、`filename`、`text`、`created_at`）

旧版报告若缺少 `mode / style / difficulty`，启动时会从 `messages` 中的 `system_meta` 自动回填，避免换端登录后标签丢失。

## 知识库与 RAG

`knowledge_base/` 提供两套岗位（Java 后端、Web 前端）的题库与知识库：

- 题库按题型分为技术知识、项目经历、场景题、行为题四类，并带有 `difficulty` 难度字段。
- 知识库按岗位整理技术栈、常见考点与优秀回答范例。
- 后端通过 `rag.retriever.KnowledgeRetriever` 按岗位检索相关片段，拼入大模型 Prompt，实现检索增强生成（RAG）。
- 检索采用 TF-IDF + 余弦相似度，纯 Python 标准库实现，无额外第三方依赖；检索失败时自动回退到内置检索。
- 题库内容由 `data/build_question_bank.py` 维护；修改题目后重新运行该脚本即可重新生成 JSON 与 Markdown。详见 `knowledge_base/README.md`。

## 报告与稳定性设计

- **严格评分规则**：报告 Prompt 明确禁止编造候选人未说过的项目、技术或经历；回答很少、空泛或多次回答“不知道”时相关维度给低分。
- **确定性防虚高**：无有效回答时后端直接返回 0 或 10 分报告；有效回答较少时对总分和各维度做上限校准。
- **自动重试**：报告生成最多重试 3 次并切换模型；聊天接口同样做了限流/异常重试。
- **跨端同步**：头像、简历按账号存入服务端；历史报告对话在本地缺失时会通过 `/api/interview/messages` 从服务端回源。

## 注意事项

- **语音功能需安全上下文**：浏览器的语音识别与播报要求页面运行于 HTTPS 或 `localhost`。若通过内网穿透（如 cpolar）以 `http://` 公网地址访问，麦克风与语音播报会被浏览器禁用，请改用其提供的 `https://` 地址分享给访客。
- **语音识别浏览器兼容**：主要支持 Chrome / Edge，Safari 部分支持，Firefox 基本不支持。
- **语音播报依赖系统语音包**：如播报失败，需确认操作系统已安装对应语言（中文）的语音包。
- **大模型调用**：需保证 `ALIYUN_API_KEY` 有效且账户有可用额度，否则面试对话与报告生成会失败。
- **跨设备登录**：需访问同一个后端地址（本机 8000 端口或同一公网地址），数据库位于后端所在设备；仅打开本机 `localhost` 无法共享账号数据。
