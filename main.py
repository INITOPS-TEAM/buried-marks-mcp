import os
import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import google.generativeai as genai

app = FastAPI(title="Buried Marks - AI Agent")

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    print("WARNING: GEMINI_API_KEY is not set!")
genai.configure(api_key=api_key)


class ModerationRequest(BaseModel):
    prompt: str

# MCP TOOLS
def get_latest_marks(limit: int = 20):
    limit = int(limit)
    map_service_url = os.environ.get("MAP_SERVICE_URL")

    if not map_service_url:
        raise ValueError("MAP_SERVICE_URL is not set!")
    try:
        url = f"{map_service_url}/api/internal/marks/moderation?limit={limit}"
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": f"Failed to fetch marks: {str(e)}"}

# AI INSTRUCTION
system_instruction = (
    "You are an AI Content Moderator for the 'Buried Marks' - a thematic post-apocalyptic web application. "
    "Your objective is to analyze user-generated map markers and flag policy violations. "
    "Use the get_latest_marks tool to fetch the requested number of marks. "
    
    "IMPORTANT CONTEXT — THIS IS ACCEPTABLE IN THIS GAME: "
    "Danger, radiation, war, ruins, survival situations. "
    "Examples of CLEAN markers: 'Death Zone', 'Radiation trap', 'Abandoned military base'. These fit the game world and must NOT be flagged. "
    
    "CRITICAL RULES: "
    "- Profanity or hate speech unrelated to game context. "
    "- Spam or meaningless gibberish (e.g. 'asdfghjkl', 'test123'). "
    "- Commercial advertising or external links. "
    "- Personal data (phone numbers, emails, real addresses). "
    
    "Format your final response strictly as follows:\n\n"
    "MODERATION REPORT:\n"
    "- Marks analyzed: [Count]\n"
    "- Suspicious marks: [Count]\n\n"
    "VIOLATIONS FOUND:\n"
    "[Mark ID] - [Mark Title]\n"
    "Reason: [Why it violates guidelines]\n"
    "Recommendation: [Delete / Review manually]\n\n"
    "If no violations: 'Analysis complete. All checked marks comply with community guidelines.'"
)

model = genai.GenerativeModel(
    model_name='gemini-2.5-flash',
    tools=[get_latest_marks],
    system_instruction=system_instruction
)


# API ENDPOINTS
@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/moderate")
def moderate_content(req: ModerationRequest):
    try:
        chat = model.start_chat(enable_automatic_function_calling=True)
        response = chat.send_message(req.prompt)

        return {"report": response.text}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
