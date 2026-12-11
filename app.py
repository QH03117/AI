import streamlit as st
from openai import OpenAI

# ----------------- 1. 页面基础设置 -----------------
st.set_page_config(page_title="AI模拟面试", page_icon="🎙️")
st.title("🎙️ AI模拟面试官")
st.caption("当前处于测试阶段，请选择岗位后开始对话")

# ----------------- 2. 侧边栏：岗位选择 -----------------
with st.sidebar:
    st.header("面试设置")
    role = st.selectbox(
        "请选择你要面试的岗位：", 
        ["Java后端", "Web前端"]
    )
    st.info("提示：切换岗位会自动清空当前对话，重新开始面试哦！")

# ----------------- 3. 配置大模型 API -----------------
# ⚠️⚠️⚠️ 注意：这里需要替换成你自己的 API Key ⚠️⚠️⚠️
# 推荐去 DeepSeek 开放平台 (platform.deepseek.com) 注册，有免费额度
API_KEY = "sk-你的API密钥填在这里" 

# 初始化客户端 (这里以 DeepSeek 为例，如果是其他家，改 base_url 即可)
client = OpenAI(
    api_key=API_KEY, 
    base_url="https://api.deepseek.com" 
)

# ----------------- 4. 管理对话记忆 (核心逻辑) -----------------
# 根据选择的岗位，赋予 AI 不同的“灵魂”（System Prompt）
if role == "Java后端":
    system_prompt = "你是一个严厉的Java后端面试官。请先让学生做个简单的自我介绍，然后每次只问一个技术问题，根据学生的回答进行追问。不要一次性问多个问题。"
else:
    system_prompt = "你是一个友善的Web前端面试官。请先让学生简单介绍自己，然后问一个关于CSS或JavaScript的基础问题，根据学生的回答进行追问。"

# 如果切换了岗位，或者第一次进来，就重置对话
if "current_role" not in st.session_state or st.session_state.current_role != role:
    st.session_state.current_role = role
    # 注入新的系统提示词
    st.session_state.messages = [{"role": "system", "content": system_prompt}]
    st.rerun() # 强制刷新页面

# ----------------- 5. 渲染聊天界面 -----------------
# 遍历历史消息，把对话显示在屏幕上
for msg in st.session_state.messages:
    if msg["role"] != "system": # 不显示系统提示词
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

# ----------------- 6. 接收输入并调用大模型 -----------------
# 底部输入框
if prompt := st.chat_input("输入你的回答..."):
    
    # 1. 显示用户输入
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # 2. 把用户输入加入记忆
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # 3. 调用大模型并流式输出（像打字机一样蹦出来）
    with st.chat_message("assistant"):
        try:
            # 把完整的历史记录传给大模型
            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=st.session_state.messages,
                stream=True 
            )
            # 显示 AI 回复
            ai_reply = st.write_stream(response)
            
            # 4. 把 AI 回复加入记忆
            st.session_state.messages.append({"role": "assistant", "content": ai_reply})
            
        except Exception as e:
            st.error(f"哎呀，出错了。请检查你的 API Key 填对了没。错误信息：{e}")