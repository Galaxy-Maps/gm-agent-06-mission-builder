> 📦 **Easy install:** this skill is part of the Galaxy Maps stack. Use the one-step installer instead of cloning by hand → [`Galaxy-Maps/gm-agent-galaxy-map-creator-skill-install`](https://github.com/Galaxy-Maps/gm-agent-galaxy-map-creator-skill-install)
>
# Mission Builder

Builds each Mission from its Learning Objective as a **single-file 3D step-gated mission player**
(Three.js r128 + GSAP): a content card over a *unique, contextual 3D scene* that illustrates each step,
navigated by Next/Back (no scroll), with start→fullscreen, an explicit outline, a `Star·Mission·Step`
pill, and a Check card with hideable answers.

Built **sequentially** — one mission at a time, carrying a `JOURNEY.md` ledger (running example,
glossary, concepts taught) so the whole course coheres start-to-finish. After drafting a mission it
dispatches [`gm-agent-06a-youtube-scout`](https://github.com/Galaxy-Maps/gm-agent-06a-youtube-scout) to
place relevant video against the actual steps, then **validates** the player (static lint +
headless-browser pass) before committing.

- `templates/mission_player_template.html` — the locked shell + card CSS; fill the two AUTHOR regions.
- `references/visual-language-spec.md` — the canon (locked patterns, screen sequence, r128 gotchas).
- `references/scene-authoring.md` — how to invent a unique contextual scene per mission.
- `scripts/validate_mission.py` — zero-dep static validator (run before every commit).

Part of the [Galaxy Maps](https://github.com/Galaxy-Maps) modular skill stack — each role in the Galaxy Map creation pipeline lives in its own repo so it can be iterated on independently.

## Install

Clone into your Claude Code skills directory:

```bash
git clone https://github.com/Galaxy-Maps/gm-agent-06-mission-builder.git ~/.claude/skills/gm-agent-06-mission-builder
```

## Provenance

Forked and modularized from [`tairea/galaxy-maps-ai-skill`](https://github.com/tairea/galaxy-maps-ai-skill). See `SKILL.md` for the full skill definition.
