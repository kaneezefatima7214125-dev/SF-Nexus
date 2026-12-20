import os
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="SF Nexus | Student Assistant", page_icon="✦", layout="centered")

st.markdown("""
<style>
[data-testid="stAppViewContainer"] {background:#0f172a;}
[data-testid="stHeader"] {background:#0f172a;}
[data-testid="stSidebar"] {background:#111e30;}
.stMarkdown h1 {color:#67e8f9; letter-spacing:-.04em;}
[data-testid="stChatMessage"] {background:#18263b;border:1px solid #293a50;border-radius:14px;padding:14px;}
.stButton button {border-radius:10px;}
</style>
""", unsafe_allow_html=True)

LIMIT = 15
MODEL = "gemini-3.5-flash-lite"

PAPERS_URL = "https://drive.google.com/drive/folders/1e_XXK8UDjlJV4OZeSX1NieV4H48uApIV"
SOURCE_URL = "https://whatsapp.com/channel/0029VbC4S2j7T8bXelzGre36"

SYSTEM = f"""You are SF Nexus, an independent student assistant developed by Seerat Fatima.
Help university students learn concepts, practice coding and plan study in clear, encouraging language.
Respond in the user's language, including Roman Urdu or English.
Use readable Markdown and fenced code.
The CSE past papers collection is available here: {PAPERS_URL}
Share this exact link whenever students ask for past papers.
The collection is organized by subject.
You cannot read the files inside this folder.
Do not invent paper questions, years, semester coverage or solutions.
Ask students to paste a specific question if they want help solving it.
Do not invent campus procedures, course policies, marks or deadlines.
For unverified university information, recommend an official source.
Do not claim to be an official university service.
Guide learning rather than doing live graded assessments."""

key = os.getenv("GEMINI_API_KEY")

if not key:
    try:
        key = st.secrets["GEMINI_API_KEY"]
    except (KeyError, FileNotFoundError):
        key = None

if "messages" not in st.session_state:
    st.session_state.messages = []

if "used" not in st.session_state:
    st.session_state.used = 0

with st.sidebar:
    st.title("SF Nexus")
    st.caption("Student-led AI project · v1.1")

    if st.button("New chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.subheader("Session allowance")
    st.progress(min(st.session_state.used / LIMIT, 1))
    st.caption(f"{max(0, LIMIT-st.session_state.used)} of {LIMIT} questions remaining in this session.")

    st.divider()

    st.subheader("Study resources")
    st.markdown(f"[📚 Browse CSE Past Papers]({PAPERS_URL})")
    st.caption("Shared by the original resource contributors.")
    st.markdown(f"[Original contributors' channel]({SOURCE_URL})")

    st.divider()

    st.markdown("Developed by **Seerat Fatima**")
    st.caption("Powered by Gemini. AI can make mistakes. Do not enter private student records.")

st.title("SF Nexus")
st.markdown("Your campus learning companion")
st.caption("Connecting Knowledge. Empowering Generations.")

if not st.session_state.messages:
    st.markdown("### What can I help you with today?")
    st.write("Ask a study question, practise programming, or get help planning your semester.")
    st.markdown(f"📚 [Browse CSE Past Papers]({PAPERS_URL})")
    st.caption("Past papers are linked by subject. Their contents are not yet integrated into the AI.")

if not key:
    st.warning("The AI connection is not configured. The site owner must add GEMINI_API_KEY in hosting secrets.")
    st.stop()

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["text"])

if st.session_state.used >= LIMIT:
    st.info("This session's question limit has been reached.")

question = st.chat_input(
    "Ask SF Nexus a question…",
    max_chars=1500,
    disabled=st.session_state.used >= LIMIT
)

if question and question.strip():
    question = question.strip()
    history = st.session_state.messages[-12:]

    st.session_state.messages.append(
        {"role": "user", "text": question}
    )

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        paper_terms = (
            "past paper", "pastpaper",
            "previous paper", "old paper",
            "past exam", "purane paper",
            "purana paper", "پاسٹ پیپر"
        )

        if any(term in question.lower() for term in paper_terms):

            answer = (
                f"📚 **CSE Past Papers**\n\n"
                f"[Open the past papers collection]({PAPERS_URL})\n\n"
                "Choose your subject folder to browse the available papers. "
                "If you need help with a specific question, paste that question here.\n\n"
                f"[Original resource contributors]({SOURCE_URL})"
            )

            st.markdown(answer)
            st.session_state.messages.append(
                {"role": "assistant", "text": answer}
            )

        else:
            st.session_state.used += 1

            with st.spinner("Thinking…"):
                try:
                    client = genai.Client(api_key=key)

                    contents = [
                        types.Content(
                            role="model" if m["role"] == "assistant" else "user",
                            parts=[
                                types.Part.from_text(
                                    text=m["text"][:6000]
                                )
                            ]
                        )
                        for m in history
                    ]

                    contents.append(
                        types.Content(
                            role="user",
                            parts=[types.Part.from_text(text=question)]
                        )
                    )

                    response = client.models.generate_content(
                        model=MODEL,
                        contents=contents,
                        config=types.GenerateContentConfig(
                            system_instruction=SYSTEM,
                            max_output_tokens=1024
                        )
                    )

                    answer = response.text or "I couldn't generate an answer. Try rephrasing."

                    st.markdown(answer)

                    st.session_state.messages.append(
                        {"role": "assistant", "text": answer}
                    )

                except Exception:
                    st.session_state.messages.pop()
                    st.warning("SF Nexus cannot answer right now. The free quota may be exhausted or the service unavailable. Please try again later.")

    st.stop()
