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

# AI 模拟面试与能力提升软件 · 任务记录

- 记录人：章斯杰
- 项目周期：2026-12-10 ～ 2026-12-23（首次提交 2026-12-10）
- 仓库：https://github.com/QH03117/AI.git
- 说明：本记录反映团队实际任务拆分、阶段进度、Git 协作与提交记录、问题与迭代，作为工程开发过程材料提交。提交数据取自仓库 Git 历史（与 GitKraken 提交图一致），截至 2026-12-21。

## 1. 团队角色与分工

| 成员 | 角色 | 主要任务 |
| --- | --- | --- |
| 何琴 | 队长 / 全栈核心 | 架构与统筹、Git 与部署；后端 FastAPI、SQLite、账号、偏好/头像、简历接口、通义千问接入、多轮追问、中英文、难度与全真模式、RAG 集成、严格评分与报告重试；前端工程、双主题/i18n、首页核心、登录注册、头像、简历管理、历史弹窗、报告页雷达图与展示、整体联调 |
| 陈好 | 前端交互 | 首页简历输入界面美化、历史模式标签与去重；面试页语音输入/播报、输入框自动换行、非正式退出生成报告、回顶/回底；报告页本次对话记录展示 |
| 孙恬 | 知识库 / 题库 | 双岗位题库 JSON/Markdown、分岗位知识库 Markdown、RAG 检索器与题库生成脚本 |
| 章斯杰 | 过程文档 / 测试 | 需求分析、方案设计、任务记录、测试记录等 docs 材料、PPT |

## 2. 任务拆分总表

| 编号 | 任务 | 负责人 | 主要产出 | 状态 |
| --- | --- | --- | --- | --- |
| T01 | Git 仓库、目录结构、README 骨架、分支规划 | 何琴 | GitHub 仓库、backend/frontend/knowledge_base/docs、feature 分支 | 已完成 |
| T02 | 双岗位题库与四类题型、difficulty 字段 | 孙恬 | questions/question_bank.json、java_backend.md、web_frontend.md | 已完成 |
| T03 | 分岗位知识库 Markdown | 孙恬 | knowledge/java_backend、web_frontend 三份文档 | 已完成 |
| T04 | RAG 检索器与分词/加载器 | 孙恬 | rag/loader.py、retriever.py、tokenizer.py、demo.py | 已完成 |
| T05 | FastAPI 后端骨架、CORS、静态托管 | 何琴 | backend/main.py、requirements.txt | 已完成 |
| T06 | SQLite 表结构与旧数据迁移 | 何琴 | users/messages/reports/user_preferences/user_resumes | 已完成 |
| T07 | 注册/登录与用户名唯一校验 | 何琴 | /api/auth/register、/api/auth/login | 已完成 |
| T08 | 用户偏好/自定义头像接口与前端弹窗 | 何琴 | /api/user/preferences、Home.vue 头像弹窗 | 已完成 |
| T09 | 简历上传解析、按账号列表、迁移导入、删除 | 何琴 | upload-resume、user/resumes 系列接口、简历管理弹窗 | 已完成 |
| T10 | 面试开始、随机抽题、多样化开场白/首题 | 何琴 | /api/interview/start | 已完成 |
| T11 | 多轮对话、上下文记忆、智能追问 | 何琴 | /api/interview/chat、system_meta | 已完成 |
| T12 | 严厉/正常风格、初级/中级/高级难度 | 孙恬 + 何琴 | Prompt 与抽题策略、前端配置 | 已完成 |
| T13 | 无限/全真模拟模式、倒计时与自动收尾 | 何琴 | mode 配置、duration/target_questions、面试页计时器 | 已完成 |
| T14 | 中英文模式与英文强制纠错 | 何琴 | lang 配置、中文检测重试 | 已完成 |
| T15 | 四维评估报告、防杜撰、防虚高校准 | 何琴 | /api/interview/report、评分规则与上限校准 | 已完成 |
| T16 | 报告失败重试与前端恢复 | 何琴 | 3 次重试、失败解除结束锁、可再次结束 | 已完成 |
| T17 | 历史报告查询、本地/远端合并去重 | 何琴 + 陈好 | /api/reports/{uid}、历史标签、去重逻辑 | 已完成 |
| T18 | 跨端对话回源 | 何琴 | /api/interview/messages、报告页回源 | 已完成 |
| T19 | 首页双主题与中英文 | 何琴 | 星空/多巴胺、i18n 字典 | 已完成 |
| T20 | 首页简历输入界面美化 | 陈好 | Home.vue 简历上传区样式 | 已完成 |
| T21 | 历史模式标签与重复问题修复 | 陈好 | 模式/风格/难度标签、去重 | 已完成 |
| T22 | 面试页语音输入 ASR 与 TTS 播报 | 陈好 | Web Speech API、播报开关、重播 | 已完成 |
| T23 | 输入框自动换行/自动增高 | 陈好 | textarea 自适应、Enter 发送 | 已完成 |
| T24 | 非正式退出/新建对话自动生成报告 | 陈好 | 退出前结算、新建前结算 | 已完成 |
| T25 | 对话区回顶/回底 | 陈好 | 浮动按钮与滚动监听 | 已完成 |
| T26 | 报告页雷达图与四维展示 | 何琴 | ECharts 雷达图、维度卡、总分 | 已完成 |
| T27 | 报告页本次对话记录展示 | 陈好 | chat-history 区域 | 已完成 |
| T28 | 需求文档 PRD | 章斯杰 | docs/需求文档.md | 已完成 |
| T29 | 设计文档 | 章斯杰  | docs/设计文档.md | 已完成 |
| T30 | 测试记录与缺陷清单 | 章斯杰 | docs/测试记录.md | 已完成 |
| T31 | 部署与公网访问方案 | 何琴 | 单端口 8000 托管、cpolar 方案 | 已完成 |
| T32 | 答辩稿、PPT 大纲、个人陈述 | 全员 | 答辩材料 | 收尾中 |

## 3. 阶段进度记录

### 阶段一：基建与最小闭环
- 何琴首次提交（Initial commit），12.13 完成项目结构重构与 README；建立 GitHub 仓库、目录结构与分支规范；解决 Git 分支错位、rebase 误选、合并冲突问题；将 `.env`、`interview.db`、`__pycache__` 加入 `.gitignore`。
- 何琴完成 FastAPI 骨架、CORS、SQLite 建表、开始/聊天/报告三个最小接口（`d7fc0f8` 接入 LLM、`c9e4e78` 多维评估接口），跑通通义千问 API。
- 陈好提交面试页语音合成、语音识别与对话历史（`2079afa`），开启前端语音交互分支。
- 孙恬完成首批题库与知识库文档、基础 RAG 检索（`041c9b1`），扩充题库至 63 题、100 题（`e878095`、`40ccd58`）。
- 章斯杰完成需求文档、设计文档、测试记录模板（12.19 集中提交）。
- 里程碑：文本版面试闭环可运行。

### 阶段二：多轮追问与知识库
- 何琴接入队友 RAG 检索器，失败回退内置关键词检索；实现 system_meta 保存岗位/模式/风格/难度/语言/简历摘要。
- 何琴接入难度抽题、严厉/正常风格、中英文模式，增加模型调用重试。
- 孙恬完成双岗位题库扩充与知识库补齐。
- 陈好完成面试页语音输入、TTS、输入框换行、回顶/回底等交互优化。
- 里程碑：双岗位、难度、风格、中英文、多轮追问可用。

### 阶段三：评估报告与防虚高
- 何琴完成四维评估报告接口，加入严格评分规则、无有效回答 0/10 分、有效回答过少上限校准、JSON 校验与 3 次重试。
- 何琴完成报告页 ECharts 雷达图与报告展示、历史报告合并去重、跨端对话回源。
- 陈好完成报告页本次对话记录展示、简历输入界面美化、历史标签去重。
- 章斯杰完成测试记录初稿，覆盖强/弱/不匹配/异常输入/账号边界等场景。
- 里程碑：评估报告、历史回看、跨端同步可用；测试记录形成。

### 阶段四：稳定性、材料与答辩准备
- 全员完成答辩稿与 PPT 大纲、个人贡献记录；组织成员准备个人陈述。
- 全员复核 Git 仓库、README 路径、演示脚本与录屏备份。
- 里程碑：功能闭环与过程材料基本齐全，可演示、可答辩。

## 4. Git 协作与提交记录

> 数据来源：仓库 Git 历史（与 GitKraken 提交图一致），统计截至 2026-12-21。

### 4.1 分支结构

采用 `main` 主干 + 功能分支协作，功能完成后经 Pull Request 合并回 `main`：

| 分支 | 用途 | 主要贡献者 |
| --- | --- | --- |
| `main` | 主干，集成与发布 | 何琴 |
| `feature/backend-llm` | FastAPI、大模型接入、账号/头像/简历、模式与难度、评分报告 | 何琴 |
| `feature/frontend-voice` | 语音输入/播报、输入框换行、对话区交互 | 陈好 |
| `feature/he-frontend-report` | 首页/面试页/报告页前端、主题与报告展示 | 何琴 |
| `feature/knowledge-base` | 题库、知识库 Markdown、RAG 检索 | 孙恬 |
| `feature/docs-testing` | 需求/设计/测试文档、README | 章斯杰 |

### 4.2 提交统计

- 累计 **96 次提交**：**57 次功能/修复提交** + **39 次合并提交**。
- 共合并 **32 个 Pull Request**（PR #1–#32），无未合并 PR。
- 提交时间跨度：2026-12-10（首次提交 `986a178`）～ 2026-12-21（最近一次合并 `c64f1b6`，PR #32）。

| 成员 | Git 作者名 | 提交数（不含合并） | 主要提交内容 |
| --- | --- | --- | --- |
| 何琴 | `QH` / `QH03117` | 44 | 仓库初始化、FastAPI/LLM 接入、账号头像简历、模式难度、评分报告、部署与联调 |
| 陈好 | `CH` | 5 | 语音合成/识别、对话历史、输入框 textarea 自适应与 Markdown、TTS 配置 |
| 孙恬 | `blade261` | 3 | 题库扩充（63→100 题）、分岗位知识库、基础 RAG 检索 |
| 章斯杰 | `schiden` | 5 | 需求分析与设计文档、测试记录、README 完善 |


### 4.3 关键提交节点

| 日期 | 提交 | 说明 |
| --- | --- | --- |
| 12-10 | `986a178` | Initial commit |
| 12-13 | `75b7fb9` | 重构项目结构、更新 README 与团队分工 |
| 12-13 | `d7fc0f8` / `c9e4e78` | 接入 LLM、多维评估报告接口与限流重试 |
| 12-14 | `2079afa` | 语音合成/识别与对话历史（陈好） |
| 12-14 | `9494317` | 用户认证、严厉风格、报告持久化 |
| 12-15 | `041c9b1` / `40ccd58` | 题库与知识库、RAG 检索、题库扩充至 100 题（孙恬） |
| 12-15 | `06a24d9` / `1efd120` | 托管前端构建产物、敏感文件移出版本库 |
| 12-16 | `0585187` / `7e228b6` | 无限/完全模拟两种模式、严厉/温和风格 |
| 12-17 | `7e686bf` / `c2af13a` | 难度设置与 RAG 融入；历史/报告详情/TTS 增强（陈好） |
| 12-18 | `49357d1` / `fcdd318` | 登录注册与跨端同账号修复、头像自定义 |
| 12-19 | `a9b3a89` / `e054e19` | 报告页回顶/回底、开场白去重、语音与历史同步修复 |
| 12-19 | `01e2fa1` / `70e0c65` | 测试记录、需求分析与设计文档（章斯杰） |
| 12-20 | `0d975c4` / `2525fa7` | 合并 `feature/docs-testing`，分支同步合并 |
| 12-21 | `17de5e7` | 合并 `feature/backend-llm` |
| 12-21 | `c64f1b6` | 合并 `feature/frontend-voice`，材料对齐收尾 |


## 5. 问题与解决记录

| 问题 | 处理 | 状态 |
| --- | --- | --- |
| Git 分支错位、PR 冲突、rebase 误用 | 切回 main Pull，Merge 方式解决冲突，统一 PR 合并 | 已解决 |
| `.env`/数据库/缓存误入工作区 | 加入 `.gitignore`，敏感文件不入库，清理缓存文件 | 已解决 |
| DeepSeek 与阿里云 Key/BaseURL 混用 401 | 统一使用阿里云 DashScope 兼容接口与 ALIYUN_API_KEY | 已解决 |
| 阿里云 429 限流 | 自动等待、重试、切换模型；报告最多 3 次重试 | 已解决 |
| 报告虚高/杜撰 | 严格评分 Prompt、无有效回答 0/10 分、字数/题数上限校准 | 已解决/持续优化 |
| 英文模式输出中文 | 检测中文自动重试，仍失败返回英文兜底句 | 已解决 |
| 换电脑无法登录/用户名重复 | 恢复真实注册登录接口，username 唯一，数据按 user_id 存取 | 已解决 |
| 公网加载慢 | 前端 build 后由 FastAPI 单端口托管，只穿透 8000 | 已解决 |
| 简历解析依赖缺失 | 安装 python-multipart、pypdf、python-docx | 已解决 |
| 超长文本/异常输入 | 输入框限高；异常返回友好占位；测试记录列出改进项 | 部分解决/列为待办 |
| PDF 简历未实测、上传类型校验不足 | 测试记录如实记录，列为后续迭代 | 待办 |
| 弱密码、无前端路由守卫、历史本地未按账号隔离 | 测试记录如实记录，列为后续迭代 | 待办 |

## 6. 待办与后续迭代

- Token/JWT 鉴权与细粒度越权校验。
- 服务端删除报告接口与报告导出。
- PDF 简历补测、上传扩展名/MIME/文件头校验。
- 弱密码校验、前端路由守卫。
- 输入字数上限与计数提示、i18n 补全。
- 四维评分独立性与匹配度兜底优化。
- 管理员后台与题库/Prompt 可视化编辑。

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
