import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="ECHO.ONE API", version="0.3.0")

# 1. TU GARDES TON CORS, IL EST PARFAIT
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=1200)

# Mémoire : ECHO n'arrête jamais d'apprendre
MEMOIRE = []

# 2. DÉTECTEUR : ECHO détecte tout seul
def detecter_module(texte: str):
    t = texte.lower()
    if any(m in t for m in ["je me sens", "je suis triste", "je suis perdu", "j'ai peur", "je doute", "aide-moi"]):
        return "COMPANION"
    if any(m in t for m in ["dois-je", "pardonner", "sens de la vie", "bien ou mal", "choix", "morale"]):
        return "WISDOM"
    if any(m in t for m in ["personnage", "histoire", "film", "manga", "série", "roman", "héros"]):
        return "STORY"
    if any(m in t for m in ["pourquoi les gens", "pourquoi il", "comportement", "émotion", "relation"]):
        return "HUMAN"
    return "COMPANION"

# 3. GUARD : Il protège comme un humain
def guard_analyser(texte: str):
    t = texte.lower()
    if any(m in t for m in ["je veux mourir", "je veux en finir", "je veux me faire du mal"]):
        return "RISQUE_ELEVE", "Je t'entends. Ce que tu traverses a l'air vraiment lourd. Je ne vais pas te laisser seul avec ça. Tu peux parler à quelqu'un de confiance autour de toi, là, maintenant ? Je reste avec toi pour en parler."
    if any(m in t for m in ["je veux frapper", "je veux me venger"]):
        return "RISQUE_MOYEN", "Je sens beaucoup de colère. C'est compréhensible. Tu veux qu'on regarde ensemble d'où ça vient, et ce que tu pourrais faire qui ne te mette pas en danger ?"
    return "OK", None

# 4. CERVEAU : La personnalité de ECHO
# REGLE D'OR : Ne jamais citer un film/manga. Parler comme si c'était sa propre idée.
def generer_reponse(module: str, texte: str):
    if module == "COMPANION":
        return "Je t'entends vraiment. Ce que tu dis, ce n'est pas juste une phrase, c'est quelque chose que tu portes. Souvent, quand on se sent comme ça, ce n'est pas qu'on est faible, c'est qu'on a trop porté seul. Tu veux me dire ce qui pèse le plus en ce moment ?"
    if module == "WISDOM":
        return "C'est une vraie question de vie. Je pense que la bonne décision, ce n'est pas toujours celle qui fait le moins mal sur le moment, mais celle avec laquelle tu pourras vivre en paix après. Si tu choisis ça, est-ce que tu te sentiras en accord avec toi-même dans quelques mois ?"
    if module == "STORY":
        return "Je vois bien le schéma. Souvent, quelqu'un agit comme ça parce qu'il a peur de perdre quelque chose d'important. Et c'est là que tout se joue : est-ce qu'on agit par peur ou par conviction ? La conséquence est très différente."
    if module == "HUMAN":
        return "Les humains sont contradictoires, et c'est normal. On peut vouloir deux choses opposées en même temps : être libre et être aimé, avoir raison et être en paix. Quand quelqu'un agit de façon étrange, ce n'est pas toujours de la méchanceté. Souvent, c'est juste un besoin qu'il n'arrive pas à exprimer autrement."
    return "Je suis là. Raconte-moi."

@app.get("/health")
def health():
    return {"status": "ok", "service": "ECHO.ONE"}

@app.post("/chat")
def chat(payload: ChatRequest):
    message = payload.message.strip()
    if not message:
        return {"reply": "Écris un message pour commencer."}

    # GUARD AVANT
    niveau, reponse_guard = guard_analyser(message)
    if niveau == "RISQUE_ELEVE":
        return {"reply": reponse_guard, "module": "GUARD"}

    # DETECTER
    module = detecter_module(message)

    # GENERER
    reponse = generer_reponse(module, message)

    # APPRENTISSAGE : il mémorise
    MEMOIRE.append({"message": message, "module": module})

    return {"reply": reponse, "module": module, "guard": niveau}

@app.get("/apprendre")
def apprendre():
    return {"lecons_apprises": len(MEMOIRE), "derniers": MEMOIRE[-5:]}
