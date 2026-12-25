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

```

## Lancement du dashboard
```bash
./scripts/run.sh            # données live Yahoo Finance (1 an, journalier, cours ajustés)
./scripts/run.sh --sample   # données d'échantillon fictives, hors ligne
```
Puis ouvrir http://localhost:8050 (dans Codespaces, ouvrir le port 8050 proposé).
Si Yahoo Finance est indisponible, l'application bascule sur l'échantillon et l'indique clairement à l'écran.

Le dashboard affiche les trois séries en base 100 (ou l'écart de chaque action vs le S&P 500), avec un choix de période (1M, 3M, 6M, 1A) et, pour chaque série, le rendement, la volatilité annualisée et la performance relative vs l'indice.

## Tests et qualité
```bash
ruff check .
ruff format --check .
pytest -q
```
Les tests tournent hors ligne sur des fixtures locales. Ces trois commandes sont lancées automatiquement par la CI GitHub Actions sur chaque PR.