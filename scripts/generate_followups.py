#!/usr/bin/env python3
"""Génération de relances e-mail personnalisées par LLM.

Pour chaque prospect d'un CSV (nom, entreprise, contexte, dernier_contact),
le script rédige une relance courte, personnalisée et orientée valeur, puis
écrit le tout dans un CSV prêt à être importé dans votre outil d'e-mailing.

Usage :
    python generate_followups.py --input prospects.csv --output relances.csv \
        --ton professionnel --signature "Boubacar Bah"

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

SYSTEM_PROMPT = """Tu rédiges des e-mails de relance commerciale en français.
Règles :
- 90 mots maximum, ton {ton} mais humain, jamais insistant ;
- une accroche liée au contexte du prospect, une proposition de valeur claire,
  un appel à l'action simple (proposer un créneau d'échange) ;
- pas de formules creuses ("j'espère que vous allez bien"), pas de superlatifs.
Réponds UNIQUEMENT avec un objet JSON : {{"objet": "...", "corps": "..."}}"""

logging.basicConfig(level=logging.INFO, format="%(levelname)s — %(message)s")
log = logging.getLogger("generate_followups")


def write_followup(api_key: str, prospect: dict, ton: str, signature: str) -> dict:
    """Demande au LLM une relance personnalisée pour un prospect."""
    context = "\n".join(f"{k} : {v}" for k, v in prospect.items() if v)
    payload = {
        "model": MODEL,
        "temperature": 0.6,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT.format(ton=ton)},
            {"role": "user",
             "content": f"Rédige la relance pour ce prospect :\n{context}\n\n"
                        f"Signature à utiliser : {signature}"},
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
    parser.add_argument("--input", required=True, help="CSV des prospects")
    parser.add_argument("--output", required=True, help="CSV des relances générées")
    parser.add_argument("--ton", default="professionnel",
                        help="Ton des e-mails (professionnel, chaleureux, direct…)")
    parser.add_argument("--signature", default="", help="Signature à insérer")
    args = parser.parse_args()

    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        log.error("OPENAI_API_KEY manquante (voir .env.example)")
        return 1

    with open(args.input, newline="", encoding="utf-8") as f:
        prospects = list(csv.DictReader(f))
    if not prospects:
        log.error("Aucun prospect dans %s", args.input)
        return 1

    log.info("%d relances à générer…", len(prospects))
    out_fields = list(prospects[0].keys()) + ["objet", "corps"]

    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=out_fields)
        writer.writeheader()
        for i, prospect in enumerate(prospects, 1):
            try:
                mail = write_followup(api_key, prospect, args.ton, args.signature)
                prospect.update(objet=mail.get("objet", ""), corps=mail.get("corps", ""))
                log.info("[%d/%d] %s — « %s »",
                         i, len(prospects), prospect.get("entreprise", "?"),
                         prospect["objet"])
            except Exception as exc:
                log.warning("[%d/%d] échec pour %s : %s",
                            i, len(prospects), prospect.get("entreprise", "?"), exc)
                prospect.update(objet="", corps="")
            writer.writerow(prospect)

    log.info("Terminé → %s", args.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
