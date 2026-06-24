import os
import json
from datetime import datetime
import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv

# ---------- 1. Configuration ----------
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME", "gemini-1.5-flash")

if not API_KEY:
    st.error("GEMINI_API_KEY not found in .env file")
    st.stop()

genai.configure(api_key=API_KEY)
model = genai.GenerativeModel(MODEL_NAME)

# ---------- 2. Data Persistence ----------
STATE_FILE = "health_state.json"

def load_state():
    if not os.path.exists(STATE_FILE):
        return {"notes": []}
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {"notes": []}

def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)

def add_health_note(text):
    state = load_state()
    state["notes"].append({"timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"), "note": text})
    save_state(state)

def get_recent_notes(limit=5):
    state = load_state()
    return state["notes"][-limit:]

# ---------- 3. System Prompt ----------
SYSTEM_PROMPT = """
You are a gentle, friendly HOME HEALTH COMPANION assistant.
- You are NOT a doctor and do NOT give medical diagnosis.
- You only give general wellness tips (sleep, hydration, exercise, stress, diet).
- For any serious symptom, pain, or emergency, you ALWAYS say:
  "I am not a doctor. Please contact a doctor or emergency services immediately."
"""

def chat_with_gemini(user_message, recent_notes=""):
    full_prompt = SYSTEM_PROMPT
    full_prompt += f"\n\nRECENT NOTES:\n{recent_notes}\n\nUSER MESSAGE:\n{user_message}"
    
    response = model.generate_content(full_prompt)
    return response.text

# ---------- 4. Streamlit UI ----------
st.set_page_config(page_title="AI Home Health Assistant", page_icon="🏠")
st.title("🏠 AI Home Health Assistant")

# Sidebar
st.sidebar.title("Tools")
note_text = st.sidebar.text_area("How do you feel today?")
if st.sidebar.button("Save note"):
    if note_text.strip():
        add_health_note(note_text)
        st.sidebar.success("Note saved.")

# Chat Logic
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if user_msg := st.chat_input("Type your message..."):
    st.session_state.chat_history.append({"role": "user", "content": user_msg})
    with st.chat_message("user"):
        st.markdown(user_msg)

    with st.chat_message("assistant"):
        notes = get_recent_notes()
        notes_str = "\n".join([f"- {n['note']}" for n in notes])
        
        try:
            reply = chat_with_gemini(user_msg, notes_str)
            st.markdown(reply)
            st.session_state.chat_history.append({"role": "assistant", "content": reply})
        except Exception as e:
            st.error(f"Error: {e}")