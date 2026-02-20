# Phase 1: Core Loop - Context

**Gathered:** 2026-02-20
**Status:** Ready for planning

<domain>
## Phase Boundary

Runnable game loop where players press SPACE to earn points and see their progress in a flicker-free terminal display. No generators, saves, upgrades, or offline progress — those are later phases.

</domain>

<decisions>
## Implementation Decisions

### Terminal layout
- Minimal display: only two stats shown — "Points: X" and "Points/sec: Y"
- Stats are centered both vertically and horizontally in the terminal
- Plain label style: "Points: 1.5K" and "Points/sec: 0.0"
- Points/sec always shows one decimal place (even at zero: "0.0")
- Points display with 1 decimal when abbreviated (e.g. "1.5K"), raw integer below 1000
- One blank line separates the stats block from the hint bar
- Single footer line: "[SPACE] Click  [Q] Quit"

### Click interaction
- SPACE bar is the click key
- Clicking gives immediate counter update — no flash or "+1" indicator
- 1 point per click (flat value for Phase 1; upgrades change this in Phase 3)
- Only SPACE and Q are active keys; all other keypresses are ignored

### Claude's Discretion
- Number abbreviation thresholds (e.g. exactly at 1000 → "1.0K")
- Terminal refresh rate / game loop tick speed
- Flicker-free rendering technique (ANSI escape sequences, curses, etc.)
- How centering is calculated for different terminal sizes

</decisions>

<specifics>
## Specific Ideas

- No specific references — open to standard terminal idle game approaches
- The layout is deliberately sparse at Phase 1; more info will appear in later phases as features are added

</specifics>

<deferred>
## Deferred Ideas

- None — discussion stayed within phase scope

</deferred>

---

*Phase: 01-core-loop*
*Context gathered: 2026-02-20*
