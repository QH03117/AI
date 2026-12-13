import os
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

# 初始化大模型客户端 (这里以 DeepSeek 为例)
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1" 
)

# 内存中的会话记录（真实项目应存数据库，这里为了演示简单）
sessions = {}

class ChatRequest(BaseModel):
    session_id: str
    user_text: str

@app.post("/api/interview/start")
async def start_interview(job_type: str = "java_backend"):
    session_id = f"session_{len(sessions) + 1}"
    
    # 核心：面试官的 System Prompt (重点！)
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

@app.post("/api/interview/chat")
async def chat(request: ChatRequest):
    if request.session_id not in sessions:
        return {"error": "会话不存在", "reply": "会话已失效，请重新开始", "is_finished": True}
    
    # 1. 把用户的回答加入记忆
    sessions[request.session_id].append({"role": "user", "content": request.user_text})
    
    # 2. 检查是否结束
    if "结束" in request.user_text or "再见" in request.user_text:
        return {
            "reply": "好的，今天的面试就到这里。正在为你生成评估报告...",
            "is_finished": True
        }
    
    try:
        # 3. 调用大模型生成追问（真正的AI来了！）
        response = client.chat.completions.create(
            model="qwen-plus", # 如果通义千问则是 qwen-turbo
            messages=sessions[request.session_id],
            temperature=0.7,
            max_tokens=200
        )
        
        ai_reply = response.choices[0].message.content
        
        # 4. 把 AI 的回答也存入记忆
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