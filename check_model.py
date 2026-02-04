import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=api_key)

print("กำลังเช็คโมเดลที่มีให้ใช้... (รอสักครู่)")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"✅ ใช้ได้: {m.name}")
except Exception as e:
    print(f"❌ Error: {e}")