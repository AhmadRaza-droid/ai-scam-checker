import os
from groq import Groq
from dotenv import load_dotenv
from .utils import keyword_scan, clean_text

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def detect_with_ai(text: str) -> dict:
    prompt = f"""You are a scam detection expert for Pakistan. Analyze this message and respond in JSON format:

Message: "{text}"

Rules:
1. Check for common Pakistani scams: lottery, bank fraud, FBR challan, job offers, prize money
2. Look for urgency tactics, suspicious links, requests for personal info
3. Consider both English and Roman Urdu text

Respond in this EXACT JSON format:
{{"verdict": "SCAM" or "SAFE", "confidence": number between 0-100, "red_flags": ["flag1", "flag2"], "advice": "actionable advice in Urdu/English", "reasoning": "brief explanation"}}"""

    try:
        response = client.chat.completions.create(
            model="llama-3.1-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a scam detection expert. Return only valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=300
        )
        import json
        result = json.loads(response.choices[0].message.content)
        return result
    except Exception as e:
        print(f"AI Error: {e}")
        return None

def detect_scam(text: str) -> dict:
    cleaned_text = clean_text(text)
    keyword_result = keyword_scan(cleaned_text)
    ai_result = detect_with_ai(cleaned_text)
    
    if ai_result:
        final_verdict = ai_result.get("verdict", "UNKNOWN")
        final_confidence = ai_result.get("confidence", 50)
        if keyword_result["score"] > 40 and final_verdict == "SCAM":
            final_confidence = min(final_confidence + 10, 100)
        return {
            "verdict": final_verdict,
            "confidence": final_confidence,
            "red_flags": ai_result.get("red_flags", []),
            "advice": ai_result.get("advice", "Please be careful with this message."),
            "reasoning": ai_result.get("reasoning", "AI analysis completed.")
        }
    else:
        if keyword_result["score"] > 50:
            return {
                "verdict": "SCAM",
                "confidence": keyword_result["score"],
                "red_flags": keyword_result["high_risk"],
                "advice": "This message contains suspicious keywords. Do not share personal information.",
                "reasoning": "Detected based on keyword analysis (AI was unavailable)."
            }
        else:
            return {
                "verdict": "SAFE",
                "confidence": 80,
                "red_flags": [],
                "advice": "No suspicious patterns detected.",
                "reasoning": "Passed keyword and AI checks."
            }