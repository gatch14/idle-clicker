# Phase 2: Generators and Save - Context

**Gathered:** 2026-02-21
**Status:** Ready for planning

<domain>
## Phase Boundary

Players can buy generators that earn points automatically (passive pts/sec), and their progress (points + generators owned) persists across sessions. This phase adds the shop, the passive income loop, and save/load. Multipliers and prestige are separate phases.

</domain>

<decisions>
## Implementation Decisions

### Generator display
- Generators appear **below the stats block** (point counter + pts/sec at top, generator list beneath)
- Each generator row shows: **name, cost, pts/sec contribution, owned count**
- **3 generator types** in Phase 2
- Hotkey display convention: Claude's discretion

### Points/sec visibility
- **Smooth live counter** — points visibly tick up every frame from passive income (core idle satisfaction)
- Total pts/sec shown in the stats area — placement and precision: Claude's discretion
- **Total pts/sec only** — no per-row breakdown in the generator list (pts/sec shown on the row is the generator's rate, not total contribution)

### Purchase interaction
- **Silent success** — buying a generator silently increments owned count and updates cost; no flash or message
- **Can't afford**: show a brief status message (e.g. "Not enough points") that clears after a moment
- **Affordability highlight** — generators the player can currently afford are visually distinguished (brighter / marked) from those they cannot
- **Instant cost update** — after buying, the row immediately shows the new (higher) cost for the next purchase

### Claude's Discretion
- Exact hotkey labeling convention in the generator list
- Placement of pts/sec within the stats block (same line as points, or separate line)
- Decimal precision for pts/sec display
- Save/load UX (when saving occurs, what the player sees on load) — not discussed, Claude decides

</decisions>

<specifics>
## Specific Ideas

- No specific UI references provided — open to standard idle clicker terminal conventions
- The live-ticking counter is explicitly desired for idle satisfaction

</specifics>

<deferred>
## Deferred Ideas

- None — discussion stayed within phase scope

</deferred>

---

*Phase: 02-generators-and-save*
*Context gathered: 2026-02-21*
