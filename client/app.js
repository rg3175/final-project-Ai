const API = "/api";
let threadId = null;

const messagesEl = document.getElementById("messages");
const chatForm = document.getElementById("chat-form");
const chatInput = document.getElementById("chat-message");

const sourceForm = document.getElementById("source-form");
const sourceList = document.getElementById("source-list");

const noteForm = document.getElementById("note-form");
const noteList = document.getElementById("note-list");

function addMessage(role, text) {
  const div = document.createElement("div");
  div.className = `message ${role}`;
  div.textContent = text;
  messagesEl.appendChild(div);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function removeButton(onClick) {
  const btn = document.createElement("button");
  btn.textContent = "✕";
  btn.onclick = onClick;
  return btn;
}

async function refreshSources() {
  const res = await fetch(`${API}/sources`);
  const sources = await res.json();
  sourceList.innerHTML = "";
  sources.forEach((s) => {
    const li = document.createElement("li");
    const label = document.createElement("span");
    label.textContent = `${s.filename} (${s.chunk_count} chunks)`;
    li.appendChild(label);
    li.appendChild(
      removeButton(async () => {
        await fetch(`${API}/sources/${s.id}`, { method: "DELETE" });
        refreshSources();
      })
    );
    sourceList.appendChild(li);
  });
}

async function refreshNotes() {
  const res = await fetch(`${API}/notes`);
  const notes = await res.json();
  noteList.innerHTML = "";
  notes.forEach((n) => {
    const li = document.createElement("li");
    const label = document.createElement("span");
    label.textContent = n.title;
    li.appendChild(label);
    li.appendChild(
      removeButton(async () => {
        await fetch(`${API}/notes/${n.id}`, { method: "DELETE" });
        refreshNotes();
      })
    );
    noteList.appendChild(li);
  });
}

sourceForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const filename = document.getElementById("source-name").value;
  const content = document.getElementById("source-content").value;
  await fetch(`${API}/sources`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ filename, content }),
  });
  sourceForm.reset();
  refreshSources();
});

noteForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const title = document.getElementById("note-title").value;
  const content = document.getElementById("note-content").value;
  await fetch(`${API}/notes`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title, content }),
  });
  noteForm.reset();
  refreshNotes();
});

chatForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const message = chatInput.value;
  addMessage("user", message);
  chatInput.value = "";

  const res = await fetch(`${API}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, thread_id: threadId }),
  });
  const data = await res.json();
  threadId = data.thread_id;
  addMessage("agent", data.content);
});

refreshSources();
refreshNotes();
