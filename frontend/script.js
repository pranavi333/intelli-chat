// script.js - minimal client to talk with backend
const API_BASE = "http://127.0.0.1:8000";

const messagesDiv = document.getElementById("messages");
const userIdInput = document.getElementById("userId");
const messageInput = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");
const uploadForm = document.getElementById("uploadForm");
const fileInput = document.getElementById("fileInput");
const metaDiv = document.getElementById("meta");
const clearBtn = document.getElementById("clearBtn");
const listDocsBtn = document.getElementById("listDocsBtn");

function appendBubble(text, who="assistant"){
  const el = document.createElement("div");
  el.className = "bubble " + (who === "user" ? "user" : "assistant");
  el.textContent = text;
  messagesDiv.appendChild(el);
  messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

sendBtn.addEventListener("click", async () => {
  const user_id = (userIdInput.value || "user_1").trim();
  const message = (messageInput.value || "").trim();
  if(!message) return;
  appendBubble(message, "user");
  messageInput.value = "";

  try {
    const resp = await fetch(API_BASE + "/chat", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({ user_id, message, use_memory: true, use_rag: true, top_k: 3 })
    });
    const data = await resp.json();
    if(resp.ok){
      appendBubble(data.reply, "assistant");
    } else {
      appendBubble("Error: " + (data.detail || JSON.stringify(data)), "assistant");
    }
  } catch (err) {
    appendBubble("Network error: " + err.message, "assistant");
  }
});

uploadForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const user_id = (userIdInput.value || "user_1").trim();
  const file = fileInput.files[0];
  if(!file){ alert("Choose a .txt file"); return; }
  const formData = new FormData();
  formData.append("user_id", user_id);
  formData.append("file", file);

  try {
    const resp = await fetch(API_BASE + "/upload", { method: "POST", body: formData });
    const data = await resp.json();
    if(resp.ok){
      metaDiv.textContent = "Upload OK: " + data.message;
    } else {
      metaDiv.textContent = "Upload error: " + (data.detail || JSON.stringify(data));
    }
  } catch(err){
    metaDiv.textContent = "Network error: " + err.message;
  }
});

clearBtn.addEventListener("click", async () => {
  const user_id = (userIdInput.value || "user_1").trim();
  const resp = await fetch(API_BASE + "/clear", { method: "POST", headers: {"Content-Type":"application/json"}, body: JSON.stringify({ user_id })});
  const data = await resp.json();
  metaDiv.textContent = "Cleared memory and docs.";
});

listDocsBtn.addEventListener("click", async () => {
  const user_id = (userIdInput.value || "user_1").trim();
  const resp = await fetch(API_BASE + `/documents?user_id=${encodeURIComponent(user_id)}`);
  const data = await resp.json();
  if(resp.ok){
    metaDiv.textContent = "Documents: " + JSON.stringify(data.documents);
  } else {
    metaDiv.textContent = "Error: " + JSON.stringify(data);
  }
});
