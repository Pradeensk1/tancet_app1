from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import google.generativeai as genai
import random
import json

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_methods=["*"],
    allow_headers=["*"],
)

genai.configure(api_key="PASTE_YOUR_API_KEY_HERE")
model = genai.GenerativeModel('gemini-2.5-flash')

@app.post("/api/generate-question")
async def generate_question(request: Request):
    try:
        body = await request.json()
        asked_questions = body.get("asked", [])
        
        categories = ["Quantitative_Ability", "Computer_Awareness", "Logical_Reasoning", "English"]
        weights = [0.40, 0.40, 0.10, 0.10]
        selected_category = random.choices(categories, weights=weights, k=1)[0]
        
        # NEW: We are now asking for 5 questions at once in a JSON Array!
        prompt = f"""
        You are an expert professor designing a test for the TANCET exam.
        Generate 5 unique, highly challenging multiple-choice questions for the category: {selected_category}.
        
        CRITICAL RULE: Do NOT generate questions that are similar to any of these previous ones: {asked_questions}
        
        You must respond ONLY with a raw JSON array of objects. Do not use Markdown formatting. 
        Format EXACTLY like this:
        [
            {{
                "text": "First question text here",
                "options": ["Option A", "Option B", "Option C", "Option D"],
                "answer": "The exact text of the correct option",
                "explanation": "1-2 sentence explanation."
            }},
            {{
                "text": "Second question text here",
                "options": ["Option A", "Option B", "Option C", "Option D"],
                "answer": "The exact text of the correct option",
                "explanation": "1-2 sentence explanation."
            }}
        ]
        """
        
        response = model.generate_content(prompt)
        raw_text = response.text.replace('```json', '').replace('```', '').strip()
        
        # Parse the text into a Python list of 5 dictionaries
        ai_questions_batch = json.loads(raw_text)
        
        return {
            "category": selected_category,
            "questions_batch": ai_questions_batch # Sending the whole batch back!
        }
        
    except Exception as e:
        print(f"Server error: {e}")
        # Our safety net is still here just in case!
        return {
            "category": "Network Glitch",
            "questions_batch": [{
                "text": "The AI Tutor dropped its chalk! Please try again in a moment.",
                "options": ["Got it!"],
                "answer": "Got it!",
                "explanation": "Even AI makes mistakes. Click next to reload."
            }]
        }