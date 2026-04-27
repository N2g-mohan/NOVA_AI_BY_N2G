from __future__ import annotations
from datetime import datetime
import re
import random

def match_rule(user_input: str, rules: list[dict]) -> str | None:
    text = user_input.strip().lower()

    # tokenize words (machine -> ["machine"], "how are you" -> ["how","are","you"])
    words = re.findall(r"[a-z0-9']+", text)
    word_set = set(words)

    for rule in rules:
        patterns = [str(p).strip().lower() for p in rule.get("patterns", []) if str(p).strip()]
        rule_type = rule.get("type", "static")
        responses = rule.get("responses", [])
        if not responses:
            responses = [rule.get("response", "")]  # fallback to single response
        responses = [str(r).strip() for r in responses if str(r).strip()]

        for p in patterns:
            p_words = re.findall(r"[a-z0-9']+", p)

            # ✅ single-word patterns: match as whole word only (hi != macHIne)
            if len(p_words) == 1:
                if p_words[0] in word_set:
                    if rule_type in ["static", "warning"]:
                        if responses:
                            return random.choice(responses)
                    elif rule_type == "dynamic":
                        code = responses[0].upper() if responses else ""
                        if code == "DATE":
                            return f"Today's date is {datetime.now().strftime('%Y-%m-%d')}."
                        if code == "TIME":
                            return f"Current time is {datetime.now().strftime('%H:%M:%S')}."
                    return None

            # ✅ multi-word patterns: match phrase in text
            else:
                if p in text:
                    if rule_type in ["static", "warning"]:
                        if responses:
                            return random.choice(responses)
                    elif rule_type == "dynamic":
                        code = responses[0].upper() if responses else ""
                        if code == "DATE":
                            return f"Today's date is {datetime.now().strftime('%Y-%m-%d')}."
                        if code == "TIME":
                            return f"Current time is {datetime.now().strftime('%H:%M:%S')}."
                    return None

    return None
