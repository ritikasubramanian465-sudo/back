from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from detoxify import Detoxify
from profanity_filter import ProfanityFilter
from langdetect import detect
import torch

app = FastAPI(title="AI Content Moderation Service")

# Initialize models lazily or globally
try:
    detox = Detoxify('original')
except Exception as e:
    print(f"Warning: Could not initialize Detoxify: {e}")
    detox = None

try:
    pf = ProfanityFilter()
except Exception as e:
    print(f"Warning: Could not initialize ProfanityFilter: {e}")
    pf = None

class ModerateRequest(BaseModel):
    content: str

class ModerateResponse(BaseModel):
    status: str
    confidence: float
    category: str

@app.post("/moderate", response_model=ModerateResponse)
async def moderate_content(request: ModerateRequest):
    content = request.content
    
    if not content or content.strip() == "":
        return ModerateResponse(status="safe", confidence=1.0, category="none")

    # 1. Profanity check
    if pf and pf.is_profane(content):
        return ModerateResponse(status="flagged", confidence=0.99, category="profanity")

    # 2. Detoxify check
    if detox:
        try:
            results = detox.predict(content)
            highest_score = 0.0
            highest_category = "none"
            
            for category, score in results.items():
                score_val = float(score) if not isinstance(score, list) else float(score[0])
                if score_val > highest_score:
                    highest_score = score_val
                    highest_category = category
                    
            if highest_score > 0.70: # Threshold for flagging
                return ModerateResponse(
                    status="flagged", 
                    confidence=highest_score, 
                    category=highest_category
                )
        except Exception as e:
            print(f"Detoxify predicting error: {e}")
            pass
            
    # Default safe
    return ModerateResponse(status="safe", confidence=0.99, category="none")

@app.get("/health")
async def health_check():
    return {"status": "ok"}
