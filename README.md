# 🤖 AI Automation Toolkit

**Scripts Python & workflows n8n prêts à l'emploi pour automatiser le quotidien des équipes commerciales et marketing.**

Chaque outil de ce dépôt résout un problème métier concret : qualifier des leads automatiquement, rédiger des relances personnalisées, produire le reporting hebdomadaire sans y toucher. Le tout propulsé par les LLM (OpenAI / Claude) quand c'est utile — et par du simple Python quand ça suffit.

> *Simplifier le complexe. Automatiser l'essentiel. Optimiser le reste.*

---

## 📦 Contenu

### Scripts Python (`scripts/`)

| Script | Ce qu'il fait | IA |
|---|---|---|
| [`qualify_leads.py`](scripts/qualify_leads.py) | Note et segmente une liste de prospects (CSV) : score 0-100, priorité, angle d'approche recommandé | ✅ LLM |
| [`generate_followups.py`](scripts/generate_followups.py) | Rédige une relance e-mail personnalisée pour chaque prospect à partir de son contexte | ✅ LLM |
| [`weekly_report.py`](scripts/weekly_report.py) | Agrège les ventes de la semaine (CSV) et envoie un rapport HTML par e-mail | — |

### Workflows n8n (`workflows/`)

| Workflow | Déclencheur | Ce qu'il fait |
|---|---|---|
| [`lead-qualification.json`](workflows/lead-qualification.json) | Webhook (formulaire) | Qualifie le lead via LLM → l'ajoute au Google Sheet → alerte Slack si prioritaire |
| [`veille-ia-quotidienne.json`](workflows/veille-ia-quotidienne.json) | Tous les jours à 8h | Lit des flux RSS → résume les articles clés via LLM → envoie la synthèse par e-mail |

## 🚀 Démarrage rapide

```bash
git clone https://github.com/BoubaBah/ai-automation-toolkit.git
cd ai-automation-toolkit
pip install -r requirements.txt
cp .env.example .env   # puis renseignez votre clé API

# Exemple : qualifier un fichier de leads
python scripts/qualify_leads.py --input leads.csv --output leads_scored.csv
```

Pour les workflows n8n : **Workflows → Import from file** dans votre instance n8n, puis connectez vos propres credentials (OpenAI, Google Sheets, Slack, SMTP).

## 🔐 Bonnes pratiques

- Aucune clé API dans le code : tout passe par les variables d'environnement (`.env`).
- Les workflows n8n sont fournis **sans credentials** — chacun branche les siens.
- Les scripts traitent les données par lots et journalisent chaque étape.

## 👤 Auteur

**Boubacar Bah** — Développeur IA / Automatisation IA

- Portfolio : [portfoliobah1.netlify.app](https://portfoliobah1.netlify.app/)
- LinkedIn : [boubacar-bah](https://www.linkedin.com/in/boubacar-bah-0828a6263/)
- Contact : boubacar.bah.zola@gmail.com

## 📄 Licence

[MIT](LICENSE) — utilisez, adaptez, partagez.
