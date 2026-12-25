# Project Scope — MarketPulse

## 1. Équipe et dépôt
- Dépôt GitHub : https://github.com/enzo852/Groupe-7-IF6-Projet
- Membres : MA Enzo, LEONG Bion, KOZMAN Mathias
- Référent : MA Enzo
- Statut : En cours de validation

### Répartition des rôles et des Issues
| Membre | Périmètre | Issues / PR |
|---|---|---|
| LEONG Bion | Couche données (`src/data/`) | #3 → PR #4 |
| KOZMAN Mathias | Analytics et tests (`src/analytics/`, `tests/`) | #1 → PR #2 |
| MA Enzo | CI, dashboard Dash, script de lancement et documentation | #5 → PR #6, #7 → PR #8, #9 |

Chaque Issue désigne un développeur et un reviewer distinct ; chaque PR est relue avant d'être mergée dans `main`.

## 2. Question financière
Sur un horizon d'un an, comment se comportent, par rapport à leur indice de référence commun (le S&P 500), deux géants technologiques américains au profil opposé : Microsoft (MSFT), pilier stable du secteur depuis plusieurs décennies, et NVIDIA (NVDA), leader en forte croissance mais exposé aux tensions géopolitiques et aux restrictions d'exportation ?

## 3. Actifs et sources
| Rôle | Symbole | Description | Place de cotation | Lien avec l'indice |
|---|---|---|---|---|
| Benchmark | `^GSPC` | S&P 500 | Indice calculé par S&P Dow Jones Indices | — |
| Instrument A | `NVDA` | NVIDIA | NASDAQ (USD) | Composante du S&P 500 |
| Instrument B | `MSFT` | Microsoft | NASDAQ (USD) | Composante du S&P 500 |

- **Source** : Yahoo Finance via `yfinance` (cours de clôture ajustés des dividendes et splits, `auto_adjust=True`).
- **Période et fréquence** : 1 an glissant, données journalières, identiques pour les trois séries. Unités : USD pour les prix, points pour l'indice, % pour les rendements.
- **Données hors ligne** : `src/data/sample_data.csv` contient des valeurs fictives, utilisées uniquement pour les tests et en secours. Elles ne sont jamais présentées comme des données LIVE (avertissement affiché dans le dashboard).

## 4. Traitement des données
- **Jours non cotés** (week-ends, jours fériés US) : absents des données Yahoo, ils ne sont pas interpolés.
- **Dates manquantes** : les trois séries sont alignées sur leurs dates communes uniquement (`align_three_series`). Les trois titres étant cotés aux États-Unis, le calendrier est quasiment identique.
- **Valeurs invalides** : les valeurs `None`, `NaN` et `inf` sont filtrées à l'acquisition et rejetées par les calculs.
- **Indisponibilité de la source** : si Yahoo Finance ne répond pas ou renvoie une série vide, le dashboard bascule sur l'échantillon et l'indique clairement.

## 5. Indicateurs (KPI) et graphiques
- **Base 100** : chaque série est normalisée à 100 à la première date commune de la période.
- **Rendement sur la période** : (dernier cours / premier cours − 1) × 100.
- **Performance relative** : rendement de l'action − rendement du S&P 500, en points de pourcentage.
- **Volatilité annualisée** : écart-type des rendements journaliers × √252, en %. Elle répond directement à la question « stable vs exposé au risque ».
- **Graphiques** : courbes des trois séries en base 100, et écart de chaque action par rapport au S&P 500.
- **Interactions** : choix de la période (1M, 3M, 6M, 1A) et de l'indicateur affiché.

## 6. Architecture
- `src/data/` : récupération et nettoyage des données
- `src/analytics/` : alignement, base 100, rendements et comparaisons
- `src/app/` : dashboard interactif Dash
- `tests/` : tests unitaires `pytest`, hors ligne
- `scripts/` : script de lancement Linux (`run.sh`)
- `.github/workflows/` : intégration continue (`ruff` + `pytest`)