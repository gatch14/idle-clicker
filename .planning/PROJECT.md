# Idle Clicker (Python Terminal)

## What This Is

Un jeu idle clicker en Python qui tourne entièrement dans le terminal. Le joueur clique pour gagner des points, achète des générateurs (5 types) et des multiplicateurs qui produisent des points automatiquement, peut prestige pour recommencer avec un bonus permanent, débloquer des achievements, et dépenser des Prestige Points dans un shop permanent. La progression est sauvegardée automatiquement à la fermeture. Zéro dépendance externe — Python stdlib uniquement.

## Core Value

Chaque session doit donner envie de revenir : la progression visible (points/sec, upgrades débloquées, prestige disponible, PP shop) crée la boucle addictive.

## Current State (v1.0 — 2026-02-22)

- **Shipped:** v1.0 MVP — 5 phases, 21 plans, 1,453 lignes Python
- **Stack:** Python 3.x, stdlib only (msvcrt/termios, os, json, dataclasses, unittest)
- **Modules:** `game.py`, `state.py`, `renderer.py`, `save.py`, `input.py`
- **Tests:** 116 unit tests, all passing
- **Known gaps:** OFFL-01/02 (offline progress), RETN-01 (auto-save timer)

## Requirements

### Validated (v1.0)

- ✓ Cliquer (touche clavier) pour gagner des points — v1.0
- ✓ Acheter des générateurs (5 types, coût croissant, points/sec) — v1.0
- ✓ Acheter des multiplicateurs (boostent clic ou production globale) — v1.0
- ✓ Système de prestige : reset + bonus permanent au-delà d'un seuil — v1.0
- ✓ Sauvegarde automatique à la fermeture (fichier JSON local, atomique) — v1.0
- ✓ Chargement automatique de la sauvegarde au lancement — v1.0
- ✓ Interface terminal rafraîchie dynamiquement (lisible, claire) — v1.0
- ✓ Aucune dépendance externe — Python stdlib uniquement — v1.0
- ✓ Système d'achievements (7 entrées, notifications, persistance) — v1.0
- ✓ Prestige Shop avec PP permanents (Iron Will, Streamlined, Experienced) — v1.0

### Active

*(None — milestone complete. Define next milestone requirements with `/gsd:new-milestone`)*

### Out of Scope

- Interface graphique (tkinter, pygame) — terminal only pour rester simple
- Multijoueur — solo uniquement
- Thème / skinning — générique (points, énergie ou équivalent)
- Achats in-app ou monétisation
- **Offline progress** (OFFL-01, OFFL-02) — dépriorisé, Phase 4 sautée
- **Auto-save timer** (RETN-01) — non implémenté

## Context

- Le dossier du projet s'appelle `spaceinvader` mais le thème est générique
- Le jeu se lance avec `python game.py` sans installation supplémentaire
- Cible : une personne qui veut s'amuser, pas un dev qui cherche de l'architecture
- Rendu ANSI via ctypes SetConsoleMode sur Windows, termios sur POSIX

## Constraints

- **Tech stack**: Python 3.x, stdlib only — pas de pip install
- **Compatibilité**: doit tourner sur Windows et Linux/Mac
- **Complexité**: keep it simple — pas d'OOP excessive, code lisible

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Terminal (pas GUI) | Aucune dépendance, lancement immédiat | ✓ Fonctionne Windows + Linux |
| Générateurs + multiplicateurs | Progression plus riche, plus addictif | ✓ 5 générateurs, 4 upgrades livrés |
| Prestige system | Boucle longue terme, raison de rejouer | ✓ Reset + x1.50 bonus + PP shop |
| Sauvegarde JSON | Simple, lisible, portable | ✓ Atomique via os.replace() |
| ANSI (pas curses) | curses non disponible sur Windows stdlib | ✓ Fonctionne cross-platform |
| Non-blocking input msvcrt/termios | Pas de blocage du game loop | ✓ 20 Hz tick stable |
| int pour les points | Évite la perte de précision float à 10^15+ | ✓ Pas de régression observée |
| Frozen dataclasses pour configs | Immutable, safe, cohérent | ✓ GeneratorDef, UpgradeDef, AchievementDef, PrestigeUpgradeDef |
| Backward-compat slice-pad pour save | Old saves chargent sans crash | ✓ Toutes les migrations réussies |
| Phase 4 (offline) sautée | Priorité au shop prestige comme rétention | ⚠ OFFL-01/02 toujours ouverts |

---
*Last updated: 2026-02-22 after v1.0 milestone*
