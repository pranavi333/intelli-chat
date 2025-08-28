# 🤖 IntelliChat – AI Chatbot with RAG & Memory

IntelliChat is an AI-powered chatbot built using **FastAPI**, **OpenAI GPT-4o-mini**, and **Retrieval-Augmented Generation (RAG)**.  
It supports real-time chat, file uploads for context-aware answers, and remembers conversations per user session.

---

## 🚀 Features
- 💬 **Chat** – Send messages and get AI-generated responses.
- 📂 **Upload Documents** – Upload `.txt` files for context-aware answers.
- 🧠 **Memory** – Remembers past conversations for each user (`user_id`).
- 🌐 **Frontend** – Simple HTML/JS interface for chat and file uploads.
- ⚡ **Backend** – FastAPI server with OpenAI integration.

---

## 🛠️ Tech Stack
- **Backend:** Python, FastAPI
- **Frontend:** HTML, JavaScript
- **AI Model:** OpenAI GPT-4o-mini
- **Environment:** `.env` for API key
- **File Handling:** `python-multipart`

---

## ⚡ Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/<your-username>/intelli-chat.git
cd intelli-chat/backend
2. Create & Activate Virtual Environment
bash
Copy code
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
3. Install Dependencies
bash
Copy code
pip install -r requirements.txt
pip install python-multipart
4. Create .env File
Inside backend/ create a .env file:

bash
Copy code
OPENAI_API_KEY=sk-your_openai_key_here
⚠️ Never commit .env to GitHub. (It’s already added to .gitignore)

5. Run the Backend
bash
Copy code
uvicorn app:app --reload
Server runs at: http://127.0.0.1:8000

6. Open the Frontend
Open frontend/index.html in your browser.

Type messages → click Send

Upload .txt files → click Upload

🎯 Usage
Chat: AI responds in real-time.

Upload files: Adds context for RAG per user_id.

Memory: AI remembers previous messages for that session.

⚙️ Project Structure
bash
Copy code
intelli-chat/
│
├─ backend/
│   ├─ app.py            # FastAPI backend
│   ├─ rag.py            # RAG functions for context retrieval
│   ├─ memory_store.py   # Stores conversation history
│   ├─ .env              # OpenAI API key (ignored in git)
│   └─ venv/             # Virtual environment
│
└─ frontend/
    ├─ index.html        # Web UI
    └─ script.js         # JS for chat and upload
