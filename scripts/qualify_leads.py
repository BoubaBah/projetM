#!/usr/bin/env python3
"""Qualification automatique de leads par LLM.

Lit un CSV de prospects (nom, entreprise, secteur, message, ...), demande à un
LLM de noter chaque lead (score 0-100), de lui attribuer une priorité et de
proposer un angle d'approche, puis écrit le résultat dans un nouveau CSV.

Usage :
    python qualify_leads.py --input leads.csv --output leads_scored.csv

Colonnes attendues dans le CSV d'entrée (adaptez CONTEXT_FIELDS au besoin) :
    nom, entreprise, secteur, message

Variables d'environnement :
    OPENAI_API_KEY  — clé API OpenAI
"""

from __future__ import annotations

import argparse
import csv
import json
import logging
import os
import sys
import urllib.request

API_URL = "https://api.openai.com/v1/chat/completions"
MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

# Colonnes du CSV utilisées comme contexte pour le LLM
CONTEXT_FIELDS = ["nom", "entreprise", "secteur", "message"]

SYSTEM_PROMPT = """Tu es un assistant commercial expert en qualification de prospects
pour une société de services B2B. Pour chaque lead, réponds UNIQUEMENT avec un
objet JSON de la forme :
{"score": <0-100>, "priorite": "haute"|"moyenne"|"basse", "angle": "<angle d'approche en une phrase>"}

Critères : clarté du besoin exprimé, adéquation avec une offre de services
(automatisation, IA, web), taille probable de l'entreprise, urgence perçue."""

logging.basicConfig(level=logging.INFO, format="%(levelname)s — %(message)s")
log = logging.getLogger("qualify_leads")


def ask_llm(api_key: str, lead: dict) -> dict:
    """Interroge le LLM pour un lead et renvoie le JSON de qualification."""
    context = "\n".join(f"{k} : {lead.get(k, '')}" for k in CONTEXT_FIELDS)
    payload = {
        "model": MODEL,
        "temperature": 0.2,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Qualifie ce lead :\n{context}"},
        ],
    }
    req = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode(),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        body = json.load(resp)
    return json.loads(body["choices"][0]["message"]["content"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="CSV des leads à qualifier")
    parser.add_argument("--output", required=True, help="CSV de sortie enrichi")
    args = parser.parse_args()

    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        log.error("OPENAI_API_KEY manquante (voir .env.example)")
        return 1

    with open(args.input, newline="", encoding="utf-8") as f:
        leads = list(csv.DictReader(f))
    if not leads:
        log.error("Aucun lead dans %s", args.input)
        return 1

    log.info("%d leads à qualifier…", len(leads))
    out_fields = list(leads[0].keys()) + ["score", "priorite", "angle"]

    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=out_fields)
        writer.writeheader()
        for i, lead in enumerate(leads, 1):
            try:
                result = ask_llm(api_key, lead)
                lead.update(
                    score=result.get("score", ""),
                    priorite=result.get("priorite", ""),
                    angle=result.get("angle", ""),
                )
                log.info("[%d/%d] %s — score %s (%s)",
                         i, len(leads), lead.get("entreprise", "?"),
                         lead["score"], lead["priorite"])
            except Exception as exc:  # on continue le lot, le lead reste non scoré
                log.warning("[%d/%d] échec pour %s : %s",
                            i, len(leads), lead.get("entreprise", "?"), exc)
                lead.update(score="", priorite="", angle="")
            writer.writerow(lead)

    log.info("Terminé → %s", args.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
