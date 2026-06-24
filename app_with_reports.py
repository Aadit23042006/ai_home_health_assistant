import os
import json
from datetime import datetime

import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv
import pdfplumber

# ---------- 1. Load API key from .env ----------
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
    state["notes"].append({
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "note": text
    })
    save_state(state)

def get_recent_notes(limit=10):
    state = load_state()
    return state["notes"][-limit:]

# ---------- 3. Extraction ----------
def extract_text_from_pdf(pdf_file):
    text = ""
    with pdfplumber.open(pdf_file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text.strip()

# ---------- 4. System Prompt ----------
SYSTEM_PROMPT = """
You are a gentle, friendly HOME HEALTH COMPANION assistant.
- You are NOT a doctor and do NOT give medical diagnosis.
- For any serious symptom, pain, or emergency, you ALWAYS say:
  "I am not a doctor. Please contact a doctor or emergency services immediately."

INSTRUCTIONS FOR REPORTS:
When the user uploads a report (like an eye report), your task is to:
1. Summarize the findings in simple, non-medical terms.
2. If the report contains terms like 'Normal', 'Clear', or 'Healthy', point those out.
3. If there are specific measurements or 'abnormal' findings, clearly state that 
   these are technical results that MUST be interpreted by their ophthalmologist.
4. DO NOT provide a diagnosis.
"""

def chat_with_gemini(user_message: str, report_text: str = "", recent_notes_text: str = "") -> str:
    if report_text:
        full_prompt = (
            SYSTEM_PROMPT
            + "\n\nHere is a health report from the user:\n" + report_text
            + "\n\nRecent health notes:\n" + recent_notes_text
            + "\n\nBased on this, answer:\n" + user_message
        )
    else:
        full_prompt = (
            SYSTEM_PROMPT
            + "\n\nRecent health notes:\n" + recent_notes_text
            + "\n\nAnswer the user:\n" + user_message
        )
        
    print(f"DEBUG: Data sent to Gemini: {full_prompt[:200]}")
    
    response = model.generate_content(full_prompt)
    return response.text

# ---------- 5. UI Layout ----------
st.set_page_config(page_title="AI Home Health Assistant", page_icon="🏠")
st.title("🏠 AI Home Health Assistant")

# Sidebar
uploaded_file = st.sidebar.file_uploader("Upload Health Report (PDF)", type=["pdf"])
report_text = extract_text_from_pdf(uploaded_file) if uploaded_file else ""

# Chat History
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User Input
if user_msg := st.chat_input("Type your message..."):
    st.session_state.chat_history.append({"role": "user", "content": user_msg})
    with st.chat_message("user"):
        st.markdown(user_msg)

    with st.chat_message("assistant"):
        notes = get_recent_notes(limit=5)
        notes_text = "\n".join([f"- {n['note']}" for n in notes])
        
        reply = chat_with_gemini(user_msg, report_text, notes_text)
        st.markdown(reply)
        st.session_state.chat_history.append({"role": "assistant", "content": reply})