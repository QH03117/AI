import os
import json
import time  # 新增：用于限流重试
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from openai import OpenAI
from dotenv import load_dotenv

# 加载 .env 里的 API Key
load_dotenv()

app = FastAPI(title="AI模拟面试后端")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化大模型客户端 (阿里云百炼)
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1" 
)

# 内存中的会话记录
sessions = {}

class ChatRequest(BaseModel):
    session_id: str
    user_text: str

# 1. 开始面试接口
@app.post("/api/interview/start")
async def start_interview(job_type: str = "java_backend"):
    session_id = f"session_{len(sessions) + 1}"
    
    system_prompt = f"""你是一个严格但友善的{job_type}岗位面试官。
请根据候选人的回答，进行深入的追问。如果候选人回答得不好，可以适当提示；
如果回答得好，请深挖底层原理。每次只问一个问题，不要长篇大论。
当候选人明确表示想结束面试时，请结束对话。"""
    
    sessions[session_id] = [
        {"role": "system", "content": system_prompt},
        {"role": "assistant", "content": "你好，我是今天的面试官。请先做一个简单的自我介绍。"}
    ]
    
    return {
        "session_id": session_id,
        "message": "你好，我是今天的面试官。请先做一个简单的自我介绍。"
    }

# 2. 核心对话与追问接口
@app.post("/api/interview/chat")
async def chat(request: ChatRequest):
    if request.session_id not in sessions:
        return {"error": "会话不存在", "reply": "会话已失效，请重新开始", "is_finished": True}
    
    sessions[request.session_id].append({"role": "user", "content": request.user_text})
    
    if "结束" in request.user_text or "再见" in request.user_text:
        return {
            "reply": "好的，今天的面试就到这里。正在为你生成评估报告...",
            "is_finished": True
        }
    
    try:
        response = client.chat.completions.create(
            model="qwen-plus", # 聊天用 plus，速度较快
            messages=sessions[request.session_id],
            temperature=0.7,
            max_tokens=200
        )
        
        ai_reply = response.choices[0].message.content
        sessions[request.session_id].append({"role": "assistant", "content": ai_reply})
        
        return {
            "reply": ai_reply,
            "is_finished": False
        }
    except Exception as e:
        print(f"大模型调用报错: {e}")
        return {
            "reply": "抱歉，我刚刚走神了，你能再说一遍吗？",
            "is_finished": False
        }

# 3. 多维度评估报告接口 (带限流重试最终版)
@app.post("/api/interview/report")
async def generate_report(session_id: str):
    if session_id not in sessions:
        return {"error": "会话不存在"}

    history = sessions[session_id]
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
            model="qwen3.8-flash", # 报告用 turbo 省额度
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
            report_data = json.loads(clean_str)
            return {"report": report_data}
            
    except Exception as e:
        error_msg = str(e)
        if "429" in error_msg:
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
                    report_data = json.loads(report_json_str)
                    return {"report": report_data}
                except json.JSONDecodeError:
                    clean_str = report_json_str.replace("```json", "").replace("```", "").strip()
                    return {"report": json.loads(clean_str)}
            except Exception as retry_e:
                return {"error": f"重试依然失败: {retry_e}"}
        else:
            print(f"报告生成报错: {e}")
            return {"error": error_msg}