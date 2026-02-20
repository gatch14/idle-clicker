# Feature Research

**Domain:** Idle clicker game (Python terminal)
**Researched:** 2026-02-20
**Confidence:** HIGH (core mechanics well-established genre with extensive documented patterns; terminal-Python specifics MEDIUM based on analogous implementations)

## Feature Landscape

### Table Stakes (Users Expect These)

Features users assume exist. Missing these = product feels incomplete.

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| Click-to-earn resource | The defining action of the genre. No click = not a clicker game. | LOW | Single keypress (e.g., spacebar) maps to "click". Must register instantly. |
| Passive generators (multiple tiers) | Every idle game since Cookie Clicker has automated producers. Players expect automation to eventually remove manual clicking. | MEDIUM | 4-6 generator types with escalating cost and output. Classic Cookie Clicker formula: `cost = base * 1.15^n`. |
| Upgrades that multiply output | Flat upgrades are boring; players expect multiplicative power spikes. | MEDIUM | Two flavors: click multipliers (boost per-click) and global multipliers (boost all production). |
| Exponentially escalating costs | The genre math contract: costs grow exponentially, giving the "always chasing the next thing" feel. | LOW | Formula is the same across all games. Without this the progression collapses too fast. |
| Persistent save/load | Players leave and return. If progress is lost they never return. | LOW | JSON file on close. Load on launch. Auto-save every N seconds as fallback. |
| Visible production rate (per/sec) | Players need to see the effect of purchases immediately. This is the core feedback loop. | LOW | Show current points/sec at all times. Updating this in real time is critical. |
| Number formatting for large values | Numbers reach millions/billions quickly. Unformatted numbers break the UI. | LOW | K/M/B/T abbreviation ladder or scientific notation. Python: `1.2M` style is readable in terminal. |
| Dynamic terminal refresh | Terminal games that require a page scroll or manual refresh feel broken. Screen must refresh in-place. | MEDIUM | Use `curses` or ANSI escape codes + `os.system('cls'/'clear')` with a loop. On Windows, ANSI works via `colorama` — but project requires stdlib only, so `curses` or raw ANSI escape + `os.system` combo. |
| Prestige / reset system | Every modern idle game has a prestige layer. Without it, the game ends when the player hits the cost wall. | MEDIUM | Reset progress beyond a threshold, award a permanent multiplier (e.g., prestige points). This is the long-term loop. |

### Differentiators (Competitive Advantage)

Features that set the product apart. Not required, but valuable.

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| Milestone unlock reveals | Hiding features until the player reaches a threshold creates discovery moments — the primary source of "just one more click" motivation. | LOW | Display locked slots as `[???]` until threshold. Reveal with a message. Costs nothing architecturally; big engagement payoff. |
| Click combo / burst mode | Short burst of rapid clicks yields a temporary multiplier. Rewards active play without punishing idling. | LOW | Track clicks in a 2-second window. If > threshold, apply a 5-second 2x multiplier. Simple timer logic. |
| Prestige tier naming / lore text | Generic "Prestige x1.5" is forgettable. Named tiers ("Apprentice", "Journeyman", "Master") create identity and a sense of narrative even in a generic game. | LOW | Pure text constants. Zero implementation cost, high perceived depth. |
| Production breakdown display | Show per-generator contribution to total/sec. Lets players make strategic upgrade decisions. | LOW | Simple loop over generators. Makes the numbers meaningful. |
| Offline progress calculation on load | When player returns, calculate how many points were generated while away (capped at e.g. 8 hours). Shows a "Welcome back! You earned X" message. | MEDIUM | Store timestamp on save. On load: `elapsed = now - saved_at`, `earned = rate * min(elapsed, cap)`. Requires rate to be persisted. |
| First-run tutorial hint sequence | For a solo dev terminal game, one line of contextual help per new unlock removes friction without a tutorial system. | LOW | A `hints_shown` set in save data. Each new feature shows its hint once. |

### Anti-Features (Commonly Requested, Often Problematic)

Features that seem good but create problems in this specific project context.

| Feature | Why Requested | Why Problematic | Alternative |
|---------|---------------|-----------------|-------------|
| GUI / graphical interface (tkinter, pygame) | "Would look better." | Violates the explicit stdlib-only constraint. Adds ~100+ lines of boilerplate, a dependency, and a cross-platform headache. The terminal aesthetic is intentional. | Invest in a clean, well-spaced curses layout. Good terminal UX beats mediocre GUI every time. |
| Sound effects | Clicker feedback feels incomplete without audio cues. | No stdlib audio without external libs. Platform-specific hacks (`winsound` on Windows only, `beepy`, etc.) break cross-platform compatibility. | Visual feedback — flashing numbers, a "COMBO!" text burst in the terminal — is sufficient. |
| Achievement/badge system | Standard in published idle games (Cookie Clicker has 600+ achievements). | High content-creation cost for a solo greenfield project. Each achievement needs text, condition, trigger, and display. | Use milestone unlocks instead: when generator count reaches 10, unlock next generator tier. Same dopamine hit, zero extra data model. |
| Cloud save / sync | "What if I use two machines?" | Requires auth, networking, a server, or a third-party service. Zero stdlib path. | Local JSON save is the right call. Document that saves are portable (copy the file). |
| Minigames (Cookie Clicker's Grimoire, Garden, etc.) | Adds variety and retention depth. | Each minigame is a separate full game design problem. 10x implementation cost for a feature that requires the core loop to be solid first. | Defer entirely. If the core loop is addictive, minigames are v2+. |
| Real-time multiplayer / leaderboard | Competitive element adds motivation. | Solo game per PROJECT.md. Network code in stdlib is possible but the game logic complexity dwarfs any multiplayer benefit. | Focus on prestige high-score visible in the UI as personal competition. |
| Infinite offline progress | Players want maximum AFK reward. | Without a cap, the player returns to a solved game. There is no decision to make, no catch-up tension. Kills the return-to-play engagement loop. | Cap offline accumulation at 4-8 hours. Show the cap to the player so it feels fair. |
| Procedurally generated upgrades | Adds variety and replayability. | Balancing hand-crafted upgrades is already the hardest part of idle game design. Procedural generation makes balance nearly impossible without extensive testing infrastructure. | Hand-craft 20-30 upgrades. Small set, deeply balanced, is better than large set poorly balanced. |
| OOP class hierarchy for game entities | Seems like clean architecture for generators/upgrades. | PROJECT.md explicitly flags "pas d'OOP excessive". A deep class tree is harder to debug, harder to balance-test, and slower to iterate on. | Use plain dicts or dataclasses. Keep the model flat. Complexity lives in the numbers, not the code structure. |

## Feature Dependencies

```
[Click-to-earn resource]
    └──requires──> [Dynamic terminal refresh]
    └──requires──> [Visible production rate]

[Passive generators]
    └──requires──> [Click-to-earn resource]  (first currency to buy generators)
    └──requires──> [Exponential cost scaling]
    └──enhances──> [Visible production rate] (rate becomes meaningful)

[Upgrades]
    └──requires──> [Passive generators]  (multipliers need something to multiply)
    └──requires──> [Click-to-earn resource]

[Prestige system]
    └──requires──> [Passive generators]  (needs late-game wall to reset against)
    └──requires──> [Persistent save]     (prestige bonus must persist across resets)
    └──enhances──> [Number formatting]   (post-prestige numbers scale much higher)

[Persistent save/load]
    └──requires──> nothing               (standalone, implement early)

[Offline progress]
    └──requires──> [Persistent save]     (needs timestamp from save)
    └──requires──> [Passive generators]  (needs a rate to project forward)

[Number formatting]
    └──requires──> nothing               (standalone utility, implement before first display)

[Milestone unlock reveals]
    └──requires──> [Passive generators]  (milestones are generator count thresholds)

[Click combo / burst mode]
    └──requires──> [Click-to-earn resource]
    └──enhances──> [Visible production rate] (combo multiplier shows in rate)
```

### Dependency Notes

- **Persistent save must come before prestige:** A prestige bonus that vanishes on restart destroys trust in the system immediately.
- **Number formatting before first display:** Once players see `1000000` unformatted it feels broken. Format from session one.
- **Generators before upgrades:** Upgrades that multiply generators require generators to exist. Build generators first, layer upgrades on top.
- **Offline progress after core loop is stable:** The rate calculation assumes a stable points/sec model. Implement offline progress in v1.x, not v1.

## MVP Definition

### Launch With (v1)

Minimum viable product — the smallest version that creates the addictive loop.

- [ ] Click-to-earn (keypress → points) — without this there is no game
- [ ] 4 generator tiers with exponential cost (e.g., base costs: 10, 100, 1000, 10000) — gives the "automation unlocks automation" progression
- [ ] 2-3 click multiplier upgrades + 2-3 global production multipliers — provides strategic decision-making
- [ ] Dynamic terminal refresh displaying: current points, points/sec, generator counts, upgrade list — core feedback loop
- [ ] Number formatting (K/M/B/T) — required from first session, not a polish step
- [ ] Persistent JSON save on exit + load on start — without this, zero retention
- [ ] Prestige system (single tier, flat multiplier e.g. 1.5x per prestige) — provides long-term loop

### Add After Validation (v1.x)

Features to add once the core loop is proven fun.

- [ ] Offline progress calculation — add when players confirm they're returning between sessions
- [ ] Milestone unlock reveals (`[???]` slots) — add once generator tier count is finalized
- [ ] Click combo/burst mode — add if active-play engagement feels flat during testing
- [ ] First-run hint sequence — add when onboarding friction is observed

### Future Consideration (v2+)

Features to defer until v1 is shipped and played.

- [ ] Second prestige tier / prestige upgrades — only meaningful if players are reaching prestige multiple times
- [ ] Production breakdown display — nice UX polish, defer until core display is stable
- [ ] Named prestige tiers — flavor, no gameplay change; zero-cost to add but zero-urgency

## Feature Prioritization Matrix

| Feature | User Value | Implementation Cost | Priority |
|---------|------------|---------------------|----------|
| Click-to-earn | HIGH | LOW | P1 |
| Dynamic terminal refresh | HIGH | MEDIUM | P1 |
| Passive generators (4 tiers) | HIGH | MEDIUM | P1 |
| Persistent save/load | HIGH | LOW | P1 |
| Number formatting | HIGH | LOW | P1 |
| Visible production rate | HIGH | LOW | P1 |
| Upgrades (multipliers) | HIGH | MEDIUM | P1 |
| Prestige system | HIGH | MEDIUM | P1 |
| Exponential cost scaling | HIGH | LOW | P1 |
| Offline progress | MEDIUM | MEDIUM | P2 |
| Milestone unlock reveals | MEDIUM | LOW | P2 |
| Click combo / burst mode | MEDIUM | LOW | P2 |
| First-run hint sequence | LOW | LOW | P2 |
| Production breakdown display | LOW | LOW | P3 |
| Named prestige tiers | LOW | LOW | P3 |

**Priority key:**
- P1: Must have for launch
- P2: Should have, add when possible
- P3: Nice to have, future consideration

## Competitor Feature Analysis

| Feature | Cookie Clicker | Idle Miner Tycoon | Clicker Heroes | Our Approach |
|---------|---------------|-------------------|----------------|--------------|
| Click action | Click giant cookie | Tap to boost | Click to deal damage | Keypress (spacebar/enter) — terminal equivalent |
| Generators | 18 building types (cursor to javascript console) | Mine shafts, elevators, management | Hired heroes with DPS | 4-6 generator tiers; fewer but deeper |
| Upgrades | 700+ upgrades | Equipment, boosts | Hero skills, ancients | 20-30 hand-crafted, each meaningful |
| Prestige | "Ascend" for heavenly chips | Season reset | Ascension for hero souls | Single-tier prestige with multiplier; complexity later |
| Offline progress | Yes, capped | Yes, aggressive push notifications | Yes | Yes, capped at 8h, no notifications (terminal) |
| Number display | Scientific notation option | Abbreviated (K/M/B) | Abbreviated | K/M/B/T abbreviations; readable in terminal |
| Achievements | 600+ | Yes | Yes | Deferred — milestone reveals serve same purpose cheaper |
| Visual theme | Cookies/absurdist humor | Mining/corporate | Fantasy RPG | Generic (points/energy) per PROJECT.md |
| Minigames | Grimoire, Garden, Stock Market | None | None | Explicitly out of scope |

## Sources

- [Incremental game — Wikipedia](https://en.wikipedia.org/wiki/Incremental_game) — comprehensive genre mechanics overview
- [Taking Games Apart: How to design a simple Idle Clicker — Medium](https://allbitsequal.medium.com/taking-games-apart-how-to-design-a-simple-idle-clicker-6ca196ef90d6) — design anatomy
- [The Math of Idle Games, Part I — Kongregate/Game Developer](https://blog.kongregate.com/the-math-of-idle-games-part-i/) — exponential cost formulas and progression math
- [How to design idle games — Machinations.io](https://machinations.io/articles/idle-games-and-how-to-design-them) — MVP definition and economy design
- [Idle Clicker Games: Best Practices — Mind Studios](https://games.themindstudios.com/post/idle-clicker-game-design-and-monetization/) — design and retention patterns
- [Lessons of my first incremental game — Game Developer](https://www.gamedeveloper.com/design/lessons-of-my-first-incremental-game) — post-mortem, scope/balance pitfalls
- [Offline Progression in Clicker Heroes — Clicker Heroes Blog](https://blog.clickerheroes.com/offline-progression-in-clicker-heroes/) — offline progress implementation patterns
- [Dealing with huge numbers in idle games — InnoGames Blog](https://blog.innogames.com/dealing-with-huge-numbers-in-idle-games/) — number formatting UX
- [The Psychology of Addiction — Medium](https://medium.com/@luc_chaoui/understanding-game-design-the-psychology-of-addiction-41128565305f) — core loop psychology (Skinner box, dopamine loops)
- [Why Are Clicker/Idle Games So Popular? — Mr. Mine Blog](https://mrmine.com/blog/why-are-clicker-idle-games-so-popular/) — genre appeal analysis

---
*Feature research for: Python terminal idle clicker game*
*Researched: 2026-02-20*
