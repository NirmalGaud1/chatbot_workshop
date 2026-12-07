
import streamlit as st
from google import genai

st.set_page_config(page_title="AI Chatbot", page_icon="🤖")

API_KEY = "AQ.Ab8RN6KaH2fCdlQF2Ms2IrrV8cfExj1LMN7OqE-4Kg1Zg8CgGg"
MODEL = "gemini-2.5-flash"

client = genai.Client(api_key=API_KEY)

if "messages" not in st.session_state:
    st.session_state.messages = []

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
                history = []
                for msg in st.session_state.messages[:-1]:
                    history.append({
                        "role": "user" if msg["role"] == "user" else "model",
                        "parts": [{"text": msg["content"]}]
                    })

                response = client.models.generate_content(
                    model=MODEL,
                    contents=history + [
                        {"role": "user", "parts": [{"text": prompt}]}
                    ]
                )

                answer = response.text

                if not answer:
                    answer = "The model returned an empty response. Please try again."

                st.markdown(answer)

                st.session_state.messages.append(
                    {"role": "assistant", "content": answer}
                )

            except Exception as e:
                st.error(f"Gemini API Error: {str(e)}")

if st.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()
