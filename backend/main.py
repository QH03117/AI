import os
import json
import time
import sqlite3
import uuid
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from openai import OpenAI
from dotenv import load_dotenv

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

# ================= 数据库初始化 =================
def init_db():
    conn = sqlite3.connect("interview.db")
    cursor = conn.cursor()
    # 创建表：记录每个会话的每一条消息
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            role TEXT,
            content TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# 辅助函数：存消息、取消息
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

class ChatRequest(BaseModel):
    session_id: str
    user_text: str

# ================= 接口 =================
@app.post("/api/interview/start")
async def start_interview(request: StartRequest):
    # 改用 UUID 作为 session_id，避免并发时冲突
    session_id = str(uuid.uuid4())
    
    system_prompt = f"""你是一个严格但友善的{request.job_type}岗位面试官。
请根据候选人的回答，进行深入的追问。如果候选人回答得不好，可以适当提示；
如果回答得好，请深挖底层原理。每次只问一个问题，不要长篇大论。
当候选人明确表示想结束面试时，请结束对话。"""
    
    welcome_msg = "你好，我是今天的面试官。请先做一个简单的自我介绍。"
    
    # 写入数据库
    save_message(session_id, "system", system_prompt)
    save_message(session_id, "assistant", welcome_msg)
    
    return {
        "session_id": session_id,
        "message": welcome_msg
    }

@app.post("/api/interview/chat")
async def chat(request: ChatRequest):
    # 从数据库取历史
    history = get_history(request.session_id)
    if not history:
        return {"error": "会话不存在", "reply": "会话已失效，请重新开始", "is_finished": True}
    
    # 存入用户的话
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
        # 存入 AI 的话
        save_message(request.session_id, "assistant", ai_reply)
        
        return {"reply": ai_reply, "is_finished": False}
    except Exception as e:
        print(f"大模型调用报错: {e}")
        return {"reply": "抱歉，我刚刚走神了，你能再说一遍吗？", "is_finished": False}

@app.post("/api/interview/report")
async def generate_report(session_id: str):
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

    try:
        print("正在生成评估报告...")
        response = client.chat.completions.create(
            model="qwen-flash",
            messages=[{"role": "user", "content": report_prompt}],
            temperature=0.5, 
            max_tokens=500
        )
        
        report_json_str = response.choices[0].message.content
        print("报告生成成功！")
        
        try:
            report_data = json.loads(report_json_str)
            return {"report": report_data}
        except json.JSONDecodeError:
            clean_str = report_json_str.replace("```json", "").replace("```", "").strip()
            return {"report": json.loads(clean_str)}
            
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
                try:
                    return {"report": json.loads(report_json_str)}
                except json.JSONDecodeError:
                    clean_str = report_json_str.replace("```json", "").replace("```", "").strip()
                    return {"report": json.loads(clean_str)}
            except Exception as retry_e:
                return {"error": f"重试依然失败: {retry_e}"}
        else:
            return {"error": str(e)}