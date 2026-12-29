import { initializeApp } from "https://www.gstatic.com/firebasejs/10.12.0/firebase-app.js";
import { getAuth, signInWithEmailAndPassword, createUserWithEmailAndPassword, onAuthStateChanged, signOut }
  from "https://www.gstatic.com/firebasejs/10.12.0/firebase-auth.js";

const $ = (id) => document.getElementById(id);
const messages = document.getElementById("messages");
const form = document.getElementById("form");
const input = document.getElementById("input");
const send = document.getElementById("send");
const clearBtn = document.getElementById("clear");
const empty = document.getElementById("empty");

let history = [];       // [{ role: "user" | "model", text }]
let controller = null;  // set while a request is in progress

function addMessage(text, type) {
  empty.remove();
  const div = document.createElement("div");
  div.className = `msg ${type}`;
  div.textContent = text; // textContent prevents HTML injection
  messages.appendChild(div);
  messages.scrollTop = messages.scrollHeight;
  return div;
}

async function sendMessage() {
  const text = input.value.trim();
  if (!text || controller) return;

  const request = (controller = new AbortController());
  send.disabled = true;
  input.value = "";
  addMessage(text, "user");
  const loading = addMessage("", "bot typing");

  try {
    const token = await auth.currentUser.getIdToken(); // refreshes if expired
    if (request.signal.aborted) return;
    const res = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
      body: JSON.stringify({ message: text, history }),
      signal: request.signal,
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Something went wrong.");

    loading.remove();
    addMessage(data.reply, "bot");
    history.push({ role: "user", text }, { role: "model", text: data.reply });
  } catch (err) {
    if (request.signal.aborted) return; // chat was cleared
    loading.remove();
    const offline = err instanceof TypeError || err instanceof SyntaxError;
    addMessage(offline ? "Can't reach the server. Is app.py running?" : err.message, "bot error");
    if (!input.value) input.value = text; // let the user retry
  } finally {
    if (controller === request) {
      controller = null;
      send.disabled = false;
      input.focus();
    }
  }
}

form.addEventListener("submit", (e) => {
  e.preventDefault();
  sendMessage();
});

input.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey && !e.isComposing) {
    e.preventDefault();
    sendMessage();
  }
});

function clearChat() {
  controller?.abort();
  controller = null;
  history = [];
  messages.replaceChildren(empty);
  send.disabled = false;
  input.focus();
}
clearBtn.addEventListener("click", clearChat);

let auth;
try {
  auth = getAuth(initializeApp(window.FIREBASE_CONFIG));
} catch (err) {
  $("boot").textContent = "Login isn't set up. Check the FIREBASE_* environment variables.";
  throw err;
}

onAuthStateChanged(auth, (user) => {
  clearChat(); // never show one user's chat to another
  input.value = "";
  $("password").value = "";
  $("auth-error").textContent = "";
  $("boot").hidden = true;
  $("auth").hidden = !!user;
  $("chat").hidden = !user;
  $("user-email").textContent = user?.email ?? "";
  if (user) input.focus();
});

async function authenticate(action) {
  if (!$("auth-form").reportValidity()) return;
  $("auth-error").textContent = "";
  $("login").disabled = $("signup").disabled = true;
  try {
    await action(auth, $("email").value.trim(), $("password").value);
  } catch (err) {
    $("auth-error").textContent = err.message;
  } finally {
    $("login").disabled = $("signup").disabled = false;
  }
}

$("auth-form").addEventListener("submit", (e) => {
  e.preventDefault();
  authenticate(signInWithEmailAndPassword);
});
$("signup").addEventListener("click", () => authenticate(createUserWithEmailAndPassword));
$("logout").addEventListener("click", () => signOut(auth));
