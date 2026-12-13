from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# 1. 初始化 FastAPI 应用
app = FastAPI(title="AI模拟面试后端")

# 2. 配置跨域（CORS）—— 极其重要！如果不写这个，陈的前端网页会连不上你的接口
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # 开发阶段允许所有地址访问
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. 定义前端传过来的数据格式（前端必须传这两个字段）
class ChatRequest(BaseModel):
    session_id: str
    user_text: str

# 4. 开始面试接口
@app.post("/api/interview/start")
async def start_interview():
    return {
        "session_id": "mock_session_001",
        "message": "你好，我是今天的AI面试官。首先请做一个简单的自我介绍。"
    }

# 5. 核心对话与追问接口（目前是写死的假回复）
@app.post("/api/interview/chat")
async def chat(request: ChatRequest):
    user_msg = request.user_text
    print(f"收到前端发来的消息: {user_msg}")
    
    # 如果是结束语，就返回 is_finished: True，告诉前端该出报告了
    if "结束" in user_msg or "再见" in user_msg:
        return {
            "reply": "好的，今天的面试就到这里，正在为你生成评估报告...",
            "is_finished": True
        }
    
    # 否则，假装 AI 进行了追问
    ai_reply = f"你刚才提到了『{user_msg}』，那你能具体讲讲在实际项目中它是怎么用的吗？"
    
    return {
        "reply": ai_reply,
        "is_finished": False
    }