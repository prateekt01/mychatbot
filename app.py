import json
import logging
import os
from functools import wraps

import firebase_admin
import google.generativeai as genai
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from firebase_admin import auth, credentials
from flask_cors import CORS
from google.api_core import exceptions as gerrors

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

app = Flask(__name__)
# The app is same-origin; list any other frontends in ALLOWED_ORIGINS (comma-separated)
CORS(app, origins=os.getenv("ALLOWED_ORIGINS", "http://localhost:5000").split(","))

# Public web config, sent to the browser
FIREBASE_WEB_CONFIG = {
    "apiKey": os.getenv("FIREBASE_API_KEY", ""),
    "authDomain": os.getenv("FIREBASE_AUTH_DOMAIN", ""),
    "projectId": os.getenv("FIREBASE_PROJECT_ID", ""),
    "appId": os.getenv("FIREBASE_APP_ID", ""),
}


def init_firebase():
    """Return None on success, or a message saying what is wrong."""
    raw = os.getenv("FIREBASE_SERVICE_ACCOUNT_JSON", "").strip()
    if not raw:
        return "FIREBASE_SERVICE_ACCOUNT_JSON is not set."
    try:
        firebase_admin.initialize_app(credentials.Certificate(json.loads(raw)))
    except (ValueError, TypeError):
        return "FIREBASE_SERVICE_ACCOUNT_JSON is not a valid service account JSON."
    return None


firebase_error = init_firebase()
if firebase_error:
    logging.error(firebase_error)

if API_KEY:
    genai.configure(api_key=API_KEY, transport="rest")


def fail(message, status):
    return jsonify({"error": message}), status


def require_auth(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if firebase_error:
            return fail(f"Server setup error: {firebase_error}", 500)
        scheme, _, token = request.headers.get("Authorization", "").partition(" ")
        if scheme != "Bearer" or not token:
            return fail("Unauthorized", 401)
        try:
            request.user = auth.verify_id_token(token)
        except auth.CertificateFetchError:
            return fail("Couldn't verify your login right now. Try again.", 503)
        except Exception:
            logging.warning("Token verification failed", exc_info=True)
            return fail("Unauthorized", 401)
        return view(*args, **kwargs)

    return wrapper


@app.route("/")
def index():
    return render_template("index.html", firebase_config=FIREBASE_WEB_CONFIG)


@app.route("/verify")
@require_auth
def verify():
    return jsonify({"uid": request.user["uid"], "email": request.user.get("email")})


@app.route("/chat", methods=["POST"])
@require_auth
def chat():
    if not API_KEY or API_KEY == "your_api_key_here":
        return fail("API key is missing. Add GEMINI_API_KEY to the environment and restart.", 500)

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return fail("Invalid request.", 400)

    message = data.get("message")
    history = data.get("history", [])
    if not isinstance(message, str) or not message.strip():
        return fail("Please type a message.", 400)

    try:
        past = [
            {"role": item["role"], "parts": [str(item["text"])]}
            for item in history
            if item["role"] in ("user", "model")
        ]
    except (KeyError, TypeError):
        return fail("Invalid chat history.", 400)

    try:
        session = genai.GenerativeModel(MODEL_NAME).start_chat(history=past)
        response = session.send_message(message.strip(), request_options={"timeout": 60})
        return jsonify({"reply": response.text})
    except Exception as e:
        logging.exception("Gemini request failed")
        if isinstance(e, (gerrors.Unauthenticated, gerrors.PermissionDenied)) or "API key" in str(e):
            return fail("Your API key was rejected. Check GEMINI_API_KEY and restart.", 401)
        if isinstance(e, gerrors.NotFound):
            return fail(f"Model '{MODEL_NAME}' is not available. Set GEMINI_MODEL .", 502)
        if isinstance(e, gerrors.ResourceExhausted):
            return fail("Rate limit or quota reached. Wait a moment and try again.", 429)
        if isinstance(e, ValueError):
            return fail("Gemini returned no text, possibly due to a safety filter. Try rephrasing.", 502)
        return fail("Couldn't reach Gemini. Check the terminal for details.", 502)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
