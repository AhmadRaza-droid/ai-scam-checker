import re
import json
import os

def clean_text(text: str) -> str:
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    return text

def load_keywords():
    try:
        with open('data/scam_keywords.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return {
            "high_risk": ["prize", "winner", "congratulations", "lottery", "bank details", "cnic", "pin", "password", "click here", "urgent", "account blocked"],
            "medium_risk": ["offer", "discount", "free", "limited time", "exclusive", "verify", "update", "confirm"]
        }

def keyword_scan(text: str) -> dict:
    text_lower = text.lower()
    keywords = load_keywords()
    high_risk_found = [kw for kw in keywords["high_risk"] if kw in text_lower]
    medium_risk_found = [kw for kw in keywords["medium_risk"] if kw in text_lower]
    risk_score = len(high_risk_found) * 10 + len(medium_risk_found) * 5
    risk_score = min(risk_score, 100)
    return {"score": risk_score, "high_risk": high_risk_found, "medium_risk": medium_risk_found}