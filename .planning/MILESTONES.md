# Milestones

## v1.0 MVP (Shipped: 2026-02-22)

**Phases completed:** 5 phases (1, 2, 3, 5, 6), 21 plans
**Timeline:** 2026-02-20 → 2026-02-22 (2 days)
**Code:** 1,453 lines Python, stdlib only, zero external dependencies

**Key accomplishments:**
1. Terminal idle clicker playable via `python game.py` on Windows and Linux/Mac — no pip install
2. 5 generator tiers (Cursor → Laboratory) with exponential costs and automatic passive income
3. 4 upgrades (click/gen multipliers) and prestige reset loop with x1.50 permanent bonus
4. Prestige Shop with 3 permanent PP upgrades (Iron Will / Streamlined / Experienced) surviving resets
5. 7 achievements with status bar notifications, persisted across sessions
6. Atomic JSON save/load (os.replace) with full backward-compatibility across all schema versions
7. 116 unit tests — all passing

**Known gaps (out of scope for v1.0):**
- OFFL-01 / OFFL-02: Offline progress calculation (Phase 4 skipped)
- RETN-01: Auto-save timer

**Archive:** `.planning/milestones/v1.0-ROADMAP.md`, `.planning/milestones/v1.0-REQUIREMENTS.md`

---
