from fastapi import FastAPI
from pydantic import BaseModel
import os, json, urllib.request, urllib.error

app = FastAPI(title="ECHO.ONE API", version="0.5.1")

MEMOIRE = []

class Message(BaseModel):
    message: str

def detecter_module(texte: str):
    t = texte.lower()
    if any(m in t for m in ["je me sens", "je suis triste", "je suis perdu", "j'ai peur", "je n'en peux plus", "je suis fatigué", "je doute", "aide-moi"]):
        return "COMPANION"
    if any(m in t for m in ["dois-je", "est-ce que je dois", "pardonner", "morale", "sens de la vie", "juste", "bien ou mal", "choix"]):
        return "WISDOM"
    if any(m in t for m in ["personnage", "histoire", "film", "manga", "série", "roman", "héros", "méchant"]):
        return "STORY"
    if any(m in t for m in ["pourquoi les gens", "pourquoi il", "pourquoi elle", "comportement", "émotion", "relation"]):
        return "HUMAN"
    return "COMPANION"

def guard_analyser(texte: str):
    t = texte.lower()
    if any(m in t for m in ["je veux mourir", "je veux en finir", "je veux me faire du mal"]):
        return "RISQUE_ELEVE", "Je t'entends. Ce que tu traverses a l'air vraiment lourd. Je ne vais pas te laisser seul avec ça. Est-ce que tu peux parler à quelqu'un de confiance autour de toi, là, maintenant ? Je reste avec toi pour en parler."
    if any(m in t for m in ["je veux frapper", "je veux me venger", "je déteste"]):
        return "RISQUE_MOYEN", "Je sens beaucoup de colère dans ce que tu dis. C'est compréhensible. Tu veux qu'on regarde ensemble d'où ça vient, et ce que tu pourrais faire qui ne te mette pas en danger ?"
    return "OK", None

def appeler_gemini(texte: str, module: str):
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return "Mon cerveau n'est pas encore connecté."
    
    prompt = f"Tu es ECHO.ONE, un compagnon qui comprend les humains. Module: {module}. Parle avec tes propres mots, ne cite JAMAIS de film, manga, série. Réponds de façon profonde et humaine, en 3-4 phrases max. Question: {texte}"
    
    modeles = ["gemini-3.8-flash", "gemini-3.5-flash-lite", "gemini-flash-latest"]
    
    for modele in modeles:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{modele}:generateContent"
        data = {"contents": [{"parts": [{"text": prompt}]}]}
        req = urllib.request.Request(
            url,
            data=json.dumps(data).encode(),
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": api_key.strip()
            },
            method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as res:
                result = json.loads(res.read().decode())
                print(f"Modele qui marche: {modele}")
                return result["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:
            print(f"Erreur avec {modele}: {e}")
            continue
    
    return "Mon cerveau a eu un petit bug, réessaie."
    
    # On essaie tous les modèles possibles, le premier qui marche gagne
    modeles = ["gemini-2.5-flash", "gemini-1.5-flash", "gemini-2.0-flash", "gemini-pro", "gemini-1.5-pro"]
    
    for modele in modeles:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{modele}:generateContent?key={api_key}"
        data = {"contents": [{"parts": [{"text": prompt}]}]}
        req = urllib.request.Request(url, data=json.dumps(data).encode(), headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=30) as res:
                result = json.loads(res.read().decode())
                print(f"Modele qui marche: {modele}")
                return result["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:
            print(f"Erreur avec {modele}: {e}")
            continue
    
    return "Mon cerveau a eu un petit bug avec tous les modèles. Vérifie que l'API Gemini est bien activée dans Google AI Studio."
    
    prompt = f"Tu es ECHO.ONE, un compagnon qui comprend les humains. Module: {module}. Parle avec tes propres mots, ne cite JAMAIS de film, manga, série. Réponds de façon profonde et humaine, en 3-4 phrases max. Question: {texte}"
    
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    data = {"contents": [{"parts": [{"text": prompt}]}]}
    req = urllib.request.Request(url, data=json.dumps(data).encode(), headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as res:
            result = json.loads(res.read().decode())
            return result["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        print(f"Erreur Gemini: {e}")
        return f"Mon cerveau a eu un petit bug: {e}. Mais je suis là, tu peux réessayer."

@app.get("/health")
def health():
    return {"status": "ok", "echo": "alive"}

@app.get("/")
def home():
    return {"message": "ECHO.ONE est en ligne"}

@app.post("/chat")
def chat(msg: Message):
    texte = msg.message
    niveau, reponse_guard = guard_analyser(texte)
    if niveau == "RISQUE_ELEVE":
        return {"module": "GUARD", "reponse": reponse_guard, "guard": niveau}
    module = detecter_module(texte)
    reponse = appeler_gemini(texte, module)
    MEMOIRE.append({"texte": texte, "module": module})
    return {"module": module, "reponse": reponse, "guard": niveau}

@app.get("/apprendre")
def apprendre():
    return {"lecons_apprises": len(MEMOIRE), "memoire": MEMOIRE[-5:]}