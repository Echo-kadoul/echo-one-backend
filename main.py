
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="ECHO.ONE API", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=1200)

@app.get("/health")
def health():
    return {"status": "ok", "service": "ECHO.ONE"}

@app.post("/chat")
def chat(payload: ChatRequest):
    message = payload.message.strip()
    if not message:
        return {"reply": "Écris un message pour commencer."}

    if os.getenv("ECHO_MODE", "demo").lower() == "demo":
        return {
            "reply": (
                "Je suis le moteur de démonstration d'ÉCHO.ONE. "
                "J'ai bien reçu ton message. La prochaine version connectera "
                "un véritable modèle d'IA, avec des règles de sécurité, "
                "une distinction entre faits et interprétations, et une "
                "protection des informations personnelles."
            )
        }

    return {
        "reply": (
            "Le mode réel n'est pas encore configuré. "
            "Le serveur est prêt à recevoir cette intégration."
        )
    }
