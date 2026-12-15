import os
import re
import json
import time
import sqlite3
import uuid
import hashlib
from pathlib import Path
from datetime import datetime

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from openai import OpenAI
from dotenv import load_dotenv

# ================= 路径与初始化 =================
BACKEND_DIR = Path(__file__).resolve().parent
AI_ROOT = BACKEND_DIR.parent

load_dotenv(dotenv_path=BACKEND_DIR / ".env")

app = FastAPI(title="AI模拟面试后端")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = OpenAI(
    api_key=os.getenv("ALIYUN_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)

# ================= 题库与知识库加载 =================
QUESTION_BANK_PATH = AI_ROOT / "knowledge_base" / "questions" / "question_bank.json"
KNOWLEDGE_DIR = AI_ROOT / "knowledge_base" / "knowledge"

QUESTION_BANK = {"jobs": []}
if QUESTION_BANK_PATH.is_file():
    try:
        QUESTION_BANK = json.loads(QUESTION_BANK_PATH.read_text(encoding="utf-8"))
        print(f"[KB] 已加载题库: {QUESTION_BANK_PATH}")
    except Exception as e:
        print(f"[KB] 题库加载失败: {e}")
else:
    print(f"[KB] 未找到题库: {QUESTION_BANK_PATH}")

KB_DOCS = {}  # job_code -> [{"source": ..., "text": ...}]


def load_kb_docs():
    global KB_DOCS
    KB_DOCS = {}
    for job_code in ("java_backend", "web_frontend"):
        docs = []
        job_dir = KNOWLEDGE_DIR / job_code
        if job_dir.is_dir():
            for name in ("answer_examples.md", "key_points.md", "tech_stack.md"):
                p = job_dir / name
                if p.is_file():
                    docs.append({
                        "source": f"{job_code}/{name}",
                        "text": p.read_text(encoding="utf-8")
                    })
        KB_DOCS[job_code] = docs
    print(f"[KB] 知识库岗位加载: { {k: len(v) for k, v in KB_DOCS.items()} }")


load_kb_docs()


def tokenize(text: str):
    text = text.lower()
    words = re.findall(r"[a-zA-Z0-9_]+", text)
    chinese = re.findall(r"[\u4e00-\u9fff]", text)
    bigrams = ["".join(chinese[i:i + 2]) for i in range(len(chinese) - 1)]
    return set(words + chinese + bigrams)


def retrieve_kb(job_code: str, query: str, top_k: int = 3, max_chars: int = 1600):
    docs = KB_DOCS.get(job_code) or []
    if not docs or not query.strip():
        return []
    q_tokens = tokenize(query)
    if not q_tokens:
        return []

    scored = []
    for doc in docs:
        text = doc["text"]
        raw_chunks = re.split(r"\n(?=##\s)", text)
        chunks = []
        for c in raw_chunks:
            c = c.strip()
            if not c:
                continue
            if len(c) <= 1200:
                chunks.append(c)
            else:
                for i in range(0, len(c), 800):
                    chunks.append(c[i:i + 800])
        for idx, chunk in enumerate(chunks):
            c_tokens = tokenize(chunk)
            overlap = len(q_tokens & c_tokens)
            if overlap > 0:
                scored.append((overlap, doc["source"], idx, chunk))

    scored.sort(key=lambda x: x[0], reverse=True)
    result = []
    used = set()
    total = 0
    for score, source, idx, chunk in scored:
        key = (source, idx)
        if key in used:
            continue
        used.add(key)
        piece = chunk[:max_chars]
        result.append({"source": source, "text": piece, "score": score})
        total += len(piece)
        if len(result) >= top_k or total >= max_chars * 2:
            break
    return result


def get_job_questions(job_code: str):
    for job in QUESTION_BANK.get("jobs", []):
        if job.get("job_code") == job_code:
            return job.get("questions", [])
    return []


def pick_reference_questions(job_code: str, count: int = 4):
    qs = get_job_questions(job_code)
    if not qs:
        # 兜底问题
        if job_code == "web_frontend":
            return [
                {"category": "technical", "difficulty": "初级", "question": "什么是闭包？", "points": "作用域链、内存释放"},
                {"category": "technical", "difficulty": "中级", "question": "事件循环和宏微任务顺序？", "points": "同步、微任务、宏任务"},
            ]
        return [
            {"category": "technical", "difficulty": "初级", "question": "HashMap 底层原理和线程安全问题？", "points": "数组链表红黑树、并发"},
            {"category": "technical", "difficulty": "中级", "question": "线程池核心参数和执行流程？", "points": "核心线程、队列、拒绝策略"},
        ]

    priority = ["technical", "project", "scenario", "behavioral"]
    picked = []
    for cat in priority:
        cat_qs = [q for q in qs if q.get("category") == cat]
        if cat_qs:
            picked.extend(cat_qs[: max(1, count // 2)])
        if len(picked) >= count:
            break
    if len(picked) < count:
        for q in qs:
            if q not in picked:
                picked.append(q)
            if len(picked) >= count:
                break
    return picked[:count]


# ================= 数据库 =================
def init_db():
    conn = sqlite3.connect("interview.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            role TEXT,
            content TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password_hash TEXT,
            created_at TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            session_id TEXT,
            job_type TEXT,
            total_score INTEGER,
            report_json TEXT,
            created_at TEXT
        )
    """)
    conn.commit()
    conn.close()


init_db()


def hash_pwd(pwd: str):
    return hashlib.sha256(pwd.encode()).hexdigest()


def save_message(session_id: str, role: str, content: str):
    conn = sqlite3.connect("interview.db")
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)",
        (session_id, role, content)
    )
    conn.commit()
    conn.close()


def get_history(session_id: str):
    conn = sqlite3.connect("interview.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT role, content FROM messages WHERE session_id = ? ORDER BY id ASC",
        (session_id,)
    )
    rows = cursor.fetchall()
    conn.close()
    return [{"role": row[0], "content": row[1]} for row in rows]


# ================= 请求模型 =================
class StartRequest(BaseModel):
    job_type: str = "java_backend"
    style: str = "normal"
    lang: str = "zh"


class ChatRequest(BaseModel):
    session_id: str
    user_text: str


class AuthRequest(BaseModel):
    username: str
    password: str


# ================= 账号接口 =================
@app.post("/api/auth/register")
async def register(req: AuthRequest):
    username = req.username.strip()
    if not username or not req.password:
        raise HTTPException(status_code=400, detail="账号或密码不能为空")
    conn = sqlite3.connect("interview.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
    if cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=400, detail="用户名已存在")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        "INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
        (username, hash_pwd(req.password), now)
    )
    user_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return {"message": "注册成功", "user": {"id": user_id, "username": username}}


@app.post("/api/auth/login")
async def login(req: AuthRequest):
    username = req.username.strip()
    conn = sqlite3.connect("interview.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, username, password_hash FROM users WHERE username = ?",
        (username,)
    )
    row = cursor.fetchone()
    conn.close()
    if not row or row[2] != hash_pwd(req.password):
        raise HTTPException(status_code=400, detail="用户名或密码错误")
    return {"message": "登录成功", "user": {"id": row[0], "username": row[1]}}


# ================= 面试接口 =================
@app.post("/api/interview/start")
async def start_interview(request: StartRequest):
    session_id = str(uuid.uuid4())
    job_type = request.job_type if request.job_type in ("java_backend", "web_frontend") else "java_backend"
    style = request.style if request.style in ("normal", "strict") else "normal"
    lang = request.lang if request.lang in ("zh", "en") else "zh"

    ref_questions = pick_reference_questions(job_type, 4)
    q_lines = []
    for q in ref_questions:
        q_lines.append(
            f"- [{q.get('category')}/{q.get('difficulty')}] {q.get('question')} | 考点：{q.get('points')}"
        )
    q_text = "\n".join(q_lines)

    kb_hits = retrieve_kb(
        job_type,
        f"{job_type} 核心技术栈 常见面试考点 优秀回答范例",
        top_k=2,
        max_chars=1000
    )
    kb_text = "\n\n".join(f"[{h['source']}]\n{h['text']}" for h in kb_hits)

    lang_rule = "请全程使用英文提问和追问。" if lang == "en" else "请使用中文提问和追问。"

    if style == "strict":
        system_prompt = f"""你是一个极其严厉、高压、快节奏的{job_type}岗位资深面试官。
要求：
1. 语气冷静严肃，不轻易夸奖；候选人回答模糊、背模板或过于浅显时直接指出，并继续深挖底层原理与项目细节。
2. 优先围绕下列题库和考点提问、追问，每次只问一个问题，不要长篇大论：
{q_text}
3. 可参考岗位知识库中的核心考点：
{kb_text}
4. {lang_rule}
5. 当候选人明确表示结束或说再见时结束对话。"""
        welcome_msg = "我是本次面试官。时间有限，请直接开始自我介绍，重点讲你的技术栈和核心项目。"
    else:
        system_prompt = f"""你是一个严格但友善的{job_type}岗位面试官。
请围绕下列岗位题库和考点进行提问和追问，根据候选人回答深挖底层原理；回答不好时适当提示。
每次只问一个问题，不要长篇大论：
{q_text}

可参考岗位知识库：
{kb_text}

{lang_rule}
当候选人明确表示想结束面试时，请结束对话。"""
        welcome_msg = "你好，我是今天的面试官。请先做一个简单的自我介绍。"

    save_message(session_id, "system", system_prompt)
    save_message(
        session_id,
        "system_meta",
        json.dumps({"job_type": job_type, "style": style, "lang": lang}, ensure_ascii=False)
    )
    save_message(session_id, "assistant", welcome_msg)

    return {
        "session_id": session_id,
        "message": welcome_msg
    }


@app.post("/api/interview/chat")
async def chat(request: ChatRequest):
    history = get_history(request.session_id)
    if not history:
        return {"error": "会话不存在", "reply": "会话已失效，请重新开始", "is_finished": True}

    save_message(request.session_id, "user", request.user_text)
    history.append({"role": "user", "content": request.user_text})

    text_lower = request.user_text.strip().lower()
    if (
        "结束" in request.user_text
        or "再见" in request.user_text
        or text_lower in ("end", "bye", "goodbye", "finish", "quit")
    ):
        return {
            "reply": "好的，今天的面试就到这里。正在为你生成评估报告...",
            "is_finished": True
        }

    job_type = "java_backend"
    lang = "zh"
    for m in history:
        if m["role"] == "system_meta":
            try:
                meta = json.loads(m["content"])
                job_type = meta.get("job_type", job_type)
                lang = meta.get("lang", lang)
            except Exception:
                pass
            break

    # 结合最近对话 + 当前回答做 RAG 检索
    last_ai_q = ""
    for m in reversed(history[:-1]):
        if m["role"] == "assistant":
            last_ai_q = m["content"]
            break
    query_for_kb = f"{last_ai_q}\n{request.user_text}"
    kb_hits = retrieve_kb(job_type, query_for_kb, top_k=3, max_chars=1200)
    kb_context = "\n\n".join(f"[{h['source']}]\n{h['text']}" for h in kb_hits)

    # 组装给 LLM 的消息，避免把 system_meta 传进去
    llm_messages = []
    kb_injected = False
    for m in history:
        if m["role"] == "system":
            content = m["content"]
            if kb_context and not kb_injected:
                content += f"\n\n【本轮知识库参考（优秀回答范例/考点）】\n{kb_context}"
                kb_injected = True
            llm_messages.append({"role": "system", "content": content})
        elif m["role"] in ("user", "assistant"):
            llm_messages.append({"role": m["role"], "content": m["content"]})

    if kb_context and not kb_injected:
        llm_messages.insert(0, {
            "role": "system",
            "content": f"【知识库参考】\n{kb_context}"
        })

    try:
        try:
            response = client.chat.completions.create(
                model="qwen-plus",
                messages=llm_messages,
                temperature=0.7,
                max_tokens=220
            )
        except Exception as e:
            if "429" in str(e):
                print("chat 触发限流，等待 3 秒后重试...")
                time.sleep(3)
                response = client.chat.completions.create(
                    model="qwen-turbo",
                    messages=llm_messages,
                    temperature=0.7,
                    max_tokens=220
                )
            else:
                raise e

        ai_reply = response.choices[0].message.content
        save_message(request.session_id, "assistant", ai_reply)
        return {"reply": ai_reply, "is_finished": False}
    except Exception as e:
        print(f"大模型调用报错: {e}")
        return {
            "reply": "抱歉，我刚刚走神了，你能再说一遍吗？",
            "is_finished": False
        }


@app.post("/api/interview/report")
async def generate_report(session_id: str, user_id: int = None, job_type: str = "java_backend"):
    history = get_history(session_id)
    if not history:
        return {"error": "会话不存在"}

    style = "normal"
    lang = "zh"
    for msg in history:
        if msg["role"] == "system_meta":
            try:
                meta = json.loads(msg["content"])
                job_type = meta.get("job_type", job_type)
                style = meta.get("style", style)
                lang = meta.get("lang", lang)
            except Exception:
                pass
            break

    chat_text = ""
    for msg in history:
        if msg["role"] == "user":
            chat_text += f"候选人回答：{msg['content']}\n"
        elif msg["role"] == "assistant":
            chat_text += f"面试官提问：{msg['content']}\n"

    kb_hits = retrieve_kb(job_type, chat_text, top_k=4, max_chars=1000)
    kb_text = "\n\n".join(f"[{h['source']}]\n{h['text']}" for h in kb_hits)

    job_name = "Java 后端开发工程师" if job_type == "java_backend" else "Web 前端开发工程师"
    style_desc = "严厉高压面试" if style == "strict" else "正常面试"
    output_lang_rule = (
        "highlights、weaknesses、suggestions 中的文字请使用英文输出。"
        if lang == "en"
        else "highlights、weaknesses、suggestions 中的文字请使用中文输出。"
    )

    report_prompt = f"""你是一个资深的HR和技术专家。请根据以下{job_name}（{style_desc}）面试对话记录，对候选人进行多维度评估。
必须参考岗位知识库和优秀回答范例，评分要客观、建议要具体可执行。
{output_lang_rule}
请严格返回一个JSON格式的字符串，不要包含任何其他废话（不要出现```json等Markdown标记）。
格式要求：
{{
    "total_score": 0-100的整数,
    "dimensions": {{
        "technical_accuracy": 0-100的整数,
        "knowledge_depth": 0-100的整数,
        "logic": 0-100的整数,
        "job_matching": 0-100的整数
    }},
    "highlights": ["优点1", "优点2"],
    "weaknesses": ["不足1", "不足2"],
    "suggestions": ["具体建议1", "具体建议2"]
}}

岗位知识库参考：
{kb_text}

面试记录如下：
{chat_text}
"""

    def parse_report(json_str):
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            clean_str = json_str.replace("```json", "").replace("```", "").strip()
            return json.loads(clean_str)

    try:
        print("正在生成评估报告...")
        try:
            response = client.chat.completions.create(
                model="qwen-flash",
                messages=[{"role": "user", "content": report_prompt}],
                temperature=0.5,
                max_tokens=600
            )
        except Exception as e:
            if "429" in str(e):
                print("report 触发限流，等待 3 秒后自动重试...")
                time.sleep(3)
                response = client.chat.completions.create(
                    model="qwen-turbo",
                    messages=[{"role": "user", "content": report_prompt}],
                    temperature=0.5,
                    max_tokens=600
                )
            else:
                raise e

        report_json_str = response.choices[0].message.content
        report_data = parse_report(report_json_str)
        print("报告生成成功！")

    except Exception as e:
        return {"error": str(e)}

    if user_id:
        conn = sqlite3.connect("interview.db")
        cursor = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute(
            """
            INSERT INTO reports (user_id, session_id, job_type, total_score, report_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                session_id,
                job_type,
                report_data.get("total_score", 0),
                json.dumps(report_data, ensure_ascii=False),
                now
            )
        )
        conn.commit()
        conn.close()
        print(f"已为用户 {user_id} 保存报告历史")

    return {"report": report_data}


@app.get("/api/reports/{user_id}")
async def get_user_reports(user_id: int):
    conn = sqlite3.connect("interview.db")
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id, job_type, total_score, report_json, created_at
        FROM reports WHERE user_id = ? ORDER BY id DESC
        """,
        (user_id,)
    )
    rows = cursor.fetchall()
    conn.close()
    result = []
    for r in rows:
        try:
            report_obj = json.loads(r[3])
        except Exception:
            report_obj = {}
        result.append({
            "id": r[0],
            "job_type": r[1],
            "total_score": r[2],
            "report": report_obj,
            "created_at": r[4]
        })
    return {"reports": result}


# ================= 托管前端打包文件 =================
dist_dir = AI_ROOT / "frontend" / "dist"
assets_dir = dist_dir / "assets"

if assets_dir.is_dir():
    app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")


@app.get("/{full_path:path}")
async def serve_frontend(full_path: str):
    if full_path.startswith("api/"):
        raise HTTPException(status_code=404, detail="API not found")
    file_path = dist_dir / full_path
    if full_path and file_path.is_file():
        return FileResponse(str(file_path))
    index_path = dist_dir / "index.html"
    if index_path.is_file():
        return FileResponse(str(index_path))
    return {"message": "前端尚未打包，请先在 frontend 目录运行 npm run build"}