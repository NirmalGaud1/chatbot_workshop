import streamlit as st
from google import genai

st.set_page_config(page_title="AI Chatbot", page_icon="🤖")

API_KEY = "AQ.Ab8RN6KaH2fCdlQF2Ms2IrrV8cfExj1LMN7OqE-4Kg1Zg8CgGg"

client = genai.Client(api_key=API_KEY)

if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat" not in st.session_state:
    st.session_state.chat = client.chats.create(
        model="gemini-2.5-flash"
    )

st.title("🤖 AI Chatbot")
st.caption("Powered by Google Gemini")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ask anything..."):

    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = st.session_state.chat.send_message(prompt)
                answer = response.text
                st.markdown(answer)

                st.session_state.messages.append(
                    {"role": "assistant", "content": answer}
                )
            except Exception as e:
                st.error(str(e))

if st.button("Clear Chat"):
    st.session_state.messages = []
    st.session_state.chat = None
    st.rerun()
