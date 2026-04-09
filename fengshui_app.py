import os
import base64
import streamlit as st
import requests
import time

# ==========================================
# 2. 核心架构与 API 配置
# ==========================================
COZE_BOT_ID = "7626581825355546687"
COZE_PAT = "pat_QqllQ1GswfMmqHNMhv9jOdBHvXpcla8mmeqefPSP2sjO446BaE85iAmD88hDS6mu"
COZE_API_URL = "https://api.coze.cn/v3/chat"

# 页面基础配置，设置浏览器标签页信息
st.set_page_config(page_title="龙虎山天师 - 易经排盘", page_icon="☯️", layout="centered")

# ==========================================
# 1. 全局玄学 UI 爆改 (CSS 注入)
# ==========================================
# 必须在代码最前段通过 unsafe_allow_html=True 注入视觉装潢
bg_img = "bg.jpg"
if os.path.exists(bg_img):
    with open(bg_img, 'rb') as f:
        b64_data = base64.b64encode(f.read()).decode()
    background_css = f'url("data:image/jpeg;base64,{b64_data}")'
else:
    background_css = 'linear-gradient(to bottom, #1a1a1a, #2c2c2c)'

st.markdown(
    f"""
    <style>
    /* 1. 私域白牌化伪装：强制隐藏默认菜单、顶部 header 和底部 footer */
    #MainMenu {{ display: none !important; }}
    header {{ display: none !important; }}
    footer {{ display: none !important; }}
    
    /* 2 & 3. 禅意全屏背景与绝对可视蒙版 (Base64 动态注入) */
    .stApp, [data-testid="stAppViewContainer"] {{
        background-image: linear-gradient(rgba(255, 255, 255, 0.85), rgba(255, 255, 255, 0.85)), 
                          {background_css} !important;
        background-size: cover !important;
        background-position: center !important;
        background-attachment: fixed !important;
    }}
    
    /* 容器毛玻璃 */
    .block-container {{
        background-color: rgba(255, 255, 255, 0.75) !important;
        border-radius: 15px;
        padding: 2rem !important;
        margin-top: 2rem !important;
    }}
    
    /* 4. 神秘字体配色：h1 标题颜色强制设为暗金色，并加文字阴影 */
    h1 {{
        color: #B8860B !important;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3) !important;
        font-family: '楷体', 'STKaiti', 'KaiTi', serif;
        text-align: center;
        margin-bottom: 30px;
    }}
    
    /* 5. 聊天气泡基础样式 */
    [data-testid="stChatMessage"] {{
        background-color: rgba(255, 255, 255, 0.7) !important;
        border-radius: 12px;
        padding: 12px 18px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        color: #333333 !important;
    }}
    
    /* User 对话泡泡灰白色 */
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]),
    [data-testid="stChatMessage"]:has(svg[aria-label="user avatar"]) {{
        background-color: #F5F5F5 !important;
        color: #333333 !important;
        border: 1px solid #DDDDDD !important;
    }}
    
    /* 强制 Assistant 气泡背景色为浅金 #FFF8DC，文字深色 */
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]),
    [data-testid="stChatMessage"]:has(svg[aria-label="assistant avatar"]) {{
        background-color: #FFF8DC !important;
        color: #1a1a1a !important;
        border: 1px solid #DEB887 !important;
    }}
    </style>
    """,
    unsafe_allow_html=True
)

def main():
    # 页面标题
    st.title("☯️ 龙虎山天师 - 易经排盘")

    # ==========================================
    # 3. 连续对话中枢 (Session State)
    # ==========================================
    # 初始化对话历史。如果是首次加载，自动写入开场白。
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "福生无量天尊。贫道青云，且将你的生辰八字（年月日时）或心中所惑告知于我，待贫道为你起卦推演一二。"}
        ]
        
    # 保存会话 ID，用于向 Coze V3 传递连续对话上下文
    if "conversation_id" not in st.session_state:
        st.session_state.conversation_id = None

    # 循环渲染所有的历史对话，保持类似微信的沉浸式聊天体验
    for msg in st.session_state.messages:
        if msg["role"] == "assistant":
            with st.chat_message("assistant", avatar="☯️"):
                st.markdown(msg["content"])
        else:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    # ==========================================
    # 4. 通讯与交互逻辑 (极度严谨)
    # ==========================================
    # 使用 chat_input 接收用户输入
    user_input = st.chat_input("请在此输入你的生辰八字或问题...")
    
    if user_input:
        # 用户提交后，立刻展示在界面并 append 到 session_state
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        # 构建助手回复区域及加载动画
        with st.chat_message("assistant", avatar="☯️"):
            with st.spinner("大师正在掐指一算，窥探天机..."):
                headers = {
                    "Authorization": f"Bearer {COZE_PAT}",
                    "Content-Type": "application/json"
                }

                # 构造正确的 V3 Payload
                payload = {
                    "bot_id": COZE_BOT_ID,
                    "user_id": "fengshui_client_888", 
                    "stream": False,
                    "auto_save_history": True,
                    "additional_messages": [
                        {
                            "role": "user",
                            "content": user_input,
                            "content_type": "text"
                        }
                    ]
                }

                # 拼接 API 路由：若已有 conversation_id 则带上参数继续会话
                api_url = COZE_API_URL
                if st.session_state.conversation_id:
                    api_url += f"?conversation_id={st.session_state.conversation_id}"

                try:
                    # 使用 requests.post 发起聊天请求
                    chat_resp = requests.post(api_url, headers=headers, json=payload).json()
                    
                    if chat_resp.get("code") != 0:
                        error_msg = f"灵力波动异常... API响应报错: {chat_resp.get('msg')}"
                        st.error(error_msg)
                        return

                    # 获取返回状态的 chat_id 与 conversation_id
                    data = chat_resp.get("data", {})
                    chat_id = data.get("id")
                    conv_id = data.get("conversation_id")

                    if conv_id:
                        st.session_state.conversation_id = conv_id

                    # 轮询获取 Coze V3 处理状态 (非流式下必须采取 polling)
                    retrieve_url = f"https://api.coze.cn/v3/chat/retrieve?chat_id={chat_id}&conversation_id={conv_id}"
                    is_completed = False
                    
                    for _ in range(60):  # 最多等待 60 秒
                        status_resp = requests.get(retrieve_url, headers=headers).json()
                        status = status_resp.get("data", {}).get("status")
                        
                        if status == "completed":
                            is_completed = True
                            break
                        elif status in ["failed", "canceled", "requires_action"]:
                            break
                            
                        time.sleep(1)  # 施法需要时间

                    # 提取返回 JSON 中大师的具体回复文本
                    if is_completed:
                        msg_list_url = f"https://api.coze.cn/v3/chat/message/list?chat_id={chat_id}&conversation_id={conv_id}"
                        msgs_resp = requests.get(msg_list_url, headers=headers).json()
                        
                        master_reply = "天机迷雾过重，未能提取到结语..."
                        
                        # 遍历取出本轮对话由 assistant 生成的最终 answer
                        messages = msgs_resp.get("data", [])
                        for msg in messages:
                            if msg.get("role") == "assistant" and msg.get("type") == "answer":
                                master_reply = msg.get("content")
                                break
                                
                        # 将最终回复展示并 append 进 session_state
                        st.markdown(master_reply)
                        st.session_state.messages.append({"role": "assistant", "content": master_reply})
                        
                    else:
                        fail_msg = "天师起卦失败，仿佛受到了阻力，请稍后再试。"
                        st.error(fail_msg)
                        st.session_state.messages.append({"role": "assistant", "content": fail_msg})

                except Exception as e:
                    err_msg = f"阴阳失调，连接中断: {e}"
                    st.error(err_msg)
                    st.session_state.messages.append({"role": "assistant", "content": err_msg})

if __name__ == "__main__":
    main()
