#!/usr/bin/env python3
"""Static validator for a GM Mission Player HTML file (zero dependencies).

Catches the failure modes that silently break a generated mission BEFORE it is
committed. It does NOT run a browser — pair it with the `webapp-testing` skill for
the runtime/console/visual pass (see SKILL.md "Validate").

Checks:
  E  Object.assign on a likely Object3D (the silent TDZ page-kill — spec §7)
  E  r128-forbidden APIs (CapsuleGeometry / OrbitControls / post-processing / ScrollTrigger)
  E  unescaped code inside <pre><code> (raw '<' or bare '&')
  E  structural: SCREENS array present; #startBtn/#completeBtn/#next/#pill present;
     one <section class="screen" data-i="K"> per SCREENS entry; applyScreen(0) + tickIllustrations called
  E  dead canvas: a content step (id:'step*') with empty flags AND no video embed in its card
  W  CSS classes used outside the locked set (warning only)

Usage:
    python3 validate_mission.py <mission.html>
Exit code 0 if no errors (warnings allowed), 1 otherwise.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

LOCKED_CLASSES = {
    "mission-content", "screen", "pos-left", "pos-right", "pos-center", "card", "panel",
    "lede", "chip", "green", "grey", "blue", "meta", "steps", "outline", "num", "go",
    "ot", "od", "obj-list", "callout", "callout-tip", "callout-warning", "callout-info",
    "try-it", "key", "code-example", "video-embed", "check", "q", "reveal",
    "btn", "btn-primary", "btn-go", "btn-row", "center", "seg", "cur", "dotsep", "dot",
    "active", "hidden", "lbl", "hook-text",
    # video-primary "stage video" component (clip on the open canvas; embed-or-poster)
    "stage-video", "left", "right", "poster", "playbtn", "vlabel",
}
FORBIDDEN = ["CapsuleGeometry", "OrbitControls", "EffectComposer", "ScrollTrigger",
             "UnrealBloomPass", "RenderPass", "ShaderPass"]
ENTITY_RE = re.compile(r"&(?:[a-zA-Z][a-zA-Z0-9]*|#\d+|#x[0-9a-fA-F]+);")


def strip_comments(html: str) -> str:
    """Remove HTML comments + JS block/line comments so rule-text in the template's
    own banners is never mistaken for real code. The `(?<!:)` guard keeps `https://`."""
    html = re.sub(r"<!--.*?-->", "", html, flags=re.S)       # HTML comments
    html = re.sub(r"/\*.*?\*/", "", html, flags=re.S)         # JS block comments
    html = re.sub(r"(?<![:'\"])//[^\n]*", "", html)           # JS line comments (not URLs)
    return html


def check(raw: str) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warns: list[str] = []
    html = strip_comments(raw)

    # 1. Object3D TDZ trap: Object.assign(x, { ...position/rotation/scale... })
    for m in re.finditer(r"Object\.assign\(\s*[^,]+,\s*\{([^}]*)\}", html):
        if re.search(r"\b(position|rotation|scale|quaternion)\b", m.group(1)):
            errors.append("Object.assign() sets a 3D transform (position/rotation/scale) — "
                          "use obj.position.set(x,y,z); Object.assign throws on Object3D accessors.")

    # 2. r128-forbidden APIs
    for tok in FORBIDDEN:
        if re.search(rf"\b{re.escape(tok)}\b", html):
            errors.append(f"Forbidden for Three.js r128: {tok}.")

    # 3. Unescaped code inside <pre><code>
    for m in re.finditer(r"<code[^>]*>(.*?)</code>", html, re.S):
        body = m.group(1)
        if "<" in body:
            errors.append("Raw '<' inside <pre><code> — HTML-escape code (&lt; &gt; &amp;).")
        # bare '&' not starting a valid entity
        for am in re.finditer(r"&", body):
            if not ENTITY_RE.match(body[am.start():am.start() + 12]):
                errors.append("Bare '&' inside <pre><code> — escape as &amp;.")
                break

    # 4. Structural anchors
    for needle, label in [("const SCREENS", "SCREENS array"),
                          ('id="startBtn"', "#startBtn"), ('id="completeBtn"', "#completeBtn"),
                          ('id="next"', "#next"), ('id="pill"', "#pill"),
                          ("applyScreen(0", "applyScreen(0) bootstrap"),
                          ("tickIllustrations", "tickIllustrations hook")]:
        if needle not in html:
            errors.append(f"Missing required shell element: {label}.")

    # 5. SCREENS vs .screen sections + dead-canvas
    sm = re.search(r"const SCREENS\s*=\s*\[(.*?)\];", html, re.S)
    sections = dict(re.findall(r'<section class="screen[^"]*"\s+data-i="(\d+)">(.*?)</section>',
                               html, re.S))
    if sm:
        body = sm.group(1)
        entries = re.findall(r"id:\s*['\"](\w+)['\"].*?flags:\s*\{(.*?)\}", body, re.S)
        if len(entries) != len(sections):
            errors.append(f"SCREENS has {len(entries)} entries but {len(sections)} "
                          f'<section class="screen"> cards — they must match 1:1.')
        for idx, (sid, flags) in enumerate(entries):
            if sid.startswith("step"):
                has_flag = bool(re.search(r"\w+\s*:", flags))
                card = sections.get(str(idx), "")
                has_video = ("video-embed" in card) or ("<iframe" in card)
                if not has_flag and not has_video:
                    errors.append(f"Dead canvas on content step '{sid}' (data-i={idx}): "
                                  "no scene flag and no video embed. Give it an illustration "
                                  "event or a video, or merge it into a neighbour.")

    # 6. Unknown CSS classes (warning)
    used = set()
    for m in re.finditer(r'class="([^"]+)"', html):
        used.update(m.group(1).split())
    unknown = sorted(c for c in used if c not in LOCKED_CLASSES
                     and not any(ch in c for ch in "${}"))  # skip JS template-literal classes
    if unknown:
        warns.append("CSS classes outside the locked set (ok if your theme adds them): "
                     + ", ".join(unknown))

    return errors, warns


def main() -> None:
    if len(sys.argv) != 2:
        print("usage: validate_mission.py <mission.html>", file=sys.stderr)
        sys.exit(2)
    html = Path(sys.argv[1]).read_text(encoding="utf-8", errors="ignore")
    errors, warns = check(html)
    for w in warns:
        print(f"  WARN  {w}")
    for e in errors:
        print(f"  FAIL  {e}")
    if errors:
        print(f"\n✗ {len(errors)} error(s), {len(warns)} warning(s) — fix errors before committing.")
        sys.exit(1)
    print(f"\n✓ static checks passed ({len(warns)} warning(s)). Now run the webapp-testing runtime pass.")


if __name__ == "__main__":
    main()
