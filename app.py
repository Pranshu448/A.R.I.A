import streamlit as st
import requests
import time
import base64

@st.cache_data
def get_base64_image(image_path):
    with open(image_path, "rb") as f:
        data = f.read()
    return base64.b64encode(data).decode()

# Set Streamlit page config
st.set_page_config(
    page_title="ARIA — AI Personal Assistant",
    page_icon="✦",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Initialize session state for messages
if "messages" not in st.session_state:
    st.session_state.messages = []

# Inject Google Font and custom CSS styles
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Syne:wght@700;800&display=swap');

/* Main App Background & Font Overrides */
.stApp {
    background-color: #09090b !important;
    background-image: radial-gradient(circle at 50% 0%, rgba(99, 102, 241, 0.12) 0%, transparent 60%) !important;
    font-family: 'Inter', -apple-system, sans-serif !important;
}

/* Hide Default Streamlit UI Elements */
header, footer, [data-testid="stHeader"], [data-testid="stToolbar"] {
    display: none !important;
}
.main .block-container {
    padding-top: 3rem !important;
    padding-bottom: 8rem !important;
    max-width: 720px !important;
}

/* Chat Message Styles */
div[data-testid="stChatMessage"] {
    padding: 0px !important;
    background-color: transparent !important;
    border: none !important;
    margin-bottom: 24px !important;
}

/* Hide Default Avatars */
[data-testid="chat-avatar"], 
[data-testid="stChatMessageAvatarUser"], 
[data-testid="stChatMessageAvatarAssistant"], 
[data-testid="stChatMessageAvatarCustom"], 
.stChatMessageAvatar {
    display: none !important;
}

/* Style for user messages */
.stChatMessage:has([data-testid="stChatMessageAvatarUser"]) {
    margin-left: auto !important;
    margin-right: 0 !important;
    max-width: 80% !important;
    flex-direction: row-reverse !important;
}
.stChatMessage:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stMarkdownContainer"] {
    background: rgba(99, 102, 241, 0.1) !important;
    border: 1px solid rgba(99, 102, 241, 0.25) !important;
    padding: 12px 18px !important;
    border-radius: 18px 18px 4px 18px !important;
    color: #fafafa !important;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3) !important;
    font-size: 15px !important;
}

/* Style for assistant messages */
.stChatMessage:has([data-testid="stChatMessageAvatarAssistant"]) {
    margin-right: auto !important;
    margin-left: 0 !important;
    max-width: 90% !important;
}
.stChatMessage:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stMarkdownContainer"] {
    background-color: transparent !important;
    border: none !important;
    padding: 12px 0px !important;
    color: #f0f0f8 !important;
    font-size: 15px !important;
    line-height: 1.6 !important;
}

/* Bento Box Grid */
.bento-container {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
    margin-bottom: 2rem;
    margin-top: 1rem;
}
.bento-card {
    background: linear-gradient(135deg, rgba(24, 24, 27, 0.8), rgba(18, 18, 20, 0.95));
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 12px;
    padding: 24px 16px;
    text-align: center;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 4px 24px rgba(0, 0, 0, 0.4), inset 0 1px 1px rgba(255, 255, 255, 0.05);
}
.bento-card:hover {
    transform: translateY(-3px);
    border-color: rgba(99, 102, 241, 0.3);
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.55), inset 0 1px 1px rgba(255, 255, 255, 0.1);
}
.bento-card-icon {
    width: 42px;
    height: 42px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto 16px;
    box-shadow: inset 0 1px 2px rgba(255, 255, 255, 0.1);
}
.cal-icon {
    background: rgba(59, 130, 246, 0.04);
    color: rgba(59, 130, 246, 0.85);
    border: 1px solid rgba(59, 130, 246, 0.15);
    box-shadow: 0 0 16px rgba(59, 130, 246, 0.05);
}
.exp-icon {
    background: rgba(16, 185, 129, 0.04);
    color: rgba(16, 185, 129, 0.85);
    border: 1px solid rgba(16, 185, 129, 0.15);
    box-shadow: 0 0 16px rgba(16, 185, 129, 0.05);
}
.note-icon {
    background: rgba(245, 158, 11, 0.04);
    color: rgba(245, 158, 11, 0.85);
    border: 1px solid rgba(245, 158, 11, 0.15);
    box-shadow: 0 0 16px rgba(245, 158, 11, 0.05);
}
.bento-card h3 {
    font-size: 14px;
    font-weight: 700;
    color: #fafafa;
    margin-bottom: 8px;
    margin-top: 0px;
}
.bento-card p {
    font-size: 11px;
    color: #a1a1aa;
    line-height: 1.5;
    margin: 0;
}

/* Prompt Suggestion Buttons */
div.stButton > button {
    background: rgba(255, 255, 255, 0.03) !important;
    color: #fafafa !important;
    border: 1px solid rgba(255, 255, 255, 0.05) !important;
    border-radius: 20px !important;
    padding: 10px 16px !important;
    font-size: 12px !important;
    font-weight: 500 !important;
    width: 100% !important;
    white-space: nowrap !important;
    overflow: hidden !important;
    text-overflow: ellipsis !important;
    transition: all 0.25s ease !important;
}
div.stButton > button:hover {
    background: rgba(99, 102, 241, 0.08) !important;
    border-color: rgba(99, 102, 241, 0.35) !important;
    color: #fafafa !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2) !important;
}

/* Input Bar (Glassmorphism & Fixed Bottom) */
div[data-testid="stChatInput"] {
    background-color: rgba(9, 9, 11, 0.75) !important;
    backdrop-filter: blur(16px) !important;
    -webkit-backdrop-filter: blur(16px) !important;
    border: 1px solid rgba(255, 255, 255, 0.06) !important;
    border-radius: 14px !important;
    box-shadow: 0 -12px 40px rgba(0, 0, 0, 0.5) !important;
    padding: 8px !important;
    max-width: 720px !important;
    margin: 0 auto !important;
}
div[data-testid="stChatInput"] textarea {
    color: #fafafa !important;
    font-size: 16px !important;
    line-height: 1.4 !important;
}
div[data-testid="stChatInput"] textarea::placeholder {
    font-size: 16px !important;
}

/* Send Button Glow */
div[data-testid="stChatInput"] button {
    background-color: rgba(99, 102, 241, 0.2) !important;
    color: #818cf8 !important;
    border: 1px solid rgba(99, 102, 241, 0.3) !important;
    border-radius: 8px !important;
    transition: all 0.25s ease !important;
}
div[data-testid="stChatInput"] button:hover {
    background-color: var(--accent) !important;
    color: white !important;
    box-shadow: 0 0 15px rgba(99, 102, 241, 0.4) !important;
}

/* Status widget overrides */
div[data-testid="stStatusWidget"] {
    background-color: rgba(255, 255, 255, 0.02) !important;
    border: 1px solid rgba(255, 255, 255, 0.05) !important;
    border-radius: 12px !important;
}


/* Robot Thinking Animation Styles */
.robot-thinking-container {
    display: flex;
    align-items: center;
    gap: 16px;
    background: linear-gradient(135deg, rgba(24, 24, 27, 0.6), rgba(18, 18, 20, 0.8));
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 12px;
    padding: 14px 18px;
    margin-top: 10px;
    margin-bottom: 20px;
    width: fit-content;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
    animation: fadeIn 0.4s ease both;
}

.robot-avatar-glow {
    position: relative;
    width: 36px;
    height: 36px;
    background: rgba(99, 102, 241, 0.1);
    border: 1px solid rgba(99, 102, 241, 0.3);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #818cf8;
    box-shadow: 0 0 15px rgba(99, 102, 241, 0.2);
}

.robot-avatar-glow::before {
    content: '';
    position: absolute;
    inset: -4px;
    border-radius: 50%;
    border: 1px solid rgba(99, 102, 241, 0.15);
    animation: ripple 2s infinite ease-in-out;
}

.robot-icon {
    width: 18px;
    height: 18px;
    animation: nod 3s infinite ease-in-out;
}

.thinking-text-container {
    display: flex;
    align-items: center;
    gap: 6px;
}

.thinking-label {
    font-size: 13px;
    font-weight: 500;
    color: #fafafa;
    letter-spacing: 0.02em;
}

.thinking-dots {
    display: inline-flex;
    gap: 3px;
    align-items: center;
}

.thinking-dots span {
    width: 4px;
    height: 4px;
    background: #818cf8;
    border-radius: 50%;
    animation: bounceDot 1.4s infinite both;
}

.thinking-dots span:nth-child(2) {
    animation-delay: 0.2s;
}

.thinking-dots span:nth-child(3) {
    animation-delay: 0.4s;
}

@keyframes ripple {
    0% { transform: scale(1); opacity: 1; }
    100% { transform: scale(1.3); opacity: 0; }
}

@keyframes nod {
    0%, 100% { transform: translateY(0) rotate(0deg); }
    50% { transform: translateY(-2px) rotate(2deg); }
}

@keyframes bounceDot {
    0%, 80%, 100% { transform: scale(0.6); opacity: 0.4; }
    40% { transform: scale(1.2); opacity: 1; }
}

@keyframes fadeIn {
    from { opacity: 0; transform: translateY(8px); }
    to { opacity: 1; transform: translateY(0); }
}

/* Robot Hero Image Container & Animation */
.robot-hero-container {
    position: relative;
    display: flex;
    justify-content: center;
    align-items: center;
    margin: 1.5rem auto 2.5rem;
    max-width: 480px;
    width: 100%;
}

.robot-glow-backdrop {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    width: 300px;
    height: 160px;
    background: radial-gradient(ellipse, rgba(34, 197, 94, 0.18) 0%, rgba(99, 102, 241, 0.08) 55%, transparent 75%);
    filter: blur(40px);
    z-index: 1;
    pointer-events: none;
}

.robot-hero-img {
    position: relative;
    z-index: 2;
    max-width: 100%;
    height: auto;
    filter: drop-shadow(0 0 20px rgba(34, 197, 94, 0.15)) drop-shadow(0 0 50px rgba(99, 102, 241, 0.1));
    animation: floatRobot 6s ease-in-out infinite;
}

@keyframes floatRobot {
    0%, 100% { transform: translateY(0) rotate(0deg); }
    50% { transform: translateY(-10px) rotate(0.5deg); }
}
</style>
""", unsafe_allow_html=True)

# Centered Logo Header
st.markdown("""
<div style="text-align: center; margin-bottom: 2rem;">
  <span style="width: 8px; height: 8px; border-radius: 50%; background: #6366f1; display: inline-block; box-shadow: 0 0 12px #6366f1; margin-right: 10px; vertical-align: middle;"></span>
  <h1 style="display: inline-block; font-size: 24px; font-weight: 800; letter-spacing: 0.1em; color: #fafafa; font-family: 'Syne', sans-serif; margin: 0; vertical-align: middle;">ARIA</h1>
</div>
""", unsafe_allow_html=True)

# Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Empty State: Robot presentation & Suggestions
# Empty State: Robot presentation
if len(st.session_state.messages) == 0:
    st.markdown(f"""
    <div class="robot-hero-container">
        <div class="robot-glow-backdrop"></div>
        <img class="robot-hero-img" src="data:image/png;base64,{get_base64_image('robot.png')}" alt="ARIA Robot" />
    </div>
    """, unsafe_allow_html=True)

# Assistant thought process & API call execution
if len(st.session_state.messages) > 0 and st.session_state.messages[-1]["role"] == "user":
    user_prompt = st.session_state.messages[-1]["content"]
    
    # Render custom Robot Thinking animation in an empty placeholder
    thinking_placeholder = st.empty()
    with thinking_placeholder:
        st.markdown("""
        <div class="robot-thinking-container">
            <div class="robot-avatar-glow">
                <svg class="robot-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M12 8V4H8"/>
                    <rect width="16" height="12" x="4" y="8" rx="2"/>
                    <path d="M9 13h.01"/>
                    <path d="M15 13h.01"/>
                    <path d="M10 17h4"/>
                </svg>
            </div>
            <div class="thinking-text-container">
                <span class="thinking-label">ARIA is thinking</span>
                <span class="thinking-dots"><span></span><span></span><span></span></span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
    try:
        response = requests.post(
            "http://localhost:5678/webhook/ca45fb06-239c-49f8-b0a2-48234411d2be",
            json={"message": user_prompt},
            timeout=30
        )
        if response.status_code != 200:
            ai_response = f"Failed to connect to workflow engine: Server returned status code {response.status_code}."
        else:
            text_response = response.text.strip()
            if not text_response:
                ai_response = "The workflow completed successfully but returned an empty response. This usually indicates that the tools execution in n8n (like Calendar, Gmail, or Sheets) returned no results or failed internally."
            else:
                try:
                    json_data = response.json()
                    if isinstance(json_data, list):
                        if len(json_data) > 0 and isinstance(json_data[0], dict) and "output" in json_data[0]:
                            ai_response = json_data[0]["output"]
                        elif len(json_data) > 0:
                            ai_response = str(json_data[0])
                        else:
                            ai_response = "Empty workflow output."
                    elif isinstance(json_data, dict):
                        if "output" in json_data:
                            ai_response = json_data["output"]
                        else:
                            ai_response = str(json_data)
                    else:
                        ai_response = str(json_data)
                except Exception:
                    ai_response = text_response
    except requests.exceptions.Timeout:
        ai_response = "The connection to the n8n workflow engine timed out (limit: 30s). The server might be cold-starting or overloaded. Please try again."
    except Exception as e:
        ai_response = f"Failed to connect to workflow engine: {str(e)}"
        
    # Clear the thinking animation once output comes
    thinking_placeholder.empty()
    
    st.session_state.messages.append({"role": "assistant", "content": ai_response})
    st.rerun()

# Render Chat Input Area
user_message = st.chat_input("Message ARIA...")
if user_message:
    st.session_state.messages.append({"role": "user", "content": user_message})
    st.rerun()

# End of app