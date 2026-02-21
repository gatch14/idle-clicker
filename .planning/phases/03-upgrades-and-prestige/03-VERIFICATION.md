---
phase: 03-upgrades-and-prestige
verified: 2026-02-21T00:00:00Z
status: passed
score: 7/7 must-haves verified
re_verification: false
gaps: []
human_verification:
  - test: "Prestige bonus feel — confirm post-prestige production is noticeably faster"
    expected: "1 Cursor produces ~0.15 pts/sec after first prestige (vs 0.10 before)"
    why_human: "Human play-test confirmed (Plan 04 play-test gate, approved)"
  - test: "Balance — time to reach 1M total_earned"
    expected: "5-10 minutes of active play"
    why_human: "Human play-test confirmed in Plan 04; PRESTIGE_THRESHOLD=1,000,000 kept as-is"
---

# Phase 3: Upgrades and Prestige — Verification Report

**Phase Goal:** Players can purchase upgrades that multiply click/generator output, and prestige to reset for a permanent bonus multiplier.
**Verified:** 2026-02-21
**Status:** PASSED
**Re-verification:** No — initial verification

---

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | Click upgrades (z/x) multiply points earned per click | VERIFIED | `game.py:31-32` — SPACE adds `state.click_multiplier` to both `points` and `total_earned`; `_recalculate_multipliers` sets `click_multiplier` multiplicatively from upgrades_bought |
| 2 | Generator upgrades (c/v) multiply global pts/sec | VERIFIED | `state.py:91-96` — `_recalculate_pps` applies `gen_multiplier` (set by `_recalculate_multipliers` from bought gen-kind upgrades); wired in `game.py:67-68` on purchase |
| 3 | Prestige resets run-state once total_earned >= 1,000,000 | VERIFIED | `game.py:35-43` — `elif ch == PRESTIGE_HOTKEY` checks `total_earned >= PRESTIGE_THRESHOLD`, calls `prestige_reset(state)`, sets status message with new bonus |
| 4 | "Need X more" shown when pressing P below threshold | VERIFIED | `game.py:40-43` — else branch computes `needed = PRESTIGE_THRESHOLD - state.total_earned` and formats status message |
| 5 | Permanent bonus multiplier (x1.5 per prestige) applied post-reset | VERIFIED | `state.py:95-96` — `_recalculate_pps` applies `PRESTIGE_MULTIPLIER ** state.prestige_count`; `prestige_count` incremented and NOT reset in `prestige_reset` |
| 6 | Prestige count and active bonus visible in UI at all times | VERIFIED | `renderer.py:59-60` — `line_prestige = f'Prestige: {state.prestige_count}  Bonus: x{bonus:.2f}'.center(cols)` always in frame; confirmed by renderer assertion test |
| 7 | All Phase 3 state persists across save/reload | VERIFIED | `save.py:39-44` — `prestige_count`, `upgrades_bought`, `total_earned` written; `save.py:83-91` — read with `.get()` defaults; `_recalculate_multipliers` called before `_recalculate_pps` on load |

**Score: 7/7 truths verified**

---

### Required Artifacts

#### Plan 03-01 Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `state.py` | UpgradeDef, UPGRADES, extended GameState, multiplier functions, prestige logic | VERIFIED | `class UpgradeDef` (line 26), `UPGRADES` tuple 4 entries (line 37), `GameState` Phase 3 fields (lines 59-63), `_recalculate_multipliers` (line 66), updated `_recalculate_pps` (line 84), `prestige_bonus` (line 99), `prestige_reset` (line 107) |
| `tests/test_upgrades.py` | TDD test suite — TestUpgradeDef, TestRecalculateMultipliers, TestRecalculatePps, TestPrestige | VERIFIED | 45 test cases across 7 test classes; all 45 pass; 67 total tests pass with zero regressions |

#### Plan 03-02 Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `game.py` | Upgrade purchase handler, prestige hotkey, total_earned tracking | VERIFIED | `PRESTIGE_HOTKEY` imported from state (line 13); SPACE branch (lines 31-32) adds `click_multiplier`; upgrade loop (lines 59-72); prestige elif (lines 35-43); tick gate (lines 90-94) uses fractional accumulator + `total_earned` |
| `save.py` | Extended save/load schema with prestige_count, upgrades_bought, total_earned | VERIFIED | `save()` writes all 3 Phase 3 fields (lines 42-44); `load()` reads with `.get()` defaults (lines 86-88); `_recalculate_multipliers` called before `_recalculate_pps` (lines 90-91) |

#### Plan 03-03 Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `renderer.py` | Extended _build_frame with prestige stats row, upgrade section, prestige trigger row | VERIFIED | Imports `UPGRADES, PRESTIGE_THRESHOLD, prestige_bonus` (lines 7-8); prestige stats (lines 59-60); 4-row upgrade section (lines 72-82); prestige trigger row (lines 84-87); footer with upgrade hints (lines 93-95) |

#### Plan 03-04 Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `game.py` | Fully wired upgrade and prestige handlers | VERIFIED | See Plan 03-02 above; fractional accumulator bug fix committed in `1b6a02c` during play-test |
| `save.py` | Extended save schema | VERIFIED | See Plan 03-02 above |
| `renderer.py` | Prestige stats and upgrades UI section | VERIFIED | See Plan 03-03 above |
| `state.py` | All Phase 3 data types and logic | VERIFIED | See Plan 03-01 above |

---

### Key Link Verification

| From | To | Via | Status | Details |
|------|----|-----|--------|---------|
| `game.py _handle_input SPACE branch` | `state.GameState.total_earned` | `state.total_earned += state.click_multiplier` | WIRED | `game.py:31-32` — both `points` and `total_earned` incremented by `click_multiplier` |
| `game.py _game_loop tick gate` | `state.GameState.total_earned` | `state.total_earned += earned_this_tick` | WIRED | `game.py:90-94` — fractional accumulator; `total_earned` updated each tick |
| `save.py load()` | `state._recalculate_multipliers` | called before `_recalculate_pps` | WIRED | `save.py:90-91` — explicit ordering enforced, comment documents why |
| `state.py _recalculate_pps` | `state.GameState.gen_multiplier` | `raw_pps * state.gen_multiplier * pres_bonus` | WIRED | `state.py:95-96` — formula correct; prestige bonus applied here only (not in `_recalculate_multipliers`) |
| `state.py prestige_reset` | `state.py _recalculate_pps` | internal call at end of prestige_reset | WIRED | `state.py:126` — `_recalculate_pps(state)` called after zeroing all run-state |
| `renderer.py _build_frame` | `state.GameState.prestige_count` | `prestige_bonus(state.prestige_count)` in line_prestige | WIRED | `renderer.py:59-60` — always computed, always rendered |
| `renderer.py _build_frame` | `state.GameState.upgrades_bought` | `zip(UPGRADES, state.upgrades_bought)` for upgrade rows | WIRED | `renderer.py:74-75` — iterates all 4 upgrades; bought shows [OWNED] |
| `renderer.py _build_frame` | `state.GameState.total_earned` | `total_earned >= PRESTIGE_THRESHOLD` for BOLD/DIM styling | WIRED | `renderer.py:85` — prestige trigger row affordability styling |
| `Human player pressing [Z]` | `game.py upgrade handler` | hotkey 'z' dispatched in `_handle_input` | WIRED | `game.py:59-72` — upgrade dispatch loop matches `upg.hotkey` |
| `Human player pressing [P]` | `state.py prestige_reset` | prestige hotkey branch in `_handle_input` | WIRED | `game.py:35-38` — `elif ch == PRESTIGE_HOTKEY` → `prestige_reset(state)` |

All 10 key links: WIRED.

---

### Requirements Coverage

| Requirement | Source Plans | Description | Status | Evidence |
|-------------|-------------|-------------|--------|---------|
| UPG-01 | 03-01, 03-02, 03-03 | User can purchase upgrades that multiply points earned per click | SATISFIED | `UpgradeDef` kind='click' upgrades (Better Fingers z, Sharp Nails x); `_recalculate_multipliers` sets `click_multiplier`; SPACE click adds `click_multiplier`; renderer shows affordability; all tested |
| UPG-02 | 03-01, 03-02, 03-03 | User can purchase upgrades that multiply global generator production | SATISFIED | `UpgradeDef` kind='gen' upgrades (Oiled Gears c, Turbo Mode v); `_recalculate_multipliers` sets `gen_multiplier`; `_recalculate_pps` applies `gen_multiplier`; renderer shows affordability; all tested |
| PRES-01 | 03-01, 03-02, 03-04 | User can trigger a prestige reset once they surpass a defined point threshold | SATISFIED | `PRESTIGE_THRESHOLD=1_000_000`; `game.py` prestige elif branch checks `total_earned >= PRESTIGE_THRESHOLD`; `prestige_reset` zeros run-state, increments `prestige_count`; human play-test confirmed |
| PRES-02 | 03-01, 03-02, 03-04 | Prestige awards a permanent production multiplier that persists across resets | SATISFIED | `PRESTIGE_MULTIPLIER=1.5`; `_recalculate_pps` applies `PRESTIGE_MULTIPLIER ** prestige_count`; `prestige_count` survives `prestige_reset`; `save.py` persists `prestige_count`; human play-test confirmed (x1.50 bonus) |
| PRES-03 | 03-03 | Current prestige count and active multiplier bonus are visible in the UI | SATISFIED | `renderer.py:59-60` — always-visible `line_prestige` showing count and `x{bonus:.2f}`; upgrade rows always rendered (OWNED placeholder, not hidden); prestige trigger row always rendered; renderer assertions verified programmatically |

All 5 required Phase 3 requirement IDs satisfied. REQUIREMENTS.md traceability table confirms all 5 map to Phase 3.

**Orphaned requirements check:** REQUIREMENTS.md traceability table lists no additional IDs mapped to Phase 3 beyond UPG-01, UPG-02, PRES-01, PRES-02, PRES-03. No orphans.

---

### Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
|------|------|---------|----------|--------|
| `renderer.py` | 41 | Comment containing "placeholder" in a format string docstring | Info | Non-issue — it is a code comment describing the row format, not a code placeholder |
| `renderer.py` | 109 | `# height-stable placeholder` comment | Info | Deliberate design: empty string placeholder for status line maintains constant frame height. Documented in plan and research as intentional (Pitfall 5 mitigation) |

No blockers. No warnings. Both flagged items are intentional design choices, not stubs or incomplete implementations.

---

### Human Verification Required

The following items were tested by a human during the Plan 04 play-test gate and approved. They are documented here for completeness but do not block verification.

#### 1. Click Upgrade Output Multiplication

**Test:** Buy Better Fingers (Z, cost 50). Press SPACE before and after.
**Expected:** Each click earns 2 points after purchase instead of 1.
**Why human:** Output-per-click feel requires observation during play.
**Result:** Confirmed approved (Plan 04 play-test).

#### 2. Generator Upgrade Production Doubling

**Test:** Buy Cursor (A), note pts/sec. Buy Oiled Gears (C, cost 2000). Note pts/sec after.
**Expected:** pts/sec doubles immediately.
**Why human:** Requires observing the pts/sec readout in a live game session.
**Result:** Confirmed approved (Plan 04 play-test).

#### 3. Prestige Reset and Bonus Message

**Test:** Accumulate 1M total_earned, press P.
**Expected:** Points reset to 0, generators reset, status shows "Prestige! Bonus: x1.50".
**Why human:** Requires full game session to reach threshold.
**Result:** Confirmed approved (Plan 04 play-test).

#### 4. Post-Prestige Production Boost

**Test:** After prestige, buy 1 Cursor. Observe pts/sec.
**Expected:** ~0.15 pts/sec (vs 0.10 before prestige).
**Why human:** Requires comparing two game sessions.
**Result:** Confirmed approved (Plan 04 play-test).

#### 5. Save/Load Round-Trip

**Test:** Play, buy upgrades, prestige. Press Q. Relaunch. Verify state restored.
**Expected:** prestige_count, upgrades_bought, points all restored correctly.
**Why human:** Requires exiting and relaunching the game.
**Result:** Confirmed approved (Plan 04 play-test).

---

### Commit Verification

All Phase 3 commits verified present in `git log`:

| Commit | Type | Description |
|--------|------|-------------|
| `e8dd6cd` | test | RED — failing tests for upgrades and prestige state logic |
| `def7744` | feat | GREEN — extend state.py with upgrades and prestige logic |
| `773b18f` | feat | Wire upgrade handler, prestige hotkey, total_earned in game.py |
| `6247922` | feat | Extend save.py with backward-compatible Phase 3 schema |
| `7fb3c5e` | feat | Extend renderer with prestige stats, upgrade section, prestige trigger |
| `1b6a02c` | fix | Fractional accumulator for passive income (bug found in play-test) |
| `9016c6c` | docs | Complete Phase 3 human-verify — all 5 criteria approved |

---

### Gaps Summary

None. All truths verified. All artifacts substantive and wired. All 5 requirement IDs satisfied. No anti-patterns blocking goal achievement. Human play-test completed and approved.

The only notable deviation from plans was the fractional accumulator fix (`1b6a02c`) discovered during play-test: `int(pps * TICK_INTERVAL)` was silently rounding low-pps income to 0. The fix was applied within the same play-test session and the corrected behavior was verified before Phase 3 was declared complete.

---

_Verified: 2026-02-21_
_Verifier: Claude (gsd-verifier)_
