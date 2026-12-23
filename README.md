# Groupe-7-IF6-Projet
# MarketPulse — Comparaison NVDA & MSFT vs S&P 500

Application Python permettant d'analyser et de comparer la performance de **NVIDIA (NVDA)** et **Microsoft (MSFT)** face à l'indice **S&P 500 (`^GSPC`)** sur une période d'un an, avec un dashboard interactif **Dash**.

## Équipe
- **Bion Leong** : Couche données (`src/data/`)
- **Mathias Kozman** : Analytics & tests (`src/analytics/`, `tests/`)
- **Enzo Ma** : Dashboard Dash, CI & documentation (`src/app/`, `.github/workflows/`)

## Installation

### Sur Linux / macOS / Codespaces
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt