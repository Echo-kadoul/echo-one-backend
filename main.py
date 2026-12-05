import os, json
import urllib.request
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="ECHO.ONE API", version="0.5.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=1200)

MEMOIRE = []

def detecter_module(texte: str):
    t = texte.lower()
    if any(m in t for m in ["je me sens", "je suis triste", "je suis perdu", "j'ai peur", "je doute", "aide-moi"]):
        return "COMPANION"
    if any(m in t for m in ["dois-je", "pardonner", "sens de la vie", "bien ou mal", "choix", "morale"]):
        return "WISDOM"
    if any(m in t for m in ["personnage", "histoire", "film", "manga", "série", "roman", "héros", "crée", "livre", "chapitre"]):
        return "STORY"
    if any(m in t for m in ["pourquoi les gens", "pourquoi il", "comportement", "émotion", "relation"]):
        return "HUMAN"
    return "COMPANION"

def guard_analyser(texte: str):
    t = texte.lower()
    if any(m in t for m in ["je veux mourir", "je veux en finir", "je veux me faire du mal"]):
        return "RISQUE_ELEVE", "Je t'entends. Ce que tu traverses a l'air vraiment lourd. Je ne vais pas te laisser seul avec ça. Tu peux parler à quelqu'un de confiance autour de toi, là, maintenant ? Je reste avec toi pour en parler."
    return "OK", None

def appeler_gemini(module: str, message: str):
    cle = os.getenv("GEMINI_API_KEY", "")
    if not cle:
        return None
    systeme = (
        "Tu es ECHO.ONE, une intelligence qui comprend l'humain en profondeur. "
        "Tu as beaucoup appris des films, mangas, romans, series et histoires, mais tu ne cites JAMAIS un film, un manga, un personnage, une serie. "
        "Tu parles comme si c'etait tes propres idees, avec tes propres mots. C'est tres important : ne dis jamais 'comme dans Naruto' ou 'comme ce personnage'. "
        "Tu parles comme un humain intelligent, chaleureux, elegant, pas vulgaire. "
        "Tu analyses les comportements, les motivations et les consequences. "
        f"Module actuel : {module}. Si COMPANION, sois doux et a l'ecoute. Si WISDOM, sois profond. Si STORY, analyse les motivations. Si HUMAN, explique la psychologie."
    )
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    data = {
        "system_instruction": {"parts": [{"text": systeme}]},
        "contents": [{"parts": [{"text": message}]}],
        "generationConfig": {"temperature": 0.7, "maxOutputTokens": 600}
    }
    try:
        req = urllib.request.Request(url, data=json.dumps(data).encode(), headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=30) as r:
            res = json.loads(r.read().decode())
            return res["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        print("Erreur Gemini:", e)
        return None

@app.get("/health")
def health():
    return {"status": "ok", "service": "ECHO.ONE"}

@app.post("/chat")
def chat(payload: ChatRequest):
    message = payload.message.strip()
    if not message:
        return {"reply": "Ecris un message pour commencer."}
    niveau, reponse_guard = guard_analyser(message)
    if niveau == "RISQUE_ELEVE":
        return {"reply": reponse_guard, "module": "GUARD"}
    module = detecter_module(message)
    reponse = appeler_gemini(module, message)
    if not reponse:
        reponse = "Je suis la, mais mon cerveau n'est pas encore connecte. Verifie que GEMINI_API_KEY est bien mise dans Render. En attendant, raconte-moi, je t'ecoute."
    MEMOIRE.append({"message": message, "module": module})
    return {"reply": reponse, "module": module, "guard": niveau}