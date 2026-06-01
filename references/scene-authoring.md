# Authoring a unique, contextual mission scene

Every mission gets its **own** 3D world, invented from that mission's content. This is the engagement
hook — the learner never knows what they'll get. You fill AUTHOR REGION (A) of
`templates/mission_player_template.html`: build objects, then drive them from screen flags in
`tickIllustrations(state, t, dt)`. Lean on the installed `3d-frontend` and `threejs-*` skills for
scene patterns.

## 1. Pick a metaphor that IS the explanation

Don't decorate — illustrate. Choose a world where the *concept being taught* is something you can
literally show happening in 3D.

| Mission topic | Contextual world | Illustration events |
|---|---|---|
| Variables in code | a shelf of labelled boxes; values drop in | `fillBox`, `swapValue`, `highlightName` |
| HTTP request/response | two buildings + a courier travelling between them | `sendPacket`, `serverThinks`, `returnPacket` |
| Fractions | a number-line city; bars split into parts | `splitBar`, `shadeParts`, `compareBars` |
| Photosynthesis | a plant in sun; particles flow leaf→root | `sunRays`, `co2In`, `o2Out`, `growStep` |
| Roblox parts & anchoring | a small build area; a block falls when un-anchored | `selectRing`, `dropGhost`, `glowZone` |

Aim for **4–8 named events** for the mission; most steps switch one on. Reuse events across steps where
natural. **Author events only for the steps that actually need 3D.** The scout runs *before* you author,
and a step a **highly-relevant video** already fills (its `placementMode: "primary"`) is a video step —
it gets **no** 3D event (its `flags:{}` and the clip sits in a `.stage-video` on the open canvas, not in
the card), so a mission may legitimately have fewer events than steps. See the video-first priority chain
in `visual-language-spec.md §6`.

## 2. The contract

```js
const illo = {};                      // hold references to your objects
(function buildScene(){
  // create meshes/groups, add to `scene`. Set transforms with .set(), never Object.assign.
  const box = new THREE.Mesh(new THREE.BoxGeometry(4,4,4),
                             new THREE.MeshStandardMaterial({ color:0x6cc24a, roughness:.6 }));
  box.position.set(0, 2, 0); box.castShadow = true; scene.add(box);
  illo.box = box;
})();

function tickIllustrations(state, t, dt){
  // called every frame by the fixed render loop. Drive from boolean flags.
  if (illo.box) illo.box.rotation.y += dt * 0.5;
  if (illo.box) illo.box.material.emissive = new THREE.Color(state.fill ? 0x224400 : 0x000000);
}
```

Then a step screen turns the event on: `{ id:'step1', …, flags:{ fill:true }, … }`.

- `scene`, `camera`, `renderer`, `sun`, `fill` lights already exist in the fixed shell — **do not
  redeclare them**. Just `scene.add(...)`.
- Frame each step with the screen's `cam` pose (position + `lx/ly/lz` lookAt). Put the step's object
  somewhere the camera can frame cleanly; the empty card-side is where the object should sit.
- Theme: recolour via the `:root` tokens in the `<style>` block to suit the world (sky, accent, brand).

## 3. r128 safe-list (hard rules — the validator enforces)

- **No** `CapsuleGeometry` → build characters/cylinders from `BoxGeometry`/`CylinderGeometry`.
- **No** `OrbitControls`, **no** post-processing (`EffectComposer`/`RenderPass`/`UnrealBloomPass`),
  **no** `ScrollTrigger`.
- **NEVER** `Object.assign(obj, {position:…})` on any Object3D — it throws and silently dead-zones the
  whole script. Always `obj.position.set(x,y,z)` (same for `.rotation`, `.scale`).
- Procedural textures via `CanvasTexture` are fine and cheap (see the baseplate helper in the original
  prototype if you want a reference pattern).
- Keep it light: a few dozen meshes max; `shadowMap` is already configured; gate antialias/pixelRatio on
  `isMobile` (the shell does this).

## 4. Camera choreography

- The camera **tweens** between screens (GSAP, 1.4s). Choose poses that *move* — a different angle per
  step makes the journey feel like travel through the world.
- `cam:{x,y,z, lx,ly,lz}` — eye position + look-at point. Put the active object near the look-at.
- Title/outline: a wide establishing shot. Steps: closer, framed on the active event. Complete: pull back.

## 5. Self-check before you hand off

Run `python3 scripts/validate_mission.py MISSION_n_m.html`, then the `webapp-testing` runtime pass.
Confirm: zero console errors (a TDZ trap shows as a blank page with a single console error), the scene
renders, every content step shows its event (or a video), and the camera visibly moves between screens.
