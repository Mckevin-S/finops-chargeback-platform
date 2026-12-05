"""Réponse sourcée : extraits cités (mode local) ou synthèse par un LLM à partir des seuls extraits (option)."""
from __future__ import annotations

import os
from dataclasses import dataclass

import httpx

from assistant.index import Passage

CONSIGNE = ("Tu assistes un contrôleur de gestion FinOps d'une DSI bancaire. Réponds en français, uniquement à partir des extraits "
            "fournis, en citant leur numéro entre crochets. Si les extraits ne permettent pas de répondre, dis-le.")


@dataclass(frozen=True)
class Reponse:
    texte: str
    sources: list[str]
    mode: str


def construire_prompt(question: str, extraits: list[Passage]) -> str:
    blocs = "\n".join(f"[{i}] ({p.source} – {p.titre}) {p.texte}" for i, p in enumerate(extraits, 1))
    return f"Extraits :\n{blocs}\n\nQuestion : {question}"


def repondre(question: str, resultats: list[tuple[Passage, float]], client: httpx.Client | None = None) -> Reponse:
    extraits = [p for p, _ in resultats]
    sources = [f"{p.source} – {p.titre}" for p in extraits]
    if not extraits:
        return Reponse("Je ne trouve rien dans la documentation sur ce point.", [], "local")
    cle = os.environ.get("ANTHROPIC_API_KEY")
    if cle:
        c = client or httpx.Client(timeout=30)
        r = c.post("https://api.anthropic.com/v1/messages",
                   headers={"x-api-key": cle, "anthropic-version": "2023-06-01"},
                   json={"model": os.environ.get("ASSISTANT_MODELE", "claude-haiku-5-5"), "max_tokens": 600,
                         "system": CONSIGNE, "messages": [{"role": "user", "content": construire_prompt(question, extraits)}]})
        r.raise_for_status()
        return Reponse(r.json()["content"][0]["text"], sources, "llm")
    texte = "\n".join(f"[{i}] {p.titre} : {p.texte}" for i, p in enumerate(extraits, 1))
    return Reponse(texte, sources, "local")
