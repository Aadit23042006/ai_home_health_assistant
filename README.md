# 🏠 AI Home Health Assistant

A **non-medical, friendly health companion** built with **Streamlit** and **Google Gemini**. It lets users upload a health report (PDF), log how they feel day-to-day, and chat with an AI assistant that summarizes reports in plain language — always deferring to real specialists for diagnoses or emergencies.

---

## ✨ Features

- **Chat-based assistant** powered by Gemini (`gemini-2.5-flash`), styled as a friendly home health companion.
- **PDF health report upload & parsing** using `pdfplumber` — extracted text is fed into the assistant's context.
- **Daily health note logging** — users can jot down how they feel, saved to a local JSON file (`health_state.json`) with a timestamp.
- **Context-aware responses** — each chat response is generated using:
  - The uploaded report text (if any)
  - The user's 5 most recent logged notes
  - The user's current question
- **Strict safety guardrails** baked into the system prompt: the assistant never diagnoses, flags abnormal results for specialist follow-up, and always directs emergencies to emergency services.

---

## 🗂️ Project Structure

```
ai_home_health_assistant/
├── app.py                 # Main Streamlit application
├── requirements.txt        # Python dependencies
├── health_state.json       # Local persistence of logged health notes
├── health_state.txt        # (Auxiliary/legacy notes file)
└── .env                    # API key configuration (not committed)
```

---

## ⚙️ Requirements

- Python 3.9+
- A **Google Gemini API key**

Dependencies (see `requirements.txt`):

```
streamlit
google-generativeai
python-dotenv
pdfplumber
```

---

## 🔧 Setup

1. **Navigate into the project folder:**
   ```bash
   cd ai_home_health_assistant
   ```

2. **Create a virtual environment and install dependencies:**
   ```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure environment variables.** Create a `.env` file in the project root:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   MODEL_NAME=gemini-2.5-flash
   ```

---

## ▶️ Usage

Run the Streamlit app:

```bash
streamlit run app.py
```

Then, in the browser window that opens:

1. **(Optional)** Upload a health report PDF from the sidebar.
2. **(Optional)** Log how you're feeling in the "Log how you feel today" text box and click **Save Note**.
3. Use the chat input at the bottom to ask questions like *"Can you summarize my latest report?"* or *"I've been feeling tired — what could that mean?"*

The assistant will respond using the uploaded report (if present) and your recent notes as context.

---

## 🧠 How It Works

1. `load_state()` / `add_health_note()` manage a simple JSON store (`health_state.json`) of timestamped notes.
2. `extract_pdf_text()` uses `pdfplumber` to pull raw text out of an uploaded PDF report.
3. On each chat message, `app.py` builds a combined prompt from:
   - A fixed **system prompt** enforcing non-medical, safety-first behavior
   - The extracted report text (or a placeholder if none was uploaded)
   - The 5 most recent saved notes
   - The user's question
4. The combined prompt is sent to `model.generate_content()` (Gemini) and the response is streamed into the Streamlit chat UI.

---

## 🛡️ Safety Design

The assistant's system prompt explicitly instructs it to:
- **Never provide a medical diagnosis.**
- Summarize any uploaded report in **simple, non-medical language**.
- Note explicitly when results appear normal/clear.
- **Recommend consulting a specialist** when abnormalities or specific measurements are mentioned.
- **Always direct users to emergency services** for anything urgent.

This project is a **companion/summarization tool**, not a substitute for professional medical advice.

---

## 🛠️ Tech Stack

| Component        | Technology                |
|-------------------|----------------------------|
| UI                | Streamlit                  |
| LLM               | Google Gemini (`gemini-2.5-flash`) |
| PDF parsing       | pdfplumber                  |
| Persistence       | Local JSON file              |
| Config management | python-dotenv                |

---

## ⚠️ Limitations

- Notes and report data are stored **locally and unencrypted** in `health_state.json` — not suitable for storing real sensitive health data in production without adding proper security controls.
- No user authentication — state is shared across anyone using the same local instance.
- This is a **demo/prototype** and should not be relied upon for actual medical decision-making.

---

## 📄 License

This project is provided as-is for educational and personal use. Add a license of your choice before distributing.
