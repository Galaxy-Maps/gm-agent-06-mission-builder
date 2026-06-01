# GM Mission — Visual Language (v2, canon)

The **constant shell** every mission renders into. Mission-builder owns the pedagogy (the 6-beat
content); this spec defines the *shell* that content is rendered into: a persistent 3D scene +
step-gated cards. Reference shell: `templates/mission_player_template.html` (single-file, Three.js
r128 + GSAP). This is v2 — amended from the original prototype spec where noted (§1, §8).

---

## 1. What is locked vs per-mission

**Locked (copy verbatim from the template):**
1. **Card + persistent 3D canvas.** A confined content **card** sits over a single persistent 3D scene.
   The card is one digestible step; the rest of the canvas is **open space that illustrates that step.**
2. **Step-gated navigation.** The page does **not** scroll. The learner advances with **Next/Back**.
3. **Camera moves between steps** to frame the object the step is about.
4. **Start screen → fullscreen**, **Complete screen → exit fullscreen**, explicit **Outline** screen,
   **context pill** `Star N · Mission N.M · Step K`, **progress rail**.
5. **Card vocabulary**: callouts (tip/warning/info), `ul.steps`, `ul.outline`, `.try-it`, `.check` +
   `<details class="reveal">`, code blocks, video embeds, buttons.

**Per-mission (you author, fresh every time) — AMENDED from the prototype:**
- The **3D environment is unique to each mission** and contextual to its content. Do **not** reuse one
  Roblox-style "checkered baseplate" art kit across a map. Each mission invents its own world (a circuit
  board, a solar system, a kitchen, a number line city, a castle…). The novelty — "you never know what
  you'll get" — is itself an engagement hook. Only the `:root` theme tokens + scene objects change; the
  structural rules above stay identical. See `scene-authoring.md`.

---

## 2. The locked refinements (R1–R6)

| # | Refinement | Rule |
|---|-----------|------|
| R1 | **Step-gated, scroll locked** | Page never scrolls. Wheel/touch suppressed except inside an overflowing card. Advance with Next (and Back). |
| R2 | **Card position alternates** | Exactly one card visible. Title is centred; the **Outline card is LEFT** (so the first title→outline scene transition plays in the open right half); steps/practice then **alternate right⇄left starting at step 1**; check & complete are centred. Consecutive cards never share a side. The empty side is the 3D illustration. |
| R3 | **Start screen → fullscreen** | First screen: title + **framed** overview (the objective text + duration/step-count live in a `.panel` so they stay readable over a dark/busy scene) + **"▶ Start Mission"** which requests fullscreen and advances. |
| R4 | **Complete screen → exit fullscreen** | Final screen: win message + bridge + **"✓ Mark Mission as Complete"** which exits fullscreen. |
| R5 | **Explicit outline screen** | The screen after Start lists steps **explicitly numbered** ("Step 1, Step 2, Step 3" + the practice). |
| R6 | **Context pill (bottom-left)** | Persistent pill reads `Star N · Mission N.M · Step K`, current segment emphasised. |

---

## 3. Canonical screen sequence

Map the 6-beat content onto this ordered set 1:1.

| Order | `id` | beat | Card position | Pill `Step` | Primary button |
|------:|------|------|---------------|-------------|----------------|
| 0 | `title`    | Hook + **framed** objective overview | center | `Intro`    | **▶ Start Mission** → *fullscreen* |
| 1 | `outline`  | Objective (explicit steps) | **left** | `Outline`  | Begin Step 1 → |
| 2…N | `step{k}`| Content (one teaching beat each) | **alternate R⇄L from step 1** | `Step k` | Next → |
| N+1 | `practice`| Practice / Try-It | next in the alternation | `Playtest` | Next → |
| N+2 | `check`   | Check Understanding | center | `Check` | Finish → |
| N+3 | `complete`| Bridge + completion | center | `Complete` | **✓ Mark Mission as Complete** → *exit fullscreen* |

- Card sides: title=center, outline=**left**, step1=right, step2=left, step3=right, … then practice continues the alternation; check & complete=center. The outline is left (not centered) so the first scene transition isn't hidden behind a centered card.
- The title's overview (objective sentence + duration/step line) sits inside a `.panel`; do not place that text bare on the canvas.
- Only `step{k}` screens are numbered (outline + pill). Practice/Check/Complete are labelled, not numbered.
- Most missions have **2–4 content steps**. If a mission needs >5 content beats, that's a signal to
  **split the mission**, not to add screens.

---

## 4. Implementation contract

The shell is driven by one declarative `SCREENS` array (template AUTHOR REGION B2). Per screen, author:
1. **Card HTML** — the beat's content, in the matching `<section class="screen" data-i="K">`.
2. **`cam`** — camera position + lookAt to frame this step's object.
3. **`flags`** — which scene illustration events are live this screen (see §6).
4. **`pill`** segments + **`next`** label (`null` = terminal, hides Next).

`data-i` on each card MUST equal its index in `SCREENS`. The fixed shell does the rest (camera tween via
GSAP, scroll-lock, fullscreen, pill, rail, render loop).

---

## 5. Card components (CSS contract — locked)

`.panel` · `.chip` (+ `green|grey|blue`) · `ul.steps` · `ul.outline` · `.callout` `.callout-tip|warning|info`
· `.try-it` · `.key` · `.code-example` (HTML-escape code!) · `.video-embed` · `.stage-video` (a
video-primary clip on the open canvas) · `.check` + `<details class="reveal">`
· buttons `.btn.btn-primary` / `.btn.btn-go`. Use only these. The validator warns on unknown classes.

---

## 6. Scene-illustration contract (what makes it teach)

Author a scene once for the mission (the `buildScene` region), then expose named **illustration events**
that screens switch on via `flags`. The fixed render loop calls your `tickIllustrations(state, t, dt)`
every frame; show/hide/animate objects from the boolean flags in `state`.

**Rule — no dead canvas (video-first when it's strong):** every content step **must** earn its open
space. In priority order:
1. A **highly-relevant YouTube clip** (relevance ≥ 0.85 — the scout's `placementMode: "primary"`) on the
   open canvas. A real demo of the exact thing being taught is **prioritised over** a hand-built 3D
   scene. The step sets `flags:{}`; the clip lives in a `.stage-video` (a sibling of the card, opposite
   it), centred + large. Author it as a click-to-play poster — the shell's fixed script upgrades it to
   the real inline embed when the page has a usable origin (galaxymaps), and keeps the poster otherwise
   (file:// / opaque srcdoc, where a YouTube iframe throws "Error 153"). Source it from `youtube_resources.json`.
2. Else a contextual **3D illustration event** (the default canvas). A merely-useful 0.6–0.85 clip rides
   *alongside* the 3D as a `▶ Watch` callout — it does not replace it.
3. Else leave it minimal — acceptable, but only after (1) and (2) genuinely don't fit. **Always try.**

Because video can win step 1, the scout runs **before** you author the scene (not after), so build 3D
events only for the steps a strong video doesn't already claim. The validator fails any `step*` screen
whose `flags` are empty **and** whose section has no `video-embed`.

---

## 7. Tech constraints (r128) — carry into every scene

- **Single-file HTML.** Three.js **r128** + GSAP 3.12.5 via CDN. No ScrollTrigger (nav is button-driven).
- **r128 API limits:** no `CapsuleGeometry` (build blocky shapes from `BoxGeometry`), no post-processing
  passes (`EffectComposer`/`RenderPass`/`UnrealBloomPass`), no `OrbitControls`.
- **⚠ Object3D gotcha:** never `Object.assign(obj, {position:…})` — `Object3D.position` is a read-only
  accessor; `Object.assign` throws a `TypeError` at top level, putting every later `let`/`const` in the
  temporal dead zone and **silently killing the page** (it still *looks* loaded). Always
  `obj.position.set(x,y,z)`.
- **Fullscreen graceful** — feature-detect + try/catch (the template already does).
- **Cards overflow-scroll internally** so long steps work on small screens without unlocking page scroll.
- **Verify in a browser** (the Validate step): `applyScreen(0)` ran, camera tweens between screens,
  zero console errors.

---

## 8. Output (amended from prototype §8)

- Emit a **full single-file mission player** as `MISSION_{n}_{m}.html` (this template, filled). The GM
  app renders it via `<iframe srcdoc>`; it also opens standalone in a browser (which is how we validate).
- Keep `MISSION_{n}_{m}.md` metadata as-is.
- There is **no per-map art kit** (the prototype's §8.3 is dropped): author a fresh contextual scene per
  mission.
- Review checks for `gm-agent-07-mission-critiquer` are listed in that skill's Visual-Language checklist.
