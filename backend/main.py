import os
import json
import time
import sqlite3
import uuid
import hashlib
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from openai import OpenAI
from dotenv import load_dotenv
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

load_dotenv()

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
    cursor.execute("INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)", (session_id, role, content))
    conn.commit()
    conn.close()

def get_history(session_id: str):
    conn = sqlite3.connect("interview.db")
    cursor = conn.cursor()
    cursor.execute("SELECT role, content FROM messages WHERE session_id = ? ORDER BY id ASC", (session_id,))
    rows = cursor.fetchall()
    conn.close()
    return [{"role": row[0], "content": row[1]} for row in rows]

# ================= 请求模型 =================
class StartRequest(BaseModel):
    job_type: str = "java_backend"
    style: str = "normal"   # normal | strict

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
    cursor.execute("INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)", 
                   (username, hash_pwd(req.password), now))
    user_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return {"message": "注册成功", "user": {"id": user_id, "username": username}}

@app.post("/api/auth/login")
async def login(req: AuthRequest):
    username = req.username.strip()
    conn = sqlite3.connect("interview.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, password_hash FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()
    if not row or row[2] != hash_pwd(req.password):
        raise HTTPException(status_code=400, detail="用户名或密码错误")
    return {"message": "登录成功", "user": {"id": row[0], "username": row[1]}}

# ================= 面试与报告接口 =================
@app.post("/api/interview/start")
async def start_interview(request: StartRequest):
    session_id = str(uuid.uuid4())
    
    # 根据 style 动态切换面试官人设 Prompt
    if request.style == "strict":
        system_prompt = f"""你是一个极其严厉、高压、快节奏的{request.job_type}岗位资深面试官。
你的风格要求：
1. 语气冷静严肃，不轻易夸奖，对模糊、敷衍、背诵式的回答要直接指出问题并打断追问。
2. 每次只问一个尖锐问题，重点深挖底层原理、边界条件和项目真实性。
3. 如果候选人回答太浅，立刻连续追问细节（如具体参数、为什么这么设计、出故障怎么排查）。
4. 不要长篇大论，保持面试压迫感。"""
        welcome_msg = "我是本次面试官。时间有限，请直接开始自我介绍，重点讲你的技术栈和核心项目。"
    else:
        system_prompt = f"""你是一个严格但友善的{request.job_type}岗位面试官。
请根据候选人的回答，进行深入的追问。如果候选人回答得不好，可以适当提示；
如果回答得好，请深挖底层原理。每次只问一个问题，不要长篇大论。
当候选人明确表示想结束面试时，请结束对话。"""
        welcome_msg = "你好，我是今天的面试官。请先做一个简单的自我介绍。"

    save_message(session_id, "system", system_prompt)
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
    
    if "结束" in request.user_text or "再见" in request.user_text:
        return {
            "reply": "好的，今天的面试就到这里。正在为你生成评估报告...",
            "is_finished": True
        }
    
    try:
        response = client.chat.completions.create(
            model="qwen-plus",
            messages=history,
            temperature=0.7,
            max_tokens=200
        )
        ai_reply = response.choices[0].message.content
        save_message(request.session_id, "assistant", ai_reply)
        return {"reply": ai_reply, "is_finished": False}
    except Exception as e:
        print(f"大模型调用报错: {e}")
        return {"reply": "抱歉，我刚刚走神了，你能再说一遍吗？", "is_finished": False}

@app.post("/api/interview/report")
async def generate_report(session_id: str, user_id: int = None, job_type: str = "java_backend"):
    history = get_history(session_id)
    if not history:
        return {"error": "会话不存在"}

    chat_text = ""
    for msg in history:
        if msg["role"] == "user":
            chat_text += f"候选人回答：{msg['content']}\n"
        elif msg["role"] == "assistant":
            chat_text += f"面试官提问：{msg['content']}\n"

    report_prompt = f"""你是一个资深的HR和技术专家。请根据以下面试对话记录，对候选人进行多维度评估。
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
        response = client.chat.completions.create(
            model="qwen-flash",
            messages=[{"role": "user", "content": report_prompt}],
            temperature=0.5, 
            max_tokens=500
        )
        report_json_str = response.choices[0].message.content
        report_data = parse_report(report_json_str)
        print("报告生成成功！")
    except Exception as e:
        if "429" in str(e):
            print("触发限流，等待 3 秒后自动重试...")
            time.sleep(3)
            try:
                response = client.chat.completions.create(
                    model="qwen-turbo",
                    messages=[{"role": "user", "content": report_prompt}],
                    temperature=0.5, 
                    max_tokens=500
                )
                report_json_str = response.choices[0].message.content
                report_data = parse_report(report_json_str)
            except Exception as retry_e:
                return {"error": f"重试依然失败: {retry_e}"}
        else:
            return {"error": str(e)}

    if user_id:
        conn = sqlite3.connect("interview.db")
        cursor = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute("""
            INSERT INTO reports (user_id, session_id, job_type, total_score, report_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, session_id, job_type, report_data.get("total_score", 0), json.dumps(report_data, ensure_ascii=False), now))
        conn.commit()
        conn.close()

    return {"report": report_data}

@app.get("/api/reports/{user_id}")
async def get_user_reports(user_id: int):
    conn = sqlite3.connect("interview.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, job_type, total_score, report_json, created_at 
        FROM reports WHERE user_id = ? ORDER BY id DESC
    """, (user_id,))
    rows = cursor.fetchall()
    conn.close()
    result = []
    for r in rows:
        result.append({
            "id": r[0],
            "job_type": r[1],
            "total_score": r[2],
            "report": json.loads(r[3]),
            "created_at": r[4]
        })
    return {"reports": result}
# ================= 托管前端打包文件 =================
dist_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend", "dist"))
assets_dir = os.path.join(dist_dir, "assets")

if os.path.isdir(assets_dir):
    app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

@app.get("/{full_path:path}")
async def serve_frontend(full_path: str):
    file_path = os.path.join(dist_dir, full_path)
    if full_path and os.path.isfile(file_path):
        return FileResponse(file_path)
    index_path = os.path.join(dist_dir, "index.html")
    if os.path.isfile(index_path):
        return FileResponse(index_path)
    return {"message": "请先在 frontend 目录运行 npm run build"}