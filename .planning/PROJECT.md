# Idle Clicker (Python Terminal)

## What This Is

Un jeu idle clicker en Python qui tourne entièrement dans le terminal. Le joueur clique (via une touche) pour gagner des points, achète des générateurs et des multiplicateurs qui produisent des points automatiquement, et peut prestige pour recommencer avec un bonus permanent. La progression est sauvegardée automatiquement à la fermeture.

## Core Value

Chaque session doit donner envie de revenir : la progression visible (points/sec, upgrades débloquées, prestige disponible) crée la boucle addictive.

## Requirements

### Validated

(None yet — ship to validate)

### Active

- [ ] Cliquer (touche clavier) pour gagner des points
- [ ] Acheter des générateurs (types multiples, coût croissant, points/sec)
- [ ] Acheter des multiplicateurs (boostent clic ou production globale)
- [ ] Système de prestige : reset + bonus permanent au-delà d'un seuil
- [ ] Sauvegarde automatique à la fermeture (fichier JSON local)
- [ ] Chargement automatique de la sauvegarde au lancement
- [ ] Interface terminal rafraîchie dynamiquement (lisible, claire)
- [ ] Aucune dépendance externe — Python stdlib uniquement

### Out of Scope

- Interface graphique (tkinter, pygame) — terminal only pour rester simple
- Multijoueur — solo uniquement
- Thème / skinning — générique (points, énergie ou équivalent)
- Achats in-app ou monétisation

## Context

- Le dossier du projet s'appelle `spaceinvader` mais le thème est générique
- Python stdlib uniquement (curses ou boucle simple avec `input()`/`os.system('clear')`)
- Le jeu doit être lancé avec `python game.py` sans installation supplémentaire
- Cible : une personne qui veut s'amuser, pas un dev qui cherche de l'architecture

## Constraints

- **Tech stack**: Python 3.x, stdlib only — pas de pip install
- **Compatibilité**: doit tourner sur Windows et Linux/Mac
- **Complexité**: keep it simple — pas d'OOP excessive, code lisible

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Terminal (pas GUI) | Aucune dépendance, lancement immédiat | — Pending |
| Générateurs + multiplicateurs | Progression plus riche, plus addictif | — Pending |
| Prestige system | Boucle longue terme, donne une raison de rejouer | — Pending |
| Sauvegarde JSON | Simple, lisible, portable | — Pending |

---
*Last updated: 2026-02-20 after initialization*
