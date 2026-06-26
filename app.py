import os
import json
from datetime import datetime
import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv
import pdfplumber

# ---------- 1. Configuration ----------
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-2.5-flash")

# ---------- 2. Persistence & PDF Logic ----------
def load_state():
    if not os.path.exists("health_state.json"): return {"notes": []}
    with open("health_state.json", "r") as f: return json.load(f)

def add_health_note(text):
    state = load_state()
    state["notes"].append({"timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"), "note": text})
    with open("health_state.json", "w") as f: json.dump(state, f)

def extract_pdf_text(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
    return text

# ---------- 3. System Instructions ----------
SYSTEM_PROMPT = """
You are a friendly, non-medical HOME HEALTH COMPANION.
- You are NOT a doctor; NEVER provide medical diagnoses.
- For any health report uploaded, summarize it in simple, non-medical language.
- If results are normal/clear, note that. 
- If measurements or abnormalities exist, advise the user to consult their specialist.
- For emergencies, always tell them to contact emergency services immediately.
"""

# ---------- 4. Streamlit UI ----------
st.set_page_config(page_title="AI Health Assistant", page_icon="🏠")
st.title("🏠 AI Health Assistant")

# Sidebar: File Uploader & Notes
with st.sidebar:
    uploaded_file = st.file_uploader("Upload Health Report (PDF)", type=["pdf"])
    note_text = st.text_area("Log how you feel today:")
    if st.button("Save Note"):
        add_health_note(note_text)
        st.success("Note saved!")

# Chat Logic
if "chat_history" not in st.session_state: st.session_state.chat_history = []

for msg in st.session_state.chat_history:
    with st.chat_message(msg["role"]): st.markdown(msg["content"])

if user_input := st.chat_input("Ask about your health or report..."):
    st.session_state.chat_history.append({"role": "user", "content": user_input})
    with st.chat_message("user"): st.markdown(user_input)

    # Prepare Context
    report_data = extract_pdf_text(uploaded_file) if uploaded_file else "No report provided."
    notes = [n['note'] for n in load_state()["notes"][-5:]]
    
    full_prompt = f"{SYSTEM_PROMPT}\n\nReport:\n{report_data}\n\nRecent Notes:\n{notes}\n\nQuestion: {user_input}"
    
    with st.chat_message("assistant"):
        response = model.generate_content(full_prompt).text
        st.markdown(response)
        st.session_state.chat_history.append({"role": "assistant", "content": response})