# app.py
# FastAPI backend for IntelliChat with:
#  - /chat  -> send message, returns assistant reply
#  - /upload -> upload .txt file (multipart)
#  - /history -> get conversation history
#  - /docs endpoints are disabled by default but FastAPI auto docs available

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from dotenv import load_dotenv
from openai import OpenAI
import uuid
from typing import Optional

import rag
import memory_store

load_dotenv()
OPENAI_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_KEY:
    raise RuntimeError("OPENAI_API_KEY not set in .env")

client = OpenAI(api_key=OPENAI_KEY)

app = FastAPI(title="IntelliChat Backend")

# Allow local frontend to call
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # for local development only; lock this down for prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    user_id: str
    message: str
    use_memory: Optional[bool] = True
    use_rag: Optional[bool] = True
    top_k: Optional[int] = 3

class ChatResponse(BaseModel):
    reply: str

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(req: ChatRequest):
    user_id = req.user_id
    message = req.message

    # Save user message to memory
    memory_store.append_message(user_id, "user", message)

    # Build system / context messages
    system_prompt = "You are IntelliChat, an assistant that uses uploaded documents when provided. Be concise, helpful, and cite document snippets when appropriate."

    messages = [
        {"role": "system", "content": system_prompt},
    ]

    # Add recent history
    if req.use_memory:
        hist = memory_store.get_history(user_id, limit=20)
        for h in hist:
            role = "assistant" if h["role"] == "assistant" else "user"
            messages.append({"role": role, "content": h["text"]})

    # RAG: retrieve top-k relevant chunks and add as system context
    rag_context = ""
    if req.use_rag:
        retrieved = rag.retrieve(user_id, message, top_k=req.top_k)
        if retrieved:
            rag_context = "\n\n--- Retrieved documents ---\n"
            for i, (chunk, score) in enumerate(retrieved, start=1):
                rag_context += f"[doc {i} | score {score:.3f}]: {chunk}\n"
            messages.append({"role": "system", "content": "Use the following retrieved document snippets to help answer the user's question:\n" + rag_context})

    # Add user's message
    messages.append({"role": "user", "content": message})

    # Call OpenAI chat completions
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            max_tokens=800,
            temperature=0.2
        )
        # Depending on OpenAI SDK versions the response structure may differ.
        assistant_text = resp.choices[0].message.content
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OpenAI API error: {e}")

    # Save assistant reply
    memory_store.append_message(user_id, "assistant", assistant_text)

    return ChatResponse(reply=assistant_text)

@app.post("/upload")
async def upload_file(user_id: str = Form(...), file: UploadFile = File(...)):
    # Only accept .txt for simplicity
    if not file.filename.lower().endswith(".txt"):
        raise HTTPException(status_code=400, detail="Only .txt files supported")

    content = await file.read()
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError:
        text = content.decode("latin-1")

    doc_id = f"{uuid.uuid4().hex}_{file.filename}"
    rag.add_document(user_id, doc_id, text)

    return {"status": "ok", "doc_id": doc_id, "message": f"Uploaded and indexed {file.filename}"}

@app.get("/history")
async def get_history(user_id: str):
    return {"history": memory_store.get_history(user_id, limit=200)}

@app.get("/documents")
async def list_documents(user_id: str):
    return {"documents": rag.list_documents(user_id)}

@app.post("/clear")
async def clear(user_id: str):
    memory_store.clear_history(user_id)
    rag.clear_documents(user_id)
    return {"status": "cleared"}

# You can run with: uvicorn app:app --reload
