import os
import re
import io
import sys
import json
import time
import random
import sqlite3
import uuid
import hashlib
from pathlib import Path
from datetime import datetime

from fastapi import FastAPI, HTTPException, UploadFile, File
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

# ================= 题库与知识库 =================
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

KB_DOCS = {}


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

# ================= 接入队友 RAG =================
KB_ROOT = AI_ROOT / "knowledge_base"
if str(KB_ROOT) not in sys.path:
    sys.path.insert(0, str(KB_ROOT))

try:
    from rag.retriever import KnowledgeRetriever
    retriever = KnowledgeRetriever()
    print(f"[RAG] 已加载检索单元: {len(retriever.chunks)}")
except Exception as e:
    retriever = None
    print(f"[RAG] 加载失败，使用内置检索兜底: {e}")

RESUME_STORE = {}


# ================= 内置检索（兜底） =================
def tokenize(text: str):
    text = text.lower()
    words = re.findall(r"[a-zA-Z0-9_]+", text)
    chinese = re.findall(r"[\u4e00-\u9fff]", text)
    bigrams = ["".join(chinese[i:i + 2]) for i in range(len(chinese) - 1)]
    return set(words + chinese + bigrams)


def retrieve_kb(job_code: str, query: str, top_k: int = 2, max_chars: int = 600):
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
            if len(c) <= 800:
                chunks.append(c)
            else:
                for i in range(0, len(c), 600):
                    chunks.append(c[i:i + 600])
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


def get_kb_context(job_code: str, query: str, top_k: int = 2) -> str:
    if retriever is not None:
        try:
            hits = retriever.search(query, job_type=job_code, top_k=top_k)
            return retriever.build_context(hits, max_items=top_k)
        except Exception as e:
            print(f"[RAG] 检索失败，回退内置检索: {e}")

    kb_hits = retrieve_kb(job_code, query, top_k=top_k, max_chars=600)
    return "\n\n".join(f"[{h['source']}]\n{h['text']}" for h in kb_hits)


# ================= 难度规范化与随机抽题 =================
def normalize_difficulty(val: str) -> str:
    v = (val or "").strip().lower()
    if v in ("", "any", "all", "不限", "随机", "random"):
        return ""
    if v in ("初级", "junior", "primary", "easy", "基础"):
        return "初级"
    if v in ("中级", "intermediate", "middle", "medium"):
        return "中级"
    if v in ("高级", "senior", "advanced", "hard"):
        return "高级"
    return ""


def get_job_questions(job_code: str):
    for job in QUESTION_BANK.get("jobs", []):
        if job.get("job_code") == job_code:
            return job.get("questions", [])
    return []


def pick_reference_questions(job_code: str, count: int = 6, difficulty: str = ""):
    qs = get_job_questions(job_code)
    if not qs:
        return []

    target = normalize_difficulty(difficulty)
    primary_qs = [q for q in qs if q.get("difficulty") == target] if target else qs[:]

    buckets = {"technical": [], "project": [], "scenario": [], "behavioral": []}
    for q in primary_qs:
        buckets.setdefault(q.get("category", "technical"), []).append(q)
    for b in buckets.values():
        random.shuffle(b)

    picked = []
    order = ["technical", "project", "scenario", "behavioral"]
    while len(picked) < count:
        progressed = False
        for cat in order:
            if buckets.get(cat) and len(picked) < count:
                picked.append(buckets[cat].pop())
                progressed = True
        if not progressed:
            break

    # 指定难度题量不足时，用其他难度补足
    if len(picked) < count:
        used_ids = {q.get("id") for q in picked}
        rest = [q for q in qs if q.get("id") not in used_ids]
        if target:
            rest.sort(key=lambda q: 0 if q.get("difficulty") == target else 1)
        random.shuffle(rest)
        for q in rest:
            picked.append(q)
            if len(picked) >= count:
                break

    random.shuffle(picked)
    return picked[:count]


# ================= 简历解析 =================
def extract_resume_text(filename: str, data: bytes) -> str:
    name = (filename or "").lower()
    ext = name.rsplit(".", 1)[-1] if "." in name else ""

    if ext in ("txt", "md", "csv", "json", ""):
        for enc in ("utf-8", "gbk", "gb18030", "latin-1"):
            try:
                return data.decode(enc)
            except Exception:
                continue
        return data.decode("utf-8", errors="ignore")

    if ext == "pdf":
        try:
            try:
                from pypdf import PdfReader
            except ImportError:
                from PyPDF2 import PdfReader
            reader = PdfReader(io.BytesIO(data))
            return "\n".join((p.extract_text() or "") for p in reader.pages)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"PDF解析失败，请先 pip install pypdf，或改用 txt/粘贴文本。{e}")

    if ext == "docx":
        try:
            import docx
            doc = docx.Document(io.BytesIO(data))
            return "\n".join(p.text for p in doc.paragraphs if p.text)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"DOCX解析失败，请先 pip install python-docx，或改用 txt/粘贴文本。{e}")

    for enc in ("utf-8", "gbk", "latin-1"):
        try:
            return data.decode(enc)
        except Exception:
            continue
    return data.decode("utf-8", errors="ignore")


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
            created_at TEXT,
            difficulty TEXT DEFAULT ''
        )
    """)

    # 旧数据库兼容：缺 difficulty 字段自动补上
    cursor.execute("PRAGMA table_info(reports)")
    cols = [row[1] for row in cursor.fetchall()]
    if "difficulty" not in cols:
        cursor.execute("ALTER TABLE reports ADD COLUMN difficulty TEXT DEFAULT ''")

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
    mode: str = "infinite"
    difficulty: str = ""
    resume_id: str = ""
    resume_text: str = ""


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


# ================= 简历上传 =================
@app.post("/api/interview/upload-resume")
async def upload_resume(file: UploadFile = File(...)):
    data = await file.read()
    if len(data) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="简历文件不能超过 5MB")
    text = extract_resume_text(file.filename or "resume.txt", data).strip()
    if not text:
        raise HTTPException(status_code=400, detail="未从简历中识别到文本内容")
    text = text[:6000]
    resume_id = str(uuid.uuid4())
    RESUME_STORE[resume_id] = {"filename": file.filename, "text": text}
    return {
        "resume_id": resume_id,
        "filename": file.filename,
        "text": text,
        "text_preview": text[:300],
        "length": len(text)
    }


# ================= 开始面试 =================
@app.post("/api/interview/start")
async def start_interview(request: StartRequest):
    session_id = str(uuid.uuid4())
    job_type = request.job_type if request.job_type in ("java_backend", "web_frontend") else "java_backend"
    style = request.style if request.style in ("normal", "strict") else "normal"
    lang = request.lang if request.lang in ("zh", "en") else "zh"
    mode = request.mode if request.mode in ("infinite", "full_mock") else "infinite"
    difficulty = normalize_difficulty(request.difficulty)

    resume_text = ""
    if request.resume_id and request.resume_id in RESUME_STORE:
        resume_text = RESUME_STORE[request.resume_id]["text"]
    elif request.resume_text:
        resume_text = request.resume_text.strip()
    resume_text = resume_text[:3500]

    if mode == "full_mock":
        duration_minutes = random.randint(30, 60)
        target_questions = random.randint(6, 13)
    else:
        duration_minutes = 0
        target_questions = 0

    start_time = time.time()

    ref_questions = pick_reference_questions(
        job_type,
        6 if mode == "full_mock" else 5,
        difficulty
    )
    q_lines = [
        f"- [{q.get('category')}/{q.get('difficulty')}] {q.get('question')} | 考点：{q.get('points')}"
        for q in ref_questions
    ]
    q_text = "\n".join(q_lines)

    kb_text = get_kb_context(
        job_type,
        f"{job_type} 核心技术栈 常见面试考点 优秀回答范例 {difficulty}",
        top_k=2
    )

    lang_rule = "请全程使用英文提问和追问。" if lang == "en" else "请使用中文提问和追问。"
    difficulty_rule = (
        f"本次面试难度为「{difficulty}」：请优先围绕该难度的题目提问和追问，控制问题深度不要明显偏难或偏易。"
        if difficulty else "本次面试难度不限。"
    )

    if mode == "full_mock":
        mode_rule = (
            f"本次为「全真模拟面试」：计划总时长约 {duration_minutes} 分钟，最多提问 {target_questions} 个问题（含追问）。"
            "每次只问一个问题。达到目标问题数或时间后，在候选人回答完当前问题后，不要再提出新问题，直接输出简短结束语并结束面试。"
        )
    else:
        mode_rule = "本次为「无限模式」：没有时长和题量限制，请根据候选人的回答持续追问，直到候选人明确要求结束。"

    resume_rule = ""
    if resume_text:
        resume_rule = f"""
候选人上传了简历，请优先结合简历中的项目、技术栈和经历进行针对性提问和深挖，不要只问通用题。简历摘要：
{resume_text}
"""

    if style == "strict":
        system_prompt = f"""你是一个极其严厉、高压、快节奏的{job_type}岗位资深面试官。
要求：
1. 语气冷静严肃，不轻易夸奖；候选人回答模糊、背模板或过于浅显时直接指出并深挖底层原理。
2. 优先围绕下列随机题库和考点提问、追问，每次只问一个问题，不要长篇大论：
{q_text}
3. 可参考岗位知识库考点：
{kb_text}
4. {lang_rule}
5. {mode_rule}
6. {difficulty_rule}
{resume_rule}
7. 候选人明确表示结束时结束对话。"""
        welcome_msg = "我是本次面试官。时间有限，请直接开始自我介绍，重点讲技术栈和核心项目。"
        if resume_text:
            welcome_msg = "我是本次面试官。我看到你上传了简历，请先结合简历简要介绍你自己和最有代表性的项目。"
    else:
        system_prompt = f"""你是一个严格但友善的{job_type}岗位面试官。
请围绕下列随机岗位题库和考点进行提问和追问，根据候选人回答深挖底层原理；回答不好时适当提示。
每次只问一个问题，不要长篇大论：
{q_text}

可参考岗位知识库：
{kb_text}

{lang_rule}
{mode_rule}
{difficulty_rule}
{resume_rule}
当候选人明确表示想结束面试时，请结束对话。"""
        welcome_msg = "你好，我是今天的面试官。请先做一个简单的自我介绍。"
        if resume_text:
            welcome_msg = "你好，我是今天的面试官。我看到你上传了简历，请先结合简历简单介绍你自己和最近的项目。"

    save_message(session_id, "system", system_prompt)
    meta = {
        "job_type": job_type,
        "style": style,
        "lang": lang,
        "mode": mode,
        "difficulty": difficulty,
        "duration_minutes": duration_minutes,
        "target_questions": target_questions,
        "start_time": start_time,
        "resume_text": resume_text,
    }
    save_message(session_id, "system_meta", json.dumps(meta, ensure_ascii=False))
    save_message(session_id, "assistant", welcome_msg)

    return {
        "session_id": session_id,
        "message": welcome_msg,
        "mode": mode,
        "difficulty": difficulty,
        "duration_minutes": duration_minutes,
        "target_questions": target_questions,
    }


# ================= 聊天 =================
@app.post("/api/interview/chat")
async def chat(request: ChatRequest):
    history = get_history(request.session_id)
    if not history:
        return {"error": "会话不存在", "reply": "会话已失效，请重新开始", "is_finished": True}

    save_message(request.session_id, "user", request.user_text)
    history.append({"role": "user", "content": request.user_text})

    text_lower = request.user_text.strip().lower()
    user_end = (
        "结束" in request.user_text
        or "再见" in request.user_text
        or text_lower in ("end", "bye", "goodbye", "finish", "quit")
    )

    meta = {}
    for m in history:
        if m["role"] == "system_meta":
            try:
                meta = json.loads(m["content"])
            except Exception:
                meta = {}
            break

    job_type = meta.get("job_type", "java_backend")
    lang = meta.get("lang", "zh")
    mode = meta.get("mode", "infinite")
    difficulty = meta.get("difficulty", "")
    duration_minutes = meta.get("duration_minutes", 0) or 0
    target_questions = meta.get("target_questions", 0) or 0
    start_time = meta.get("start_time", time.time())

    user_count = sum(1 for m in history if m["role"] == "user")

    if user_end:
        reply = "好的，今天的面试就到这里。正在为你生成评估报告..."
        if lang == "en":
            reply = "Okay, let's end the interview here. I'm generating your evaluation report..."
        return {"reply": reply, "is_finished": True}

    if mode == "full_mock":
        elapsed = time.time() - start_time
        time_up = duration_minutes > 0 and elapsed >= duration_minutes * 60
        count_up = target_questions > 0 and user_count >= target_questions
        if time_up or count_up:
            if lang == "en":
                reply = "We've reached the end of this mock interview. You've completed the current round; I will not ask further questions. I'm generating your report now."
            else:
                reply = "本次模拟面试时间/题量已到。你已经完成当前回答，我不再继续提问，正在为你生成评估报告..."
            return {"reply": reply, "is_finished": True}

    last_ai_q = ""
    for m in reversed(history[:-1]):
        if m["role"] == "assistant":
            last_ai_q = m["content"]
            break

    kb_context = get_kb_context(
        job_type,
        f"{last_ai_q}\n{request.user_text}\n{difficulty}",
        top_k=2
    )

    llm_messages = []
    kb_injected = False
    for m in history:
        if m["role"] == "system":
            content = m["content"]
            if kb_context and not kb_injected:
                content += f"\n\n【本轮知识库参考（简短）】\n{kb_context}"
                kb_injected = True
            llm_messages.append({"role": "system", "content": content})
        elif m["role"] in ("user", "assistant"):
            llm_messages.append({"role": m["role"], "content": m["content"]})

    if kb_context and not kb_injected:
        llm_messages.insert(0, {"role": "system", "content": f"【知识库参考】\n{kb_context}"})

    if difficulty:
        llm_messages.append({
            "role": "system",
            "content": f"当前面试难度为：{difficulty}。请按该难度控制追问深度，不要明显超纲或过于简单。"
        })

    if mode == "full_mock":
        remaining = max(0, target_questions - user_count)
        elapsed = time.time() - start_time
        left_min = max(0, int((duration_minutes * 60 - elapsed) // 60))
        llm_messages.append({
            "role": "system",
            "content": (
                f"当前是第 {user_count} 轮候选人回答。计划最多 {target_questions} 题，"
                f"剩余约 {remaining} 题；剩余时间约 {left_min} 分钟。"
                "请只问一个问题，不要提前结束；若剩余为 0，本轮回答后不再提问。"
            )
        })

    try:
        try:
            response = client.chat.completions.create(
                model="qwen-turbo",
                messages=llm_messages,
                temperature=0.7,
                max_tokens=160
            )
        except Exception as e:
            if "429" in str(e):
                print("chat 触发限流，等待 2 秒后重试...")
                time.sleep(2)
                response = client.chat.completions.create(
                    model="qwen-plus",
                    messages=llm_messages,
                    temperature=0.7,
                    max_tokens=160
                )
            else:
                raise e

        ai_reply = response.choices[0].message.content
        save_message(request.session_id, "assistant", ai_reply)
        return {"reply": ai_reply, "is_finished": False}
    except Exception as e:
        print(f"大模型调用报错: {e}")
        return {"reply": "抱歉，我刚刚走神了，你能再说一遍吗？", "is_finished": False}


# ================= 生成报告 =================
@app.post("/api/interview/report")
async def generate_report(session_id: str, user_id: int = None, job_type: str = "java_backend"):
    history = get_history(session_id)
    if not history:
        return {"error": "会话不存在"}

    meta = {}
    for msg in history:
        if msg["role"] == "system_meta":
            try:
                meta = json.loads(msg["content"])
            except Exception:
                meta = {}
            break

    job_type = meta.get("job_type", job_type)
    style = meta.get("style", "normal")
    lang = meta.get("lang", "zh")
    mode = meta.get("mode", "infinite")
    difficulty = meta.get("difficulty", "")
    resume_text = meta.get("resume_text", "")

    chat_text = ""
    for msg in history:
        if msg["role"] == "user":
            chat_text += f"候选人回答：{msg['content']}\n"
        elif msg["role"] == "assistant":
            chat_text += f"面试官提问：{msg['content']}\n"

    kb_text = get_kb_context(job_type, f"{chat_text}\n{difficulty}", top_k=3)

    job_name = "Java 后端开发工程师" if job_type == "java_backend" else "Web 前端开发工程师"
    style_desc = "严厉高压面试" if style == "strict" else "正常面试"
    mode_desc = "全真模拟面试" if mode == "full_mock" else "无限模式"
    difficulty_desc = f"本次面试难度为{difficulty}。" if difficulty else "本次面试难度不限。"
    output_lang_rule = (
        "highlights、weaknesses、suggestions 中的文字请使用英文输出。"
        if lang == "en"
        else "highlights、weaknesses、suggestions 中的文字请使用中文输出。"
    )
    resume_section = f"\n候选人简历摘要：\n{resume_text[:1500]}\n" if resume_text else ""

    report_prompt = f"""你是一个资深的HR和技术专家。请根据以下{job_name}（{style_desc}，{mode_desc}，{difficulty_desc}）面试对话记录，对候选人进行多维度评估。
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
{resume_section}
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
                model="qwen-turbo",
                messages=[{"role": "user", "content": report_prompt}],
                temperature=0.5,
                max_tokens=550
            )
        except Exception as e:
            if "429" in str(e):
                print("report 触发限流，等待 2 秒后重试...")
                time.sleep(2)
                response = client.chat.completions.create(
                    model="qwen-flash",
                    messages=[{"role": "user", "content": report_prompt}],
                    temperature=0.5,
                    max_tokens=550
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
            INSERT INTO reports (user_id, session_id, job_type, total_score, report_json, created_at, difficulty)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                session_id,
                job_type,
                report_data.get("total_score", 0),
                json.dumps(report_data, ensure_ascii=False),
                now,
                difficulty
            )
        )
        conn.commit()
        conn.close()
        print(f"已为用户 {user_id} 保存报告历史")

    return {"report": report_data, "difficulty": difficulty}


# ================= 历史报告 =================
@app.get("/api/reports/{user_id}")
async def get_user_reports(user_id: int):
    conn = sqlite3.connect("interview.db")
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id, job_type, total_score, report_json, created_at, difficulty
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
            "created_at": r[4],
            "difficulty": r[5] or ""
        })
    return {"reports": result}


# ================= 托管前端 =================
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