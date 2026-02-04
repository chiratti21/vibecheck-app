import os
import json
import random
import time
import google.generativeai as genai
from flask import Flask, request, jsonify, send_from_directory 
from flask_cors import CORS
from dotenv import load_dotenv

# 1. Setup
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=api_key)

# Config Safety
safety_settings = [
    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
]

model = genai.GenerativeModel(model_name="gemini-1.5-flash", safety_settings=safety_settings)

app = Flask(__name__, static_folder='.') 
CORS(app)

DB_FILE = 'database.json'

def load_db():
    if not os.path.exists(DB_FILE): return []
    try:
        with open(DB_FILE, 'r', encoding='utf-8') as f: return json.load(f)
    except: return []

def save_db(data):
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def clean_json_string(text):
    text = text.strip()
    if text.startswith("```json"): text = text[7:]
    if text.startswith("```"): text = text[3:]
    if text.endswith("```"): text = text[:-3]
    return text.strip()

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    user_text = request.json.get('text', '')
    
    try:
        print(f"🔍 Analyzing: {user_text[:20]}...") 
        prompt = f"""
        Act as a sentiment analysis API. 
        Analyze the following customer feedback.
        Feedback: "{user_text}"

        Return ONLY a JSON object with this structure.
        IMPORTANT RULES: 
        1. 'summary_th', 'suggested_action', and 'topics' MUST be in THAI LANGUAGE ONLY.
        2. 'mood' MUST be in English (e.g., Happy, Angry, Mixed).
        3. 'sentiment_score' must be an integer (1-10).

        {{
            "sentiment_score": (integer 1-10),
            "mood": (string - English),
            "topics": (array of strings - Thai),
            "summary_th": (string - Thai),
            "suggested_action": (string - Thai)
        }}
        """
        response = model.generate_content(prompt)
        clean_text = clean_json_string(response.text)
        result = json.loads(clean_text)
        result['text'] = user_text
        result['id'] = str(random.randint(10000, 99999))
        
        db = load_db()
        db.append(result)
        save_db(db)
        return jsonify(result)

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return jsonify({
            "sentiment_score": 5, "mood": "System Busy", "topics": ["Error"],
            "summary_th": "ระบบไม่สามารถวิเคราะห์ได้ในขณะนี้", "suggested_action": "กรุณาลองใหม่", "text": user_text
        })

@app.route('/reviews', methods=['GET'])
def get_reviews():
    return jsonify(load_db())

@app.route('/clear', methods=['POST'])
def clear_db():
    save_db([])
    return jsonify({"message": "Database cleared!"})

if __name__ == '__main__':
    app.run(port=5000, debug=True)