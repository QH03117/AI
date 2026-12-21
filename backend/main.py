import os, re, io, sys, json, time, random, sqlite3, uuid, hashlib
from pathlib import Path
from datetime import datetime
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from openai import OpenAI
from dotenv import load_dotenv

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
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    timeout=30.0,
)

# ===== 题库与知识库 =====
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
                    docs.append({"source": f"{job_code}/{name}", "text": p.read_text(encoding="utf-8")})
        KB_DOCS[job_code] = docs
    print(f"[KB] 知识库岗位加载: { {k: len(v) for k, v in KB_DOCS.items()} }")

load_kb_docs()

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

def tokenize(text: str):
    text = text.lower()
    words = re.findall(r"[a-zA-Z0-9_]+", text)
    chinese = re.findall(r"[\u4e00-\u9fff]", text)
    bigrams = ["".join(chinese[i:i+2]) for i in range(len(chinese)-1)]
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
        raw_chunks = re.split(r"\n(?=##\s)", doc["text"])
        chunks = []
        for c in raw_chunks:
            c = c.strip()
            if not c:
                continue
            if len(c) <= 800:
                chunks.append(c)
            else:
                for i in range(0, len(c), 600):
                    chunks.append(c[i:i+600])
        for idx, chunk in enumerate(chunks):
            overlap = len(q_tokens & tokenize(chunk))
            if overlap > 0:
                scored.append((overlap, doc["source"], idx, chunk))
    scored.sort(key=lambda x: x[0], reverse=True)
    result, used, total = [], set(), 0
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

# ===== 数据库与默认游客用户 =====
def hash_pwd(pwd: str):
    return hashlib.sha256(pwd.encode()).hexdigest()

def init_db():
    conn = sqlite3.connect("interview.db")
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT, role TEXT, content TEXT)")
    cursor.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, password_hash TEXT, created_at TEXT)")
    cursor.execute("""CREATE TABLE IF NOT EXISTS user_preferences (
        user_id INTEGER PRIMARY KEY, user_avatar TEXT DEFAULT '', ai_avatar TEXT DEFAULT '')""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS user_resumes (
        id TEXT PRIMARY KEY, user_id INTEGER NOT NULL, filename TEXT NOT NULL,
        text TEXT NOT NULL, created_at TEXT)""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, session_id TEXT, job_type TEXT,
        total_score INTEGER, report_json TEXT, created_at TEXT, difficulty TEXT DEFAULT '',
        mode TEXT DEFAULT '', style TEXT DEFAULT '',
        resume_id TEXT DEFAULT '', resume_filename TEXT DEFAULT '')""")
    cursor.execute("PRAGMA table_info(reports)")
    cols = [r[1] for r in cursor.fetchall()]
    if "difficulty" not in cols:
        cursor.execute("ALTER TABLE reports ADD COLUMN difficulty TEXT DEFAULT ''")
    if "mode" not in cols:
        cursor.execute("ALTER TABLE reports ADD COLUMN mode TEXT DEFAULT ''")
    if "style" not in cols:
        cursor.execute("ALTER TABLE reports ADD COLUMN style TEXT DEFAULT ''")
    if "resume_id" not in cols:
        cursor.execute("ALTER TABLE reports ADD COLUMN resume_id TEXT DEFAULT ''")
    if "resume_filename" not in cols:
        cursor.execute("ALTER TABLE reports ADD COLUMN resume_filename TEXT DEFAULT ''")
    # 兼容旧数据：用会话元数据回填模式/风格/难度/简历信息，避免换端登录后标签丢失
    old_rows = cursor.execute(
        """SELECT id, session_id FROM reports
           WHERE mode IS NULL OR mode = ''
              OR style IS NULL OR style = ''
              OR resume_filename IS NULL OR resume_filename = ''"""
    ).fetchall()

    for report_id, sid in old_rows:
        meta = {}
        meta_row = cursor.execute(
            "SELECT content FROM messages WHERE session_id = ? AND role = 'system_meta' ORDER BY id ASC LIMIT 1",
            (sid,),
        ).fetchone()

        if meta_row and meta_row[0]:
            try:
                parsed = json.loads(meta_row[0])
                if isinstance(parsed, dict):
                    meta = parsed
            except Exception:
                meta = {}

        cursor.execute(
            """UPDATE reports SET mode = ?, style = ?,
               difficulty = CASE WHEN difficulty IS NULL OR difficulty = '' THEN ? ELSE difficulty END,
               resume_id = CASE WHEN resume_id IS NULL OR resume_id = '' THEN ? ELSE resume_id END,
               resume_filename = CASE WHEN resume_filename IS NULL OR resume_filename = '' THEN ? ELSE resume_filename END
               WHERE id = ?""",
            (
                meta.get("mode", ""),
                meta.get("style", ""),
                meta.get("difficulty", ""),
                meta.get("resume_id", ""),
                meta.get("resume_filename", ""),
                report_id,
            ),
        )
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        "INSERT OR IGNORE INTO users (id, username, password_hash, created_at) VALUES (1, 'guest', ?, ?)",
        (hash_pwd("guest"), now)
    )
    conn.commit()
    conn.close()

init_db()

def save_message(session_id: str, role: str, content: str):
    conn = sqlite3.connect("interview.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)", (session_id, role, content))
    conn.commit()
    conn.close()

def get_history(session_id: str):
    conn = sqlite3.connect("interview.db")
    cursor = conn.cursor()
    cursor.execute("SELECT role, content FROM messages WHERE session_id = ? ORDER BY id ASC", (session_id,))
    rows = cursor.fetchall()
    conn.close()
    return [{"role": r[0], "content": r[1]} for r in rows]

@app.get("/api/interview/messages")
async def get_interview_messages(session_id: str):
    """跨端查看历史报告时，从服务端取回该会话的面试对话。"""
    history = get_history(session_id)
    messages = [
        {"role": "user" if m["role"] == "user" else "ai", "content": m["content"]}
        for m in history
        if m["role"] in ("user", "assistant")
    ]
    return {"messages": messages}

def clean_ai_reply(text: str) -> str:
    if not text:
        return text
    text = re.sub(
        r"\[(?:technical|project|scenario|behavioral)\s*/\s*(?:初级|中级|高级|junior|mid|senior|easy|medium|hard)[^\]]*\]\s*",
        "",
        text,
        flags=re.I,
    )
    text = re.sub(r"^\s*\[[^\]\n]{1,40}\]\s*", "", text)
    return text.strip()

def sanitize_history(history):
    cleaned = []
    for m in history:
        role = m.get("role")
        content = (m.get("content") or "").strip()
        if role not in ("user", "assistant") or not content:
            continue
        if role == "assistant" and ("走神" in content or "got distracted" in content.lower()):
            continue
        if role == "user" and cleaned and cleaned[-1]["role"] == "user" and cleaned[-1]["content"].strip() == content:
            continue
        cleaned.append({"role": role, "content": content})
    return cleaned

def build_welcome_msg(lang: str, style: str, has_resume: bool, ref_questions: list) -> str:
    """多样化开场白/第一问：不再固定只问自我介绍或技术栈，且不出现“上传”"""
    q0 = ""
    if ref_questions:
        q0 = (ref_questions[0].get("question") or "").strip()
        q0 = re.sub(r"\s+", " ", q0)
        # 方案B：英文模式不直接拼接中文题干，改由后续 LLM 用英文重述考点
        if lang == "en" and re.search(r"[\u4e00-\u9fff]", q0):
            q0 = ""

    if lang == "en":
        if style == "strict":
            pool = []
            if q0:
                pool.extend([
                    f"I am today's interviewer. Time is limited, let's skip the small talk and start directly: {q0}",
                    f"I am today's interviewer. First question: {q0}",
                    f"I am today's interviewer. We'll save the resume talk for later — let's start with fundamentals: {q0}",
                ])
            if has_resume:
                pool.extend([
                    "I am today's interviewer. I've reviewed your resume. Pick the single most important project on it and tell me only your module and the hardest technical issue in under one minute.",
                    "I am today's interviewer. Time is tight — what was the toughest problem in your resume projects, and how did you locate and fix it?",
                    "I am today's interviewer. Let's focus on real work: choose one core module you actually built and explain the flow and key design.",
                ])
            else:
                pool.extend([
                    "I am today's interviewer. Let's skip the generic intro: tell me about the hardest technical problem you solved recently — context, how you located it, and the result.",
                    "I am today's interviewer. Be direct: pick a project or tech area you know best, and tell me what you actually did and what broke.",
                    "I am today's interviewer. Quick question: what do you consider your biggest technical weakness, and why?",
                    "I am today's interviewer. Time is limited. Which tech stack are you most familiar with, and what have you actually built with it?",
                ])
            return random.choice(pool)

        pool = []
        if q0:
            pool.extend([
                f"Hello, I am today's interviewer. Let's jump right in: {q0}",
                f"Hello and welcome. Let's start with a concrete one: {q0}",
                f"Hi, I am today's interviewer. We'll skip the formal intro — first question: {q0}",
            ])
        if has_resume:
            pool.extend([
                "Hello, I am today's interviewer. I've seen your resume — you can start with the project you know best, or tell me your main technical focus.",
                "Hello and welcome. I've looked at your resume; no long speech needed — just give me your background and what you're recently working on or studying.",
                "Hello, I am today's interviewer. I have reviewed your resume. Let's start with your most representative project — which part did you own?",
            ])
        else:
            pool.extend([
                "Hello, I am today's interviewer. Could you briefly introduce yourself, focusing on the tech direction you're learning or working on?",
                "Hello and welcome. I am today's interviewer. Let's chat: what's your main technical direction and what interests you?",
                "Hi, I am today's interviewer. Could you spend one minute telling me about your background and what you've built?",
                "Hello, I am today's interviewer. Let's begin directly: what tech stack are you most comfortable with, and what have you used it for?",
            ])
        return random.choice(pool)

    # 中文
    if style == "strict":
        pool = []
        if q0:
            pool.extend([
                f"我是本次面试官。时间有限，我们跳过寒暄，直接进入正题：{q0}",
                f"我是今天的面试官。直接问第一个问题：{q0}",
                f"我是本次面试官。简历和背景稍后再说，先看基本功：{q0}",
            ])
        if has_resume:
            pool.extend([
                "我是本次面试官。简历我已经看过了，时间有限，直接挑你简历里最核心的一个项目，只讲你负责的模块和技术难点，1分钟内讲完。",
                "我是今天的面试官。时间紧凑，不聊虚的：你在简历项目里遇到过最棘手的问题是什么？怎么定位和解决的？",
                "我是本次面试官。先看实战能力：挑一个你真正写过的核心模块，说说整体流程和关键设计。",
            ])
        else:
            pool.extend([
                "我是本次面试官。时间有限，先不按套路自我介绍：说说你最近一次遇到并解决的技术难题，背景、定位过程和结果讲清楚。",
                "我是今天的面试官。直接一点：挑一个你最有把握的技术点或项目，告诉我你具体做了什么、遇到什么问题。",
                "我是本次面试官。先聊个实在的：你觉得自己的技术短板在哪里？为什么这么说？",
                "我是本次面试官。时间比较紧，直接说：你最熟悉的技术栈是什么，以及用它实际做过什么？",
            ])
        return random.choice(pool)

    pool = []
    if q0:
        pool.extend([
            f"你好，我是今天的面试官。我们直接开始吧：{q0}",
            f"你好，欢迎参加面试。先聊一个具体问题：{q0}",
            f"你好，我是本次面试官。我们跳过客套，先看第一个问题：{q0}",
        ])
    if has_resume:
        pool.extend([
            "你好，我是今天的面试官。我已经看到你的简历了，你可以先挑一个最熟悉的项目简单说说，或者直接说说你的技术方向。",
            "你好，欢迎参加面试。简历我已经看过了，不用太长，先说说你的背景和最近在做/学什么。",
            "你好，我是本次面试官。简历我已经了解了，我们先从你最有代表性的项目聊起吧，你负责了哪部分？",
        ])
    else:
        pool.extend([
            "你好，我是今天的面试官。请先简单介绍一下自己，重点说说你最近在学或做的技术方向。",
            "你好，欢迎参加面试。我是今天的面试官，先随便聊聊：你目前主要的技术方向和兴趣是什么？",
            "你好，我是负责今天面试的面试官。可以先花一分钟介绍一下你的背景和做过的事情吗？",
            "你好，我是今天的面试官。我们直接开始：你最熟悉的技术栈是什么，平时用它做过什么？",
        ])
    return random.choice(pool)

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

class PreferencesRequest(BaseModel):
    user_id: int
    user_avatar: dict = {}
    ai_avatar: dict = {}

class ResumeImportItem(BaseModel):
    id: str
    filename: str
    text: str
    created_at: str = ""

class ResumeImportRequest(BaseModel):
    user_id: int
    resumes: list[ResumeImportItem] = []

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

@app.get("/api/user/preferences/{user_id}")
async def get_user_preferences(user_id: int):
    conn = sqlite3.connect("interview.db")
    row = conn.execute(
        "SELECT user_avatar, ai_avatar FROM user_preferences WHERE user_id = ?", (user_id,)
    ).fetchone()
    conn.close()
    parse = lambda v: json.loads(v) if v else None
    return {
        "user_avatar": parse(row[0]) if row else None,
        "ai_avatar": parse(row[1]) if row else None,
    }

@app.post("/api/user/preferences")
async def save_user_preferences(req: PreferencesRequest):
    if not req.user_id:
        return {"message": "已保存到本地"}
    conn = sqlite3.connect("interview.db")
    conn.execute(
        """INSERT INTO user_preferences (user_id, user_avatar, ai_avatar) VALUES (?, ?, ?)
           ON CONFLICT(user_id) DO UPDATE SET user_avatar = excluded.user_avatar, ai_avatar = excluded.ai_avatar""",
        (req.user_id, json.dumps(req.user_avatar, ensure_ascii=False), json.dumps(req.ai_avatar, ensure_ascii=False)),
    )
    conn.commit()
    conn.close()
    return {"message": "保存成功"}

@app.get("/api/user/resumes/{user_id}")
async def get_user_resumes(user_id: int):
    conn = sqlite3.connect("interview.db")
    rows = conn.execute(
        "SELECT id, filename, text, created_at FROM user_resumes WHERE user_id = ? ORDER BY created_at DESC, rowid DESC",
        (user_id,),
    ).fetchall()
    conn.close()
    return {"resumes": [
        {"id": r[0], "filename": r[1], "text": r[2], "created_at": r[3] or ""}
        for r in rows
    ]}

@app.post("/api/user/resumes/import")
async def import_user_resumes(req: ResumeImportRequest):
    """把旧版本只存在浏览器本地的简历迁移到服务端。"""
    if not req.user_id:
        return {"message": "已跳过"}
    conn = sqlite3.connect("interview.db")
    for r in req.resumes:
        if not r.id or not r.text:
            continue
        conn.execute(
            """INSERT OR IGNORE INTO user_resumes (id, user_id, filename, text, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (r.id, req.user_id, r.filename, r.text, r.created_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
    conn.commit()
    conn.close()
    return {"message": "导入成功"}

@app.delete("/api/user/resumes/{user_id}/{resume_id}")
async def delete_user_resume(user_id: int, resume_id: str):
    conn = sqlite3.connect("interview.db")
    conn.execute("DELETE FROM user_resumes WHERE user_id = ? AND id = ?", (user_id, resume_id))
    conn.commit()
    conn.close()
    RESUME_STORE.pop(resume_id, None)
    return {"message": "删除成功"}

@app.post("/api/interview/upload-resume")
async def upload_resume(file: UploadFile = File(...), user_id: int = Form(0)):
    data = await file.read()
    if len(data) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="简历文件不能超过 5MB")
    text = extract_resume_text(file.filename or "resume.txt", data).strip()
    if not text:
        raise HTTPException(status_code=400, detail="未从简历中识别到文本内容")
    text = text[:6000]
    resume_id = str(uuid.uuid4())
    RESUME_STORE[resume_id] = {"filename": file.filename, "text": text}
    if user_id:
        conn = sqlite3.connect("interview.db")
        conn.execute(
            "INSERT INTO user_resumes (id, user_id, filename, text, created_at) VALUES (?, ?, ?, ?, ?)",
            (resume_id, user_id, file.filename, text, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
        conn.commit()
        conn.close()
    return {
        "resume_id": resume_id,
        "filename": file.filename,
        "text": text,
        "text_preview": text[:300],
        "length": len(text),
    }

# ===== 开始面试（英文模式强制英文） =====
@app.post("/api/interview/start")
async def start_interview(request: StartRequest):
    session_id = str(uuid.uuid4())
    job_type = request.job_type if request.job_type in ("java_backend", "web_frontend") else "java_backend"
    style = request.style if request.style in ("normal", "strict") else "normal"
    lang = request.lang if request.lang in ("zh", "en") else "zh"
    mode = request.mode if request.mode in ("infinite", "full_mock") else "infinite"
    difficulty = normalize_difficulty(request.difficulty)

    resume_text = ""
    resume_filename = ""
    if request.resume_id:
        if request.resume_id in RESUME_STORE:
            resume_text = RESUME_STORE[request.resume_id]["text"]
            resume_filename = RESUME_STORE[request.resume_id].get("filename", "") or ""
        else:
            conn = sqlite3.connect("interview.db")
            row = conn.execute(
                "SELECT text, filename FROM user_resumes WHERE id = ?",
                (request.resume_id,),
            ).fetchone()
            conn.close()
            if row:
                resume_text = row[0]
                resume_filename = row[1] or ""
    if not resume_text and request.resume_text:
        resume_text = request.resume_text.strip()
    resume_text = resume_text[:3500]
    has_resume = bool(resume_text)

    if mode == "full_mock":
        duration_minutes = random.randint(30, 60)
        target_questions = random.randint(6, 13)
    else:
        duration_minutes = 0
        target_questions = 0

        start_time = time.time()
        ref_questions = pick_reference_questions(job_type, 6 if mode == "full_mock" else 5, difficulty)

        if lang == "en":
            # 方案B：中文题库只作为考点参考，不直接把中文题干当英文题输出
            q_lines = []
            for q in ref_questions:
                question = (q.get("question") or "").strip()
                points = (q.get("points") or "").strip()
                if re.search(r"[\u4e00-\u9fff]", question) or re.search(r"[\u4e00-\u9fff]", points):
                    q_lines.append(f"- Topic/knowledge point (Chinese reference only): {points or question}")
                else:
                    q_lines.append(f"- Reference question: {question} | Points: {points}")
            q_text = "\n".join(q_lines)
        else:
            q_lines = [f"- {q.get('question')} | 考点：{q.get('points')}" for q in ref_questions]
            q_text = "\n".join(q_lines)

        kb_text = get_kb_context(job_type, f"{job_type} 核心技术栈 常见面试考点 优秀回答范例 {difficulty}", top_k=2)

    if lang == "en":
        mode_rule = (
            f"This is a Full Mock Interview: total duration about {duration_minutes} minutes, at most {target_questions} questions including follow-ups. Ask one question at a time. When the target count or time is reached, after the candidate answers the current question, do NOT ask more questions; output a brief closing sentence and end."
            if mode == "full_mock"
            else "This is Infinite Mode: no time or question limit. Keep following up until the candidate explicitly asks to end."
        )
        diff_en = {"初级": "junior", "中级": "intermediate", "高级": "senior"}.get(difficulty, difficulty)
        diff_rule = f"The interview difficulty is '{diff_en}'. Focus on questions of this difficulty." if difficulty else ""
        resume_rule = f"Candidate resume summary:\n{resume_text}" if resume_text else ""
        style_rule = (
            "You are an extremely strict, high-pressure, fast-paced senior interviewer. Do not praise easily; if answers are vague or memorized, point it out and dig into fundamentals."
            if style == "strict"
            else "You are a strict but friendly interviewer. Follow up based on the candidate's answers and dig into fundamentals; give hints when needed."
        )
        system_prompt = f"""{style_rule}
Target role: {job_type}.
CRITICAL: You MUST conduct the entire interview in English. Always reply in English only. Do not output Chinese characters under any circumstances.
The reference question bank and knowledge reference below may be in Chinese. They are for TOPIC/KNOWLEDGE POINT REFERENCE ONLY. You MUST understand them and translate/rephrase them into natural English before asking. If no English version exists, create an equivalent English question covering the same knowledge point. NEVER copy Chinese text into your reply.
Reference question bank / knowledge points:
{q_text}

Knowledge reference:
{kb_text}

{mode_rule}
{diff_rule}
{resume_rule}
Ask only one question at a time. Do NOT output category/difficulty tags like [project/初级] or [technical/Junior] in your reply. Keep the reply complete and concise. If the first message already asked a question from the bank, do NOT repeat it; follow up based on the candidate's answer. When the candidate says end/bye, end the interview."""
    else:
        mode_rule = (
            f"本次为全真模拟面试：计划总时长约 {duration_minutes} 分钟，最多提问 {target_questions} 个问题（含追问）。每次只问一个问题。达到目标问题数或时间后，在候选人回答完当前问题后，不要再提出新问题，直接输出简短结束语并结束面试。"
            if mode == "full_mock"
            else "本次为无限模式：没有时长和题量限制，请根据候选人的回答持续追问，直到候选人明确要求结束。"
        )
        diff_rule = f"本次面试难度为「{difficulty}」，请优先围绕该难度的题目提问和追问。" if difficulty else "本次面试难度不限。"
        resume_rule = f"候选人提供了简历，请优先结合简历中的项目、技术栈和经历进行针对性提问和深挖。简历摘要：\n{resume_text}" if resume_text else ""
        if style == "strict":
            system_prompt = f"""你是一个极其严厉、高压、快节奏的{job_type}岗位资深面试官。
要求：
1. 语气冷静严肃，不轻易夸奖；候选人回答模糊、背模板时直接指出并深挖底层原理。
2. 优先围绕下列随机题库和考点提问、追问，每次只问一个问题：
{q_text}
3. 可参考岗位知识库：
{kb_text}
4. 请使用中文提问和追问。提问时不要输出 [project/初级]、[technical/初级] 等分类或难度前缀标签；每次只问一个问题，回复完整简洁，避免输出被截断。如果开场白里已经问了某道题，不要重复问，直接根据候选人回答追问。
5. {mode_rule}
6. {diff_rule}
{resume_rule}
7. 候选人明确表示结束时结束对话。"""
        else:
            system_prompt = f"""你是一个严格但友善的{job_type}岗位面试官。
请围绕下列随机岗位题库和考点进行提问和追问，根据候选人回答深挖底层原理；回答不好时适当提示。
每次只问一个问题，回复完整简洁，避免输出被截断：
{q_text}

可参考岗位知识库：
{kb_text}

请使用中文提问和追问。提问时不要输出 [project/初级]、[technical/初级] 等分类或难度前缀标签。如果开场白里已经问了某道题，不要重复问，直接根据候选人回答追问。
{mode_rule}
{diff_rule}
{resume_rule}
当候选人明确表示想结束面试时，请结束对话。"""

    welcome_msg = build_welcome_msg(lang, style, has_resume, ref_questions)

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
        "resume_id": request.resume_id or "",
        "resume_filename": resume_filename,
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

# ===== 聊天 =====
@app.post("/api/interview/chat")
async def chat(request: ChatRequest):
    history = get_history(request.session_id)
    if not history:
        return {"error": "会话不存在", "reply": "会话已失效，请重新开始", "is_finished": True}

    history_with_user = history + [{"role": "user", "content": request.user_text}]

    text_lower = request.user_text.strip().lower()
    user_end = (
        "结束" in request.user_text
        or "再见" in request.user_text
        or text_lower in ("end", "bye", "goodbye", "finish", "quit")
    )

    meta = {}
    for m in history_with_user:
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
    user_count = sum(1 for m in history_with_user if m["role"] == "user")

    if user_end:
        reply = (
            "Okay, let's end the interview here. Generating your evaluation report..."
            if lang == "en"
            else "好的，今天的面试就到这里。正在为你生成评估报告..."
        )
        save_message(request.session_id, "user", request.user_text)
        save_message(request.session_id, "assistant", reply)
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
            save_message(request.session_id, "user", request.user_text)
            save_message(request.session_id, "assistant", reply)
            return {"reply": reply, "is_finished": True}

    last_ai_q = ""
    for m in reversed(history_with_user[:-1]):
        if m["role"] == "assistant":
            last_ai_q = m["content"]
            break
    kb_context = get_kb_context(job_type, f"{last_ai_q}\n{request.user_text}\n{difficulty}", top_k=2)

    llm_messages, kb_injected = [], False
    for m in history_with_user:
        if m["role"] == "system":
            content = m["content"]
            if kb_context and not kb_injected:
                if lang == "en":
                    content += f"\n\n[Knowledge reference for this turn (brief; may be in Chinese, use as reference only and reply in English)]\n{kb_context}"
                else:
                    content += f"\n\n【本轮知识库参考（简短）】\n{kb_context}"
                kb_injected = True
            llm_messages.append({"role": "system", "content": content})
        elif m["role"] in ("user", "assistant"):
            llm_messages.append({"role": m["role"], "content": m["content"]})
    if kb_context and not kb_injected:
        if lang == "en":
            llm_messages.insert(0, {"role": "system", "content": f"[Knowledge reference (may be in Chinese; reference only, reply in English)]\n{kb_context}"})
        else:
            llm_messages.insert(0, {"role": "system", "content": f"【知识库参考】\n{kb_context}"})

        if difficulty:
            if lang == "en":
                diff_en = {"初级": "junior", "中级": "intermediate", "高级": "senior"}.get(difficulty, difficulty)
                llm_messages.append({
                    "role": "system",
                    "content": f"Current interview difficulty: {diff_en}. Control the depth of follow-up questions accordingly."
                })
            else:
                llm_messages.append({
                    "role": "system",
                    "content": f"当前面试难度为：{difficulty}。请按该难度控制追问深度。"
                })

        if lang == "en":
            llm_messages.append({
                "role": "system",
                "content": "CRITICAL: You MUST reply strictly in English only. Do not use any Chinese characters. Reference question bank/knowledge may be in Chinese; understand it and express your question in English."
            })
            llm_messages.append({
                "role": "system",
                "content": "Ask only ONE question at a time. Keep the reply complete and concise within a reasonable length. Do NOT output category/difficulty tags like [project/初级] or [technical/Junior]. Reply strictly in English."
            })
        else:
            llm_messages.append({
                "role": "system",
                "content": "每次只问一个问题，回复完整简洁，控制在合理长度内；不要输出 [project/初级]、[technical/初级] 等分类或难度标签。"
            })

    if mode == "full_mock":
        remaining = max(0, target_questions - user_count)
        elapsed = time.time() - start_time
        left_min = max(0, int((duration_minutes * 60 - elapsed) // 60))
        if lang == "en":
            llm_messages.append({
                "role": "system",
                "content": f"This is round {user_count} of the candidate's answers. Planned max {target_questions} questions, about {remaining} remaining; about {left_min} minutes left. Ask only one question; if remaining is 0, do not ask another question after this round. Reply in English only."
            })
        else:
            llm_messages.append({
                "role": "system",
                "content": f"当前第 {user_count} 轮候选人回答。计划最多 {target_questions} 题，剩余约 {remaining} 题；剩余约 {left_min} 分钟。只问一个问题；若剩余为 0，本轮回答后不再提问。"
            })

    def call_llm(msgs):
        last_err = None
        model_cycle = ["qwen-turbo", "qwen-plus", "qwen-turbo"]
        for i, model in enumerate(model_cycle):
            try:
                return client.chat.completions.create(
                    model=model,
                    messages=msgs,
                    temperature=0.7,
                    max_tokens=600,
                )
            except Exception as e:
                last_err = e
                print(f"[chat] LLM {model} 调用失败（第 {i + 1} 次）: {e}")
                time.sleep(1.5)
        raise last_err

    try:
        response = call_llm(llm_messages)
        ai_reply = response.choices[0].message.content or ""
        if lang == "en" and re.search(r"[\u4e00-\u9fff]", ai_reply):
            print("English mode reply contained Chinese, retrying...")
            retry_msgs = llm_messages + [{"role": "system", "content": "Rewrite strictly in English. No Chinese characters."}]
            response = call_llm(retry_msgs)
            ai_reply = response.choices[0].message.content or ""
            if re.search(r"[\u4e00-\u9fff]", ai_reply):
                ai_reply = "Could you please elaborate on your answer in English?"

        ai_reply = clean_ai_reply(ai_reply)
        if not ai_reply:
            ai_reply = "请继续你的回答。" if lang == "zh" else "Please continue."

        save_message(request.session_id, "user", request.user_text)
        save_message(request.session_id, "assistant", ai_reply)
        return {"reply": ai_reply, "is_finished": False}
    except Exception as e:
        print(f"大模型调用报错: {e}")
        return {
            "reply": "Sorry, I got distracted. Could you repeat that?" if lang == "en" else "抱歉，我刚刚走神了，你能再说一遍吗？",
            "is_finished": False,
            "is_error": True,
        }

# ===== 生成报告（严格防杜撰/防虚高） =====
def save_report_db(user_id, session_id, job_type, report_data, difficulty,
                   mode="", style="", resume_id="", resume_filename=""):
    if not user_id:
        return None, None
    conn = sqlite3.connect("interview.db")
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        """INSERT INTO reports (user_id, session_id, job_type, total_score, report_json,
        created_at, difficulty, mode, style, resume_id, resume_filename)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            user_id,
            session_id,
            job_type,
            int(report_data.get("total_score", 0)),
            json.dumps(report_data, ensure_ascii=False),
            now,
            difficulty,
            mode,
            style,
            resume_id,
            resume_filename,
        ),
    )
    report_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return report_id, now

@app.post("/api/interview/report")
async def generate_report(session_id: str, user_id: int = 1, job_type: str = "java_backend"):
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
    resume_id = meta.get("resume_id", "")
    resume_filename = meta.get("resume_filename", "")

    clean_hist = sanitize_history(history)
    raw_user_msgs = [m["content"] for m in clean_hist if m["role"] == "user"]

    meaningless_tokens = ("不知道", "不会", "不清楚", "没学过", "不了解", "没做过", "pass", "idk", "no idea", "i don't know")
    valid_user_msgs = [
        t for t in raw_user_msgs
        if len(t) >= 6 and not any(tok in t.lower() for tok in meaningless_tokens)
    ]
    total_user_chars = sum(len(t) for t in valid_user_msgs)

    if not valid_user_msgs:
        if lang == "en":
            report_data = {
                "total_score": 0 if not raw_user_msgs else 10,
                "dimensions": {"technical_accuracy": 0, "knowledge_depth": 0, "logic": 0, "job_matching": 0},
                "highlights": ["No valid answers provided."],
                "weaknesses": [
                    "The candidate did not answer the interview questions or only gave meaningless replies.",
                    "No project experience or technical details were demonstrated.",
                ],
                "suggestions": [
                    "Please answer the interviewer's questions with specific technical details before generating a report.",
                    "Prepare a concise self-introduction and 1-2 core projects with technical challenges.",
                ],
            }
        else:
            report_data = {
                "total_score": 0 if not raw_user_msgs else 10,
                "dimensions": {"technical_accuracy": 0, "knowledge_depth": 0, "logic": 0, "job_matching": 0},
                "highlights": ["暂无可评价的有效回答"],
                "weaknesses": [
                    "候选人未回答面试问题，或仅给出无意义的简短回复",
                    "未体现项目经历、技术细节和岗位匹配能力",
                ],
                "suggestions": [
                    "请先针对面试官的问题给出具体、完整的回答后再生成报告",
                    "准备一段自我介绍和 1-2 个核心项目，梳理技术难点与解决方案",
                ],
            }
        report_id, now = save_report_db(
            user_id, session_id, job_type, report_data,
            difficulty, mode, style, resume_id, resume_filename
        )
        return {"report": report_data, "difficulty": difficulty, "id": report_id, "created_at": now}

    chat_text = ""
    for msg in clean_hist:
        if msg["role"] == "user":
            chat_text += f"候选人回答：{msg['content']}\n"
        elif msg["role"] == "assistant":
            chat_text += f"面试官提问：{msg['content']}\n"

    kb_text = get_kb_context(job_type, f"{chat_text}\n{difficulty}", top_k=3)

    job_name = "Java Backend Engineer" if job_type == "java_backend" else "Web Frontend Engineer"
    job_name_zh = "Java 后端开发工程师" if job_type == "java_backend" else "Web 前端开发工程师"
    style_desc = "Strict high-pressure" if style == "strict" else "Normal"
    mode_desc = "Full Mock" if mode == "full_mock" else "Infinite"
    resume_section = f"\nCandidate Resume Summary:\n{resume_text[:1500]}\n" if resume_text else ""
    resume_section_zh = f"\n候选人简历摘要：\n{resume_text[:1500]}\n" if resume_text else ""

    if lang == "en":
        strict_eval_rule = """
Strict scoring rules (MUST follow):
1. Evaluate ONLY based on what the candidate actually said. NEVER fabricate projects, technologies, experiences, or answers not mentioned by the candidate.
2. If the candidate answered very few questions, gave vague/irrelevant answers, or repeatedly said "I don't know", give low scores. Do NOT inflate scores.
3. Score reference:
   - No answer / completely wrong / no valid content: total 0-20
   - Few answers / shallow / clearly incomplete: total 21-50
   - Basically correct with some details: total 51-75
   - Accurate, deep, with project and principle support: total 76-100
4. Highlights must only extract what the candidate actually said. If no obvious highlight, write "No obvious highlights yet".
"""
        report_prompt = f"""You are a senior HR and technical expert. Evaluate the candidate for the {job_name} role ({style_desc}, {mode_desc}, difficulty: {difficulty or 'Any'}) based on the interview transcript.
{strict_eval_rule}
Return ONLY a valid JSON string without any markdown/code fences:
{{
  "total_score": integer 0-100,
  "dimensions": {{
    "technical_accuracy": integer 0-100,
    "knowledge_depth": integer 0-100,
    "logic": integer 0-100,
    "job_matching": integer 0-100
  }},
  "highlights": ["..."],
  "weaknesses": ["..."],
  "suggestions": ["..."]
}}
All text in highlights/weaknesses/suggestions MUST be in English.
Knowledge reference:
{kb_text}
{resume_section}
Interview transcript:
{chat_text}
"""
    else:
        strict_eval_rule = """
【严格评分规则（必须遵守）】
1. 只能根据候选人实际回答的内容评估，严禁编造候选人没有说过的项目、技术、经历或答案。
2. 如果候选人回答很少、空泛、答非所问或多次回答“不知道”，相关维度必须给低分，禁止给出虚高分数。
3. 评分参考：
   - 未回答/完全错误/无有效内容：总分 0-20
   - 回答较少、较浅或明显不完整：总分 21-50
   - 基本正确、有一定细节：总分 51-75
   - 回答准确深入、有项目与原理支撑：总分 76-100
4. highlights 只能提炼候选人真实表达过的内容；如果没有明显亮点，请写“暂无明显亮点”。
"""
        report_prompt = f"""你是一个资深的HR和技术专家。请根据以下{job_name_zh}（{style_desc}，{mode_desc}，难度：{difficulty or '不限'}）面试对话记录，对候选人进行多维度评估。
{strict_eval_rule}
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
{resume_section_zh}
面试记录如下：
{chat_text}
"""

    def parse_report(json_str):
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            clean_str = json_str.replace("```json", "").replace("```", "").strip()
            return json.loads(clean_str)

    def validate_report(data):
        if not isinstance(data, dict):
            return False
        if "total_score" not in data or "dimensions" not in data:
            return False
        dims = data.get("dimensions")
        if not isinstance(dims, dict):
            return False
        for k in ("technical_accuracy", "knowledge_depth", "logic", "job_matching"):
            if k not in dims:
                return False
        for k in ("highlights", "weaknesses", "suggestions"):
            if not isinstance(data.get(k), list):
                return False
        return True

    report_data = None
    last_error = None
    models = ["qwen-turbo", "qwen-plus", "qwen-flash"]

    for attempt in range(3):
        try:
            print(f"正在生成评估报告...（第 {attempt + 1} 次）")
            model_name = models[attempt % len(models)]
            response = client.chat.completions.create(
                model=model_name,
                messages=[{"role": "user", "content": report_prompt}],
                temperature=0.3,
                max_tokens=650,
            )
            parsed = parse_report(response.choices[0].message.content)
            if validate_report(parsed):
                report_data = parsed
                break
            else:
                last_error = "模型返回的报告 JSON 结构不完整"
                print(f"[report] 第 {attempt + 1} 次结构不完整，准备重试...")
        except Exception as e:
            last_error = e
            print(f"[report] 第 {attempt + 1} 次生成失败: {e}")
            if "429" in str(e):
                time.sleep(2)
            else:
                time.sleep(1)

    if report_data is None:
        return {
            "error": "评估报告生成异常，请重试",
            "detail": str(last_error),
            "retryable": True,
        }

    try:
        report_data["total_score"] = max(0, min(100, int(report_data.get("total_score", 0))))
        dims = report_data.get("dimensions") or {}
        for k in ("technical_accuracy", "knowledge_depth", "logic", "job_matching"):
            dims[k] = max(0, min(100, int(dims.get(k, 0))))
        report_data["dimensions"] = dims

        def clamp_report(max_total, max_dim):
            report_data["total_score"] = min(report_data["total_score"], max_total)
            for k in report_data["dimensions"]:
                report_data["dimensions"][k] = min(report_data["dimensions"][k], max_dim)

        if len(valid_user_msgs) <= 1 or total_user_chars < 40:
            clamp_report(30, 35)
        elif len(valid_user_msgs) <= 2 and total_user_chars < 100:
            clamp_report(50, 55)

        if not isinstance(report_data.get("highlights"), list) or not report_data["highlights"]:
            report_data["highlights"] = ["No obvious highlights yet"] if lang == "en" else ["暂无明显亮点"]
        if not isinstance(report_data.get("weaknesses"), list) or not report_data["weaknesses"]:
            report_data["weaknesses"] = ["Insufficient answers"] if lang == "en" else ["回答内容不足"]
        if not isinstance(report_data.get("suggestions"), list) or not report_data["suggestions"]:
            report_data["suggestions"] = ["Answer more questions with details"] if lang == "en" else ["多结合项目细节完整回答问题"]
    except Exception as e:
        print(f"报告校准异常: {e}")

    report_id, now = save_report_db(
        user_id, session_id, job_type, report_data,
        difficulty, mode, style, resume_id, resume_filename
    )
    return {"report": report_data, "difficulty": difficulty, "id": report_id, "created_at": now}

@app.get("/api/reports/{user_id}")
async def get_user_reports(user_id: int):
    conn = sqlite3.connect("interview.db")
    cursor = conn.cursor()
    cursor.execute(
        """SELECT id, session_id, job_type, total_score, report_json, created_at,
        difficulty, mode, style, resume_id, resume_filename
        FROM reports WHERE user_id = ? ORDER BY id DESC""",
        (user_id,),
    )
    rows = cursor.fetchall()
    conn.close()
    result = []
    for r in rows:
        try:
            report_obj = json.loads(r[4])
        except Exception:
            report_obj = {}
        # 兜底：历史数据若尚未回填，仍可从会话元数据取回标签
        meta = {}
        if not (r[7] and r[8]) or not r[9] or not r[10]:
            meta_conn = sqlite3.connect("interview.db")
            meta_row = meta_conn.execute(
                "SELECT content FROM messages WHERE session_id = ? AND role = 'system_meta' ORDER BY id ASC LIMIT 1",
                (r[1],),
            ).fetchone()
            meta_conn.close()
            if meta_row:
                try:
                    meta = json.loads(meta_row[0])
                except Exception:
                    meta = {}
        result.append({
            "id": r[0],
            "session_id": r[1],
            "job_type": r[2],
            "total_score": r[3],
            "report": report_obj,
            "created_at": r[5],
            "difficulty": r[6] or meta.get("difficulty", ""),
            "mode": r[7] or meta.get("mode", ""),
            "style": r[8] or meta.get("style", ""),
            "resume_id": r[9] or meta.get("resume_id", ""),
            "resume_filename": r[10] or meta.get("resume_filename", ""),
        })
    return {"reports": result}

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