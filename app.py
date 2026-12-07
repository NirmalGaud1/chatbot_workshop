
import streamlit as st
from google import genai
from datetime import datetime

st.set_page_config(
    page_title="ThinkAI | Intelligent Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #101827, #17243a);
    color: #f1f5f9;
}
header[data-testid="stHeader"] {
    background: transparent;
}
.block-container {
    max-width: 1050px;
    padding-top: 2rem;
}
[data-testid="stChatMessage"] {
    background: rgba(255,255,255,0.055);
    border: 1px solid rgba(255,255,255,0.09);
    border-radius: 16px;
    padding: 16px;
    margin-bottom: 12px;
}
[data-testid="stSidebar"] {
    background: #101827;
}
.stChatInput textarea {
    border-radius: 15px;
}
.hero {
    padding: 25px;
    border-radius: 20px;
    background: linear-gradient(110deg, #263e63, #345c85);
    margin-bottom: 25px;
    border: 1px solid #54759a;
}
.hero h1 {
    color: white;
    font-size: 34px;
    margin-bottom: 5px;
}
.hero p {
    color: #dbeafe;
    font-size: 15px;
}
.stat {
    background: rgba(255,255,255,0.07);
    padding: 15px;
    border-radius: 12px;
    text-align: center;
    border: 1px solid rgba(255,255,255,0.1);
}
div.stButton > button {
    border-radius: 10px;
    width: 100%;
}
</style>
""", unsafe_allow_html=True)

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

if "messages" not in st.session_state:
    st.session_state.messages = []

if "model" not in st.session_state:
    st.session_state.model = "gemini-2.5-flash"

if "temperature" not in st.session_state:
    st.session_state.temperature = 0.7

if "system_prompt" not in st.session_state:
    st.session_state.system_prompt = "You are a helpful, knowledgeable and friendly AI assistant. Provide accurate, clear and structured answers."

with st.sidebar:
    st.markdown("## 🤖 ThinkAI")
    st.caption("Intelligent Conversational Assistant")
    st.divider()

    st.markdown("### ⚙️ Configuration")

    st.session_state.model = st.selectbox(
        "Gemini Model",
        ["gemini-2.5-flash", "gemini-2.5-pro"],
        index=0
    )

    st.session_state.temperature = st.slider(
        "Creativity",
        0.0, 1.0, 0.7, 0.1
    )

    st.session_state.system_prompt = st.text_area(
        "AI Instructions",
        value=st.session_state.system_prompt,
        height=120
    )

    st.divider()

    if st.button("➕ New Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    if st.button("🗑️ Clear History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    if st.session_state.messages:
        conversation = "\n\n".join(
            f"{m['role'].upper()}:\n{m['content']}"
            for m in st.session_state.messages
        )

        st.download_button(
            "⬇️ Download Conversation",
            conversation,
            file_name="thinkai_conversation.txt",
            mime="text/plain",
            use_container_width=True
        )

    st.divider()
    st.caption("Powered by Google Gemini")
    st.caption("THINK(AI) | Cognitia Research")

st.markdown("""
<div class="hero">
    <h1>🤖 ThinkAI Assistant</h1>
    <p>Your intelligent partner for research, programming,
    learning and creative problem-solving.</p>
</div>
""", unsafe_allow_html=True)

total_messages = len(st.session_state.messages)
user_messages = sum(
    m["role"] == "user" for m in st.session_state.messages
)

c1, c2, c3 = st.columns(3)

with c1:
    st.markdown(
        f'<div class="stat">💬<br><b>{total_messages}</b><br>Messages</div>',
        unsafe_allow_html=True
    )

with c2:
    st.markdown(
        f'<div class="stat">👤<br><b>{user_messages}</b><br>Your Questions</div>',
        unsafe_allow_html=True
    )

with c3:
    st.markdown(
        f'<div class="stat">🧠<br><b>{st.session_state.model}</b><br>Active Model</div>',
        unsafe_allow_html=True
    )

st.markdown("### 💡 Explore what I can do")

if not st.session_state.messages:
    prompts = [
        "Explain Large Language Models with examples",
        "Develop a Python machine learning project",
        "Explain Retrieval-Augmented Generation (RAG)",
        "Help me identify research gaps in Medical AI"
    ]

    cols = st.columns(2)

    for i, prompt in enumerate(prompts):
        with cols[i % 2]:
            if st.button(prompt, key=f"suggestion_{i}", use_container_width=True):
                st.session_state.pending_prompt = prompt
                st.rerun()

st.markdown("### 💬 Conversation")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("Ask ThinkAI anything...")

if "pending_prompt" in st.session_state:
    prompt = st.session_state.pop("pending_prompt")

if prompt:
    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("🧠 ThinkAI is thinking..."):
            try:
                history = [
                    {
                        "role": "user" if m["role"] == "user" else "model",
                        "parts": [{"text": m["content"]}]
                    }
                    for m in st.session_state.messages[:-1]
                ]

                contents = [
                    {
                        "role": "user",
                        "parts": [{
                            "text": "System instructions: "
                            + st.session_state.system_prompt
                        }]
                    },
                    *history,
                    {
                        "role": "user",
                        "parts": [{"text": prompt}]
                    }
                ]

                response = client.models.generate_content(
                    model=st.session_state.model,
                    contents=contents,
                    config={
                        "temperature": st.session_state.temperature
                    }
                )

                answer = response.text or "No response received."

                st.markdown(answer)

                st.session_state.messages.append(
                    {"role": "assistant", "content": answer}
                )

            except Exception as e:
                st.error(f"Gemini API Error: {str(e)}")
                st.session_state.messages.pop()

st.markdown("---")
st.markdown(
    "<center>🚀 <b>THINK(AI)</b> | Cognitia Research"
    "<br><small>Only Innovation Can Move Society Forward</small>"
    "</center>",
    unsafe_allow_html=True
)
