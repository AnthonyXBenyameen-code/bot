const log = document.getElementById("log");
const form = document.getElementById("form");
const input = document.getElementById("input");
const send = document.getElementById("send");
const status = document.getElementById("status");

function addMessage(text, who, intent) {
  const el = document.createElement("div");
  el.className = `msg msg--${who}`;
  el.textContent = text;
  if (intent && who === "bot") {
    const tag = document.createElement("span");
    tag.className = "msg__intent";
    tag.textContent = intent;
    el.appendChild(tag);
  }
  log.appendChild(el);
  log.scrollTop = log.scrollHeight;
}

async function sendMessage(message) {
  const res = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message }),
  });
  if (!res.ok) {
    throw new Error(`Request failed: ${res.status}`);
  }
  return res.json();
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = input.value.trim();
  if (!message) return;

  addMessage(message, "user");
  input.value = "";
  input.focus();
  send.disabled = true;

  try {
    const data = await sendMessage(message);
    addMessage(data.reply, "bot", data.intent);
  } catch (err) {
    addMessage("Sorry, something went wrong reaching the server.", "bot", "error");
    console.error(err);
  } finally {
    send.disabled = false;
  }
});

(async function init() {
  try {
    const res = await fetch("/api/health");
    const data = await res.json();
    status.textContent = `online · v${data.version}`;
  } catch (_) {
    status.textContent = "offline";
  }
  addMessage("Hi! I'm Botty. Ask me the time, do some math, or just say hello.", "bot", "greeting");
})();
