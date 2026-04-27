from pathlib import Path

from loader import load_knowledge
from matcher import TfidfMatcher
from rules_engine import match_rule

ROOT = Path(__file__).resolve().parents[1]

KNOWLEDGE_PATH = ROOT / "data" / "knowledge.json"
RULES_PATH = ROOT / "data" / "rules.json"

knowledge = load_knowledge(KNOWLEDGE_PATH)
rules = load_knowledge(RULES_PATH)

questions = [item["question"].strip().lower() for item in knowledge]
matcher = TfidfMatcher(questions)

THRESHOLD = 0.7  # tune: ↑ fewer wrong answers, ↓ fewer "don't know"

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


if __name__ == "__main__":
    while True:
        user = input("You: ")
        reply = get_response(user)

        if reply == "__EXIT__":
            print("Chatbot: goodbye!")
            break

        print("Chatbot:", reply)
