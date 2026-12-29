# MyChatBot

> A secure AI chatbot built with Flask and Google Gemini, protected by Firebase Authentication and deployed on Render.

[![Deployed on Render](https://img.shields.io/badge/deployed-Render-46E3B7?logo=render&logoColor=white)](https://mychatbot-nlla.onrender.com)
[![Live Demo](https://img.shields.io/badge/demo-live-brightgreen)](https://mychatbot-nlla.onrender.com)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)

## 📚 Table of Contents

- [Live Demo](#-live-demo)
- [About the Project](#-about-the-project)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Architecture](#-architecture)
- [Project Structure](#-project-structure)
- [How It Works](#-how-it-works)
- [Getting Started](#-getting-started)
- [Environment Variables](#-environment-variables)
- [Deployment on Render](#-deployment-on-render)
- [API Endpoints](#-api-endpoints)
- [Screenshots](#-screenshots)
- [Security Notes](#-security-notes)
- [Roadmap](#-roadmap)
- [Contributing](#-contributing)
- [License](#-license)
- [Author](#-author)

## 🚀 Live Demo

**Try it here: [mychatbot-nlla.onrender.com](https://mychatbot-nlla.onrender.com)**

The app runs on Render's free tier, so the first request after a period of inactivity can take about a minute.

## 📖 About the Project

MyChatBot is a web chat application that lets signed-in users talk to Google's Gemini models. It remembers the context of the current conversation, so follow-up questions work naturally.

Access is protected with Firebase Email/Password authentication. The browser sends a Firebase ID token with each chat request, and the Flask backend verifies it before calling Gemini. The Gemini API key stays on the server and is never sent to the browser.

The project uses plain HTML, CSS and JavaScript with no build step, which makes it a compact starting point for learning how to connect authentication, an AI API and cloud deployment.

## ✨ Features

- 🔐 Firebase Email/Password sign-up, login and logout
- 🛡️ ID token verification on every chat request
- 🤖 Replies powered by Google Gemini
- 💬 Conversation context within the current session
- 🧹 One-click Clear Chat
- ⌨️ Enter to send, Shift+Enter for a new line
- ⚠️ Friendly error messages
- 📱 Responsive UI with automatic dark mode
- ☁️ Ready for Render's free tier

## 🛠 Tech Stack

[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Google Gemini](https://img.shields.io/badge/Gemini_API-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)](https://ai.google.dev/)
[![Firebase](https://img.shields.io/badge/Firebase_Auth-DD2C00?style=for-the-badge&logo=firebase&logoColor=white)](https://firebase.google.com/docs/auth)
[![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)](https://developer.mozilla.org/docs/Web/HTML)
[![CSS3](https://img.shields.io/badge/CSS3-663399?style=for-the-badge&logo=css&logoColor=white)](https://developer.mozilla.org/docs/Web/CSS)
[![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)](https://developer.mozilla.org/docs/Web/JavaScript)
[![Render](https://img.shields.io/badge/Render-000000?style=for-the-badge&logo=render&logoColor=white)](https://render.com/)
[![Git](https://img.shields.io/badge/Git-F05032?style=for-the-badge&logo=git&logoColor=white)](https://git-scm.com/)
[![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/prateekt01/mychatbot)

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, vanilla JavaScript |
| Backend | Python, Flask, Gunicorn |
| AI | Google Gemini API (`google-generativeai`) |
| Authentication | Firebase JS SDK and Firebase Admin SDK |
| Hosting | Render |
| Version control | Git and GitHub |

## 🧭 Architecture

```mermaid
flowchart LR
    B["Browser<br/>HTML, CSS, JS"]
    F["Firebase Auth"]
    subgraph R["Render hosting"]
        S["Flask backend"]
    end
    G["Gemini API"]

    B -->|1. Log in| F
    F -->|2. ID token| B
    B -->|3. POST /chat with token| S
    S -->|4. Verify token with Firebase Admin SDK| S
    S -->|5. Message and history| G
    G -->|6. Reply| S
    S -->|7. JSON response| B
```

The Admin SDK verifies the token's signature on the server using Google's public certificates.

## 📁 Project Structure

```text
chatbot/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── LICENSE
├── templates/
│   └── index.html
├── static/
│   ├── style.css
│   └── script.js
└── README.md
```

## ⚙ How It Works

1. The user signs up or logs in through Firebase in the browser.
2. Firebase issues an ID token for the session.
3. The user sends a message, and the browser calls `POST /chat` with the message, the history and the token.
4. Flask verifies the token. Invalid or missing tokens get `401 Unauthorized`.
5. The backend forwards the history and new message to Gemini.
6. The reply returns as JSON and appears in the chat window.

Chat history is held in browser memory only. It is cleared on refresh or logout.

## 🏁 Getting Started

**Prerequisites:** Python 3.10+, a [Gemini API key](https://aistudio.google.com/apikey), and a [Firebase project](https://console.firebase.google.com) with Email/Password sign-in enabled and a Web app registered.

### 1. Clone the repository

```bash
git clone https://github.com/prateekt01/mychatbot.git
cd mychatbot
```

### 2. Create a virtual environment

```bash
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Fill in the values listed under [Environment Variables](#-environment-variables). Wrap the service account JSON in single quotes:

```env
FIREBASE_SERVICE_ACCOUNT_JSON='{"type":"service_account", ...}'
```

### 5. Run the app

```bash
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000).

## 🔑 Environment Variables

| Variable | Required | Description |
|---|---|---|
| `GEMINI_API_KEY` | Yes | Gemini API key from Google AI Studio |
| `FIREBASE_SERVICE_ACCOUNT_JSON` | Yes | Service account key as JSON (secret) |
| `FIREBASE_API_KEY` | Yes | Firebase web app API key |
| `FIREBASE_AUTH_DOMAIN` | Yes | For example, `project-id.firebaseapp.com` |
| `FIREBASE_PROJECT_ID` | Yes | Firebase project ID |
| `FIREBASE_APP_ID` | Yes | Firebase web app ID |
| `GEMINI_MODEL` | No | Model name, defaults to `gemini-3.8-flash` |
| `ALLOWED_ORIGINS` | No | Comma-separated CORS origins, defaults to `http://localhost:5000` |

## ☁ Deployment on Render

1. Push the code to GitHub.
2. In [Render](https://dashboard.render.com), create a new **Web Service** and connect the repository.
3. Use these settings:

| Setting | Value |
|---|---|
| Build command | `pip install -r requirements.txt` |
| Start command | `gunicorn app:app` |
| Instance type | Free |

4. Add the environment variables in the dashboard. Paste the JSON **without** surrounding quotes.
5. Deploy.

> If slow replies cause worker timeouts, use `gunicorn app:app --timeout 90`. Free services sleep when idle.

## 🔌 API Endpoints

| Route | Method | Auth | Description |
|---|---|---|---|
| `/` | GET | None | Serves the web app |
| `/chat` | POST | Bearer token | Returns a Gemini reply |
| `/verify` | GET | Bearer token | Returns the user's `uid` and `email` |

### `POST /chat`

```http
POST /chat
Authorization: Bearer <firebase_id_token>
Content-Type: application/json
```

```json
{
  "message": "What is its capital?",
  "history": [
    { "role": "user", "text": "Tell me about Rajasthan." },
    { "role": "model", "text": "Rajasthan is a state in north-western India." }
  ]
}
```

Success (`200`):

```json
{ "reply": "The capital of Rajasthan is Jaipur." }
```

Error (`401`):

```json
{ "error": "Unauthorized" }
```

## 📸 Screenshots

<!-- Add your images to a screenshots/ folder with these names -->
![Login screen](screenshots/login.png)
![Chat UI](screenshots/chat.png)

## 🔒 Security Notes

- `.env` and `serviceAccountKey.json` are listed in `.gitignore`. Never commit them.
- Production secrets are stored in Render environment variables.
- The Firebase web config is public by design. The service account JSON and Gemini key are secret.
- Sign-up is open, so any registered user can use the Gemini quota.
- If a secret is ever exposed, revoke it and create a new one.

## 🗺 Roadmap

- [ ] Stream replies as they are generated
- [ ] Save chat history per user
- [ ] Render Markdown in bot messages
- [ ] Add rate limiting and migrate to the `google-genai` SDK

## 🤝 Contributing

Contributions are welcome. Fork the repository, create a feature branch and open a pull request. For larger changes, please [open an issue](https://github.com/prateekt01/mychatbot/issues) first.

## 📄 License

Released under the [MIT License](LICENSE).

## 👤 Author

**Prateek Tripathi**

- GitHub: [@prateekt01](https://github.com/prateekt01)
- Live app: [mychatbot-nlla.onrender.com](https://mychatbot-nlla.onrender.com)
