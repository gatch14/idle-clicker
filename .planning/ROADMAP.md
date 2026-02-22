# Roadmap: Idle Clicker (Python Terminal)

## Overview

Build a complete terminal idle clicker game in Python stdlib only. The game loop progresses from a runnable shell with click mechanics, through automated generators and persistent saves, to upgrades and a prestige reset system, finishing with offline progress that rewards players for returning. Each phase delivers a playable, verifiable capability.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [x] **Phase 1: Core Loop** - Runnable game loop with click-to-earn, dynamic terminal display, and number formatting
- [x] **Phase 2: Generators and Save** - Auto-producing generators with persistent save/load (completed 2026-02-21)
- [x] **Phase 3: Upgrades and Prestige** - Multiplier upgrades and prestige reset with permanent bonus (completed 2026-02-21)
- [ ] **Phase 4: Offline Progress** - Points-while-away calculation and welcome-back summary

## Phase Details

### Phase 1: Core Loop
**Goal**: Players can open the game, click to earn points, and see their progress displayed cleanly in a flicker-free terminal
**Depends on**: Nothing (first phase)
**Requirements**: CORE-01, CORE-02, CORE-03, CORE-04, CORE-05
**Success Criteria** (what must be TRUE):
  1. Player presses a key and immediately sees their point total increase
  2. Points/sec rate is visible on screen at all times (shows 0 with no generators)
  3. Large numbers display as K/M/B/T abbreviations rather than raw digits
  4. Terminal refreshes continuously without requiring input and without visible flicker
  5. Game runs with `python game.py` on Windows and Linux/Mac without any pip install
**Plans**: 4 plans

Plans:
- [x] 01-01-PLAN.md — format_number() via TDD (K/M/B/T abbreviation, all thresholds tested)
- [x] 01-02-PLAN.md — GameState dataclass + KBHit cross-platform non-blocking keyboard reader
- [x] 01-03-PLAN.md — renderer.py ANSI flicker-free screen rendering with centering
- [x] 01-04-PLAN.md — game.py entry point, fixed-tick game loop, and human-verify checkpoint

### Phase 2: Generators and Save
**Goal**: Players can buy generators that earn points automatically, and their progress persists across sessions
**Depends on**: Phase 1
**Requirements**: GEN-01, GEN-02, GEN-03, SAVE-01, SAVE-02, SAVE-03
**Success Criteria** (what must be TRUE):
  1. Multiple generator types are available for purchase, each with a distinct hotkey, cost, and pts/sec value
  2. Generator costs increase exponentially as more are purchased
  3. Points/sec rate updates in real time as generators are bought
  4. Game state (points, generators owned) is automatically saved when the player exits
  5. Game state reloads automatically at next launch — player continues exactly where they left off
  6. Closing the game with Ctrl+C does not corrupt the save file
**Plans**: 5 plans

Plans:
- [ ] 02-01-PLAN.md — state.py extension: GeneratorDef, GENERATORS, generator_cost() via TDD, extended GameState
- [ ] 02-02-PLAN.md — save.py: atomic JSON save/load with temp-file + os.replace()
- [ ] 02-03-PLAN.md — renderer.py: generator rows with affordability highlight and dynamic content height
- [ ] 02-04-PLAN.md — game.py: purchase handler, passive income tick, save on exit, load on start
- [ ] 02-05-PLAN.md — human-verify Phase 2 end-to-end (generators, passive income, persistence)

### Phase 3: Upgrades and Prestige
**Goal**: Players have meaningful strategic decisions (upgrades) and a long-term reset loop (prestige) that keeps the game worth replaying
**Depends on**: Phase 2
**Requirements**: UPG-01, UPG-02, PRES-01, PRES-02, PRES-03
**Success Criteria** (what must be TRUE):
  1. Player can purchase upgrades that increase points earned per click
  2. Player can purchase upgrades that multiply total generator production
  3. Player can trigger a prestige reset once their total earned points cross the threshold
  4. After prestige, production starts faster than the first run due to the permanent bonus multiplier
  5. Current prestige count and active bonus multiplier are visible in the UI at all times
**Plans**: 4 plans

Plans:
- [x] 03-01-PLAN.md — UpgradeDef, UPGRADES, GameState Phase 3 fields, _recalculate_multipliers, prestige_reset via TDD
- [x] 03-02-PLAN.md — game.py upgrade/prestige handlers + total_earned tracking; save.py backward-compat schema
- [x] 03-03-PLAN.md — renderer.py prestige stats row, upgrade section, prestige trigger row
- [x] 03-04-PLAN.md — human-verify Phase 3 end-to-end (upgrades, prestige loop, UI, persistence)

### Phase 4: Offline Progress
**Goal**: Players who return after an absence are rewarded with points they earned while away, creating a reason to come back
**Depends on**: Phase 3
**Requirements**: OFFL-01, OFFL-02
**Success Criteria** (what must be TRUE):
  1. When the game loads after an absence, it calculates and credits points based on pts/sec rate and elapsed time
  2. Player sees a one-time message on startup showing how many points they earned while away
**Plans**: TBD

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3 → 4

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Core Loop | 4/4 | Complete | 2026-02-20 |
| 2. Generators and Save | 5/5 | Complete | 2026-02-21 |
| 3. Upgrades and Prestige | 4/4 | Complete | 2026-02-21 |
| 4. Offline Progress | 0/? | Not started | - |
| 5. Achievements | 3/3 | Complete | 2026-02-21 |
| 6. Prestige Shop and Generator Tiers | 5/5 | Complete | 2026-02-22 |

### Phase 5: Achievements

**Goal:** Players earn milestone achievements that unlock with status bar notifications and persist across sessions, rewarding progression and creating reasons to keep playing
**Depends on:** Phase 4
**Requirements:** RETN-02
**Plans:** 3/3 plans executed — COMPLETE (2026-02-21)

Plans:
- [x] 05-01-PLAN.md — AchievementDef + ACHIEVEMENTS (7 entries) + GameState.achievements_unlocked via TDD
- [x] 05-02-PLAN.md — game.py _check_achievements tick wiring + save.py persistence + renderer.py counter display
- [x] 05-03-PLAN.md — human-verify Phase 5 end-to-end (achievements, notifications, persistence)

### Phase 6: Prestige Shop and Generator Tiers

**Goal:** Players earn Prestige Points (PP) with each prestige reset and spend them in a persistent Prestige Shop on permanent upgrades that survive future resets. Additional generator tiers (Mine, Laboratory) extend the content ladder and give players meaningful targets to reach before prestiging.
**Depends on:** Phase 5
**Requirements:** PSHOP-01, PSHOP-02, PSHOP-03, GEN-04, GEN-05
**Plans:** 5/5 plans executed — COMPLETE (2026-02-22)

Plans:
- [x] 06-01-PLAN.md — state.py: PrestigeUpgradeDef, PRESTIGE_SHOP (3 entries), Mine+Laboratory generators, GameState PP fields, extended _recalculate_multipliers, prestige_reset PP award, effective_prestige_threshold() via TDD
- [x] 06-02-PLAN.md — save.py: extend schema for pp_balance, prestige_shop_bought, 5-generator backward-compat
- [x] 06-03-PLAN.md — game.py: prestige shop hotkey dispatch ('1','2','3'), effective prestige threshold, PP award notification
- [x] 06-04-PLAN.md — renderer.py: PP balance row, 5 generator rows, Prestige Shop section, updated prestige trigger and footer
- [x] 06-05-PLAN.md — human-verify Phase 6 end-to-end (PP economy, shop purchases, persistence, no regressions)
