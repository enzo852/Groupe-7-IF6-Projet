# Project Scope — MarketPulse

## 1. Équipe et dépôt
- Dépôt GitHub : https://github.com/enzo852/Groupe-7-IF6-Projet
- Membres : MA Enzo, LEONG Bion, KOZMAN Mathias 
- Statut : En cours de validation

## 2. Question financière
Sur un horizon d'un an, comment se comportent, par rapport à leur indice de référence commun (le S&P 500), deux géants technologiques américains au profil opposé : Microsoft (MSFT), pilier stable du secteur depuis plusieurs décennies, et NVIDIA (NVDA), leader en forte croissance mais exposé aux tensions géopolitiques et aux restrictions d'exportation ?

## 3. Actifs et sources
- **Benchmark** : S&P 500 (`^GSPC`)
- **Instrument A** : NVIDIA (`NVDA`)
- **Instrument B** : Microsoft (`MSFT`)
- **Source** : Yahoo Finance (`yfinance`), avec données d'échantillon locales pour les tests hors ligne.

## 4. Architecture prévue
- `src/data/` : récupération et nettoyage des données
- `src/analytics/` : alignement, base 100, rendements et comparaisons
- `src/app/` : dashboard interactif Dash
- `tests/` : tests unitaires `pytest`
- `scripts/` : script de lancement Linux (`run.sh`)
- `.github/workflows/` : intégration continue (`ruff` + `pytest`)
