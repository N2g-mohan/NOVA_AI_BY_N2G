from flask import Flask, request, jsonify, render_template  # type: ignore
from flask_cors import CORS  # type: ignore
from pathlib import Path
import json

# Import chatbot logic
from src.loader import load_knowledge
from src.matcher import TfidfMatcher
from src.rules_engine import match_rule

ROOT = Path(__file__).resolve().parents[0]

KNOWLEDGE_PATH = ROOT / "data" / "knowledge.json"
RULES_PATH = ROOT / "data" / "rules.json"

knowledge = load_knowledge(KNOWLEDGE_PATH)
rules = load_knowledge(RULES_PATH)

questions = [item["question"].strip().lower() for item in knowledge]
matcher = TfidfMatcher(questions)

THRESHOLD = 0.7  # High confidence threshold

def get_response(user_input: str) -> str:
    user_input = user_input.strip().lower()

    if user_input in {"exit", "quit"}:
        return "__EXIT__"

    # ✅ 1) rules first (data-driven, easy to manage)
    rule_reply = match_rule(user_input, rules)
    if rule_reply:
        return rule_reply

    # ✅ 2) TF-IDF fallback
    idx, score = matcher.best_match(user_input)

    if score >= THRESHOLD:
        return knowledge[idx]["answer"]

    return "Sorry, I don't know that yet."

app = Flask(__name__, template_folder='.')
CORS(app)  # Enable CORS for frontend

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    user_message = data.get('message', '')
    if not user_message:
        return jsonify({'response': 'Please say something!'})
    
    response = get_response(user_message)
    return jsonify({'response': response})

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)