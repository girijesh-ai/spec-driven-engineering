---
name: illustrated-diagram
description: Use when the user asks for an illustrated, icon-rich picture (an explainer, slide hero, before/after or problem/fix figure for a non-specialist reader) rather than a structural diagram of systems, steps or data. Not for architecture or sequence diagrams; that is drawio-style.
---

# illustrated-diagram

Status: draft

## Which skill

| The picture's job | Skill |
|---|---|
| Show structure exactly: systems, containers, calls, states, tables, order of work | `drawio-style` |
| Make one idea land: problem vs fix, before vs after, "what this thing is" | `illustrated-diagram` |

If the reader must find every component, use `drawio-style`. If the reader must remember one point, use this.
When unsure, ask the user. Never Mermaid in either.

## Style rules

- **One idea per picture.** The title says it in plain words.
- **Mirrored panels** for a comparison: left = without, right = with. The same item sits at the same
  position in both panels, so the eye sees only the difference. Divide them with a dashed grey line.
- **One big icon per idea** (about 120 px), a bold label under it, at most one grey subline. No paragraphs.
- **Colour only where the point is:** red `#c62f3d` = problem, teal `#1f8a7a` = fix. Everything else
  is black, grey `#777` or the icon's own colours.
- **Two arrow kinds:** fat grey `#b8bcc4` arrows for flow; thin black or teal arrows (3 px, curved)
  to point at a callout.
- **Concrete metaphors** over abstract boxes: a memory slot filling up, a dashed × for a missing slot,
  a gauge, a stack of papers.
- **White space.** If it looks crowded, cut words, not spacing. About 6–10 icons per picture.
- Rounded font (Comic Neue, bundled), 30 px title, 24 px panel heading, 22 px label, 17 px subline.

## Tools

- **Template:** `assets/template.svg` (1200×560, two mirrored panels, arrows, callout, credit line).
- **Font:** `assets/fonts/ComicNeue-*.ttf`, SIL OFL 1.1 (`assets/fonts/OFL.txt`). The template loads it through
  a `__FONT_DIR__` placeholder that `render.py` fills in, so the PNG renders the same on any machine.
- **Icons:** OpenMoji colour SVGs, CC BY-SA 4.0. Find the codepoint (search https://openmoji.org), then
  save the icon next to the SVG:
  `curl -sfo 1F916.svg https://raw.githubusercontent.com/hfg-gmuend/openmoji/master/color/svg/1F916.svg`
  Every picture keeps the credit line "Icons: OpenMoji (openmoji.org), CC BY-SA 4.0".
- **Render:** `python3 <this skill's folder>/render.py picture.svg` writes `picture.png` at 2× (headless
  Chrome or Chromium; set `CHROME` if it isn't found). The root `<svg>` must set `width` and `height` in px.

## Process

1. Write the one idea as a sentence. If it needs two sentences, draw two pictures.
2. List the icons (one per idea) and pick the layout: mirrored panels, a single flow, or one hero icon
   with callouts.
3. Copy the template next to the target doc as `name.svg`, fetch the icons into the same folder, edit.
4. Render, then open the PNG and check: no text overlaps an icon or arrow, mirrored items line up,
   red and teal appear only on the point, the credit line is there, labels read at 100%.
5. In Markdown embed `![alt](diagrams/name.png)`; keep `name.svg` and its icons beside it as the source.
   Delete scratch files.

## Common mistakes

| Mistake | Fix |
|---|---|
| Labels on every icon plus explanatory paragraphs | Bold label + one subline; the doc text carries detail |
| Colour on everything "to look lively" | Red and teal only where the point is |
| Left and right panels laid out differently | Same coordinates per item; change only what differs |
| Icon `href` pointing at a URL | Save icons locally; a remote href can fail in headless render |
| Using this for an architecture or sequence diagram | That is `drawio-style` |
| Dropping the OpenMoji credit | CC BY-SA requires it |
