#!/usr/bin/env python3
"""Rapport hebdomadaire automatisé : CSV de ventes → e-mail HTML.

Agrège un export CSV (date, commercial, montant, statut), calcule les
indicateurs de la semaine (CA, nombre de ventes, top commercial, taux de
conversion) et envoie un rapport HTML propre par e-mail.

Usage :
    python weekly_report.py --input ventes.csv --to direction@entreprise.fr

Variables d'environnement :
    SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD — serveur d'envoi
"""

from __future__ import annotations

import argparse
import csv
import logging
import os
import smtplib
import sys
from collections import defaultdict
from datetime import date
from email.mime.text import MIMEText

logging.basicConfig(level=logging.INFO, format="%(levelname)s — %(message)s")
log = logging.getLogger("weekly_report")


def load_sales(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def compute_kpis(sales: list[dict]) -> dict:
    """Calcule les indicateurs clés à partir des lignes de vente."""
    won = [s for s in sales if s.get("statut", "").lower() in ("gagne", "gagné", "won")]
    revenue = sum(float(s.get("montant", 0) or 0) for s in won)
    by_rep: dict[str, float] = defaultdict(float)
    for s in won:
        by_rep[s.get("commercial", "?")] += float(s.get("montant", 0) or 0)
    top_rep = max(by_rep.items(), key=lambda kv: kv[1], default=("—", 0))
    return {
        "total": len(sales),
        "won": len(won),
        "revenue": revenue,
        "conversion": (len(won) / len(sales) * 100) if sales else 0,
        "top_rep": top_rep,
    }


def build_html(kpis: dict) -> str:
    """Construit le corps HTML du rapport."""
    return f"""
    <div style="font-family:Arial,sans-serif;max-width:560px;margin:auto;color:#222">
      <h2 style="border-bottom:2px solid #222;padding-bottom:8px">
        📊 Rapport hebdomadaire — semaine du {date.today():%d/%m/%Y}
      </h2>
      <table style="width:100%;border-collapse:collapse;font-size:15px">
        <tr><td style="padding:8px 0">Chiffre d'affaires signé</td>
            <td style="text-align:right;font-weight:bold">{kpis['revenue']:,.0f} €</td></tr>
        <tr><td style="padding:8px 0">Ventes gagnées / total</td>
            <td style="text-align:right;font-weight:bold">{kpis['won']} / {kpis['total']}</td></tr>
        <tr><td style="padding:8px 0">Taux de conversion</td>
            <td style="text-align:right;font-weight:bold">{kpis['conversion']:.1f} %</td></tr>
        <tr><td style="padding:8px 0">Top commercial</td>
            <td style="text-align:right;font-weight:bold">
              {kpis['top_rep'][0]} ({kpis['top_rep'][1]:,.0f} €)</td></tr>
      </table>
      <p style="color:#888;font-size:12px;margin-top:24px">
        Rapport généré automatiquement — AI Automation Toolkit.</p>
    </div>"""


def send_mail(html: str, to: str) -> None:
    host = os.environ["SMTP_HOST"]
    port = int(os.environ.get("SMTP_PORT", 587))
    user = os.environ["SMTP_USER"]
    password = os.environ["SMTP_PASSWORD"]

    msg = MIMEText(html, "html", "utf-8")
    msg["Subject"] = f"📊 Rapport hebdo — {date.today():%d/%m/%Y}"
    msg["From"] = user
    msg["To"] = to

    with smtplib.SMTP(host, port) as smtp:
        smtp.starttls()
        smtp.login(user, password)
        smtp.send_message(msg)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="CSV des ventes de la semaine")
    parser.add_argument("--to", required=True, help="Destinataire du rapport")
    parser.add_argument("--dry-run", action="store_true",
                        help="Affiche le HTML sans envoyer d'e-mail")
    args = parser.parse_args()

    sales = load_sales(args.input)
    if not sales:
        log.error("Aucune ligne dans %s", args.input)
        return 1

    kpis = compute_kpis(sales)
    html = build_html(kpis)
    log.info("CA : %.0f € — %d/%d ventes — conversion %.1f %%",
             kpis["revenue"], kpis["won"], kpis["total"], kpis["conversion"])

    if args.dry_run:
        print(html)
        return 0

    send_mail(html, args.to)
    log.info("Rapport envoyé à %s", args.to)
    return 0


if __name__ == "__main__":
    sys.exit(main())
