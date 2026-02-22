# Requirements: Idle Clicker (Python Terminal)

**Defined:** 2026-02-20
**Core Value:** Chaque session doit donner envie de revenir — la progression visible crée la boucle addictive.

## v1 Requirements

### Core Mechanic

- [x] **CORE-01**: User can press a key to earn points (click mechanic)
- [x] **CORE-02**: User sees current points total displayed in real time
- [x] **CORE-03**: User sees current points/sec production rate in real time
- [x] **CORE-04**: Large numbers are formatted with K/M/B/T suffixes (e.g. 1.5M instead of 1500000)
- [x] **CORE-05**: Terminal display refreshes dynamically without requiring user input (ANSI-based, no flicker)

### Generators

- [x] **GEN-01**: Multiple generator types exist, each with exponential cost and a distinct points/sec value
- [x] **GEN-02**: User can purchase a generator by pressing its hotkey when they have enough points
- [x] **GEN-03**: Generators produce points automatically every game tick
- [x] **GEN-04**: Mine generator tier available (cost 12,000 pts, 47.0 pps) with [E] hotkey
- [x] **GEN-05**: Laboratory generator tier available (cost 130,000 pts, 260.0 pps) with [F] hotkey

### Upgrades

- [x] **UPG-01**: User can purchase upgrades that multiply the points earned per click
- [x] **UPG-02**: User can purchase upgrades that multiply global generator production

### Prestige

- [x] **PRES-01**: User can trigger a prestige reset once they surpass a defined point threshold
- [x] **PRES-02**: Prestige awards a permanent production multiplier that persists across resets
- [x] **PRES-03**: Current prestige count and active multiplier bonus are visible in the UI

### Save / Load

- [x] **SAVE-01**: Game state is saved automatically when the player closes the game
- [x] **SAVE-02**: Game state loads automatically when the game starts
- [x] **SAVE-03**: Save file is written atomically (temp file → rename) to prevent JSON corruption

### Offline Progress

- [ ] **OFFL-01**: On load, game calculates points earned while away based on recorded pts/sec and elapsed time
- [ ] **OFFL-02**: Player sees a one-time summary of offline gains when the game starts after an absence

## v2 Requirements

### Visual Polish

- **VIS-01**: Generator slots are hidden as `[???]` until a discovery threshold is reached (milestone reveals)
- **VIS-02**: Click combo mechanic — rapid clicks trigger a short burst multiplier

### Retention

- **RETN-01**: Timer-based auto-save (every N minutes) in addition to exit save
- [x] **RETN-02**: Achievements system with unlock notifications

### Prestige Shop

- [x] **PSHOP-01**: User earns 1 Prestige Point (PP) per prestige reset; PP balance persists across resets
- [x] **PSHOP-02**: User can purchase permanent prestige upgrades (Iron Will, Streamlined, Experienced) using PP; effects apply immediately and survive future resets
- [x] **PSHOP-03**: PP balance and prestige shop ownership state persist across game save/load

## Out of Scope

| Feature | Reason |
|---------|--------|
| Graphical UI (tkinter, pygame) | Violates stdlib-only + simplicity constraint |
| Multiplayer | Out of scope — solo game |
| OAuth / accounts / cloud save | Complexity far exceeds value for a local game |
| Theming / skins | Generic is fine; scope creep risk |
| Mobile / web port | Separate platform, not v1 |
| Sound effects | No stdlib audio; would require pip |

## Traceability

Which phases cover which requirements. Updated during roadmap creation.

| Requirement | Phase | Status |
|-------------|-------|--------|
| CORE-01 | Phase 1 | Complete |
| CORE-02 | Phase 1 | Complete |
| CORE-03 | Phase 1 | Complete |
| CORE-04 | Phase 1 | Complete (01-01) |
| CORE-05 | Phase 1 | Complete |
| GEN-01 | Phase 2 | Complete |
| GEN-02 | Phase 2 | Complete |
| GEN-03 | Phase 2 | Complete |
| UPG-01 | Phase 3 | Complete (03-01 state + 03-03 UI) |
| UPG-02 | Phase 3 | Complete (03-01 state + 03-03 UI) |
| PRES-01 | Phase 3 | In progress (state layer: 03-01) |
| PRES-02 | Phase 3 | In progress (state layer: 03-01) |
| PRES-03 | Phase 3 | Complete (03-03 renderer UI) |
| SAVE-01 | Phase 2 | Complete |
| SAVE-02 | Phase 2 | Complete |
| SAVE-03 | Phase 2 | Complete |
| OFFL-01 | Phase 4 | Pending |
| OFFL-02 | Phase 4 | Pending |
| RETN-02 | Phase 5 | Complete |
| GEN-04 | Phase 6 | Complete |
| GEN-05 | Phase 6 | Complete |
| PSHOP-01 | Phase 6 | Complete |
| PSHOP-02 | Phase 6 | Complete |
| PSHOP-03 | Phase 6 | Complete |

**Coverage:**
- v1 requirements: 23 total (18 original + 5 Phase 6)
- Mapped to phases: 23
- Unmapped: 0 ✓

---
*Requirements defined: 2026-02-20*
*Last updated: 2026-02-22 after 06-05 completion (PSHOP-01/02/03, GEN-04/05 all verified by human play-test)*
