---
name: drawio-style
description: Use when a structural diagram (architecture, flow, sequence, ER, state, deployment, dependency) should be a draw.io file instead of Mermaid, in a plain, industry-standard style. Not for an icon-rich explainer picture; that is illustrated-diagram.
---

# drawio-style

Status: draft

## Rule

Once this skill is in use, diagrams are `.drawio` files, not Mermaid: no ```mermaid block in the doc, PR, plan or reply it covers. Skills that default to Mermaid (`simple`, `plain-technical-writing`) keep that default when this skill isn't called.
In Markdown, embed the exported PNG (`![name](diagrams/name.drawio.png)`) and keep the `.drawio` next to it.
In chat, where an image can't show, use a short ASCII sketch and name the `.drawio` file.
Existing Mermaid in a doc: replace it only when the user asks, one doc at a time.

## Pick the notation first (industry standard)

| Question the diagram answers | Notation |
|---|---|
| What are the systems and who uses them | C4 level 1 (context) |
| What runs inside one system | C4 level 2 (containers) |
| What calls what, in order | UML sequence |
| How a process branches | BPMN-style flowchart (rounded start/end, diamond decision) |
| Tables and keys | ER (crow's foot) |
| States of one thing | UML state |
| Where it runs | Deployment diagram (nodes = boxes, one per host or cluster) |
| Order of work | Dependency graph or simple timeline |

One diagram, one question, one level. If it needs two levels, draw two diagrams.
Keep the source's granularity: every component the source names gets its own box (each MCP server, each store, each child inside a container). Never merge boxes to save space. When recreating a diagram, count boxes and arrows in the original and in the result; the counts match. Split into two diagrams only when the text is unreadable at 100%, and split by question or C4 level, not by deleting detail.

## Look

- Stock palette only. Blue `#dae8fc`/`#6c8ebf`, green `#d5e8d4`/`#82b366`, yellow `#fff2cc`/`#d6b656`,
  orange `#ffe6cc`/`#d79b00`, purple `#e1d5e7`/`#9673a6`, grey `#f5f5f5`/`#666666`.
- Colour carries meaning, and the meaning is the same in every diagram of a set
  (for example blue = our code, grey = external, orange = data store, green = new work).
- Plain 16px bold title at top-left. No banner, footer, shadow or all-caps lane label.
- Group with dashed rounded containers with a bold label. Children use `parent = container id`.
- `umlActor` for people, `cylinder3` for data stores.
- Plain black orthogonal arrows with a short verb label. One arrow stands for a group of calls.
- Each box: name, then one short line (technology or role). C4 style: `Name [Container: Technology]`.
- Direction: left to right or top to bottom, never both in one diagram. Same-rank boxes align on a grid.
- Fonts: one family (Helvetica), 12px body, 16px title.

## Standards additions (what "enterprise" asks for)

- **Title says what and level**: "shop-web: containers (C4 L2)".
- **Key**: add one only if the diagram uses 2+ notations or colour meanings that a reader can't guess.
  Keep it small, bottom-left, no frame. A diagram with one obvious scheme gets none.
- **Trust boundaries**: draw a dashed boundary around anything that crosses a security line
  (internet, corporate network, VM, secrets store). Label what crosses it.
- **Number the steps** on sequence and flow diagrams (1, 2, 3 on the arrows) when the text refers to them.
- **Status marking**: planned or not-built items use a dashed outline; existing items solid.
- **Source of truth**: the draw.io file is the master. Name it `kebab-case.drawio`. Put the date or
  doc version in the file's page name, not on the canvas.
- **Accessibility**: don't rely on colour alone. Pair it with a dashed or solid outline or a label.
  Text contrast: dark text on the light stock fills.

## Preflight (run once per session, before drawing)

Check both tools. If one is missing, stop, give the user the steps below, and wait until they confirm.
Do not draw without the render check, and do not fall back to Mermaid.

1. **draw.io desktop app (gives the `drawio` command):** `command -v drawio`.
   If it prints nothing, tell the user to install it:
   - macOS: `brew install --cask drawio`
   - Windows: download the installer from https://github.com/jgraph/drawio-desktop/releases
   - Linux: `sudo snap install drawio`, or the `.deb`/`.rpm` from the same releases page
   Then they run `drawio --version` to confirm.
2. **`drawio` plugin (XML format reference and repair pass):** look for `~/.claude/plugins/marketplaces/drawio`.
   If it is missing, tell the user to run in Claude Code:
   - `/plugin marketplace add jgraph/drawio-mcp`
   - `/plugin install drawio@drawio`
   and then restart the session.
3. Say what is missing, why it is needed (render check and PNG export), and the exact commands. One message, no lecture.

## Process

1. Name the question and pick the notation (table above).
2. Write the draw.io XML (see `drawio:drawio` skill for the XML format, repair pass and CLI).
   Do not use its Mermaid path.
3. Run `drawio -x -f xml --layout <preset>` only if positions are rough. Then run `--layout libavoid`
   if arrows cross boxes.
4. Export: `drawio -x -f png -e -b 10 -s 2 -o name.drawio.png name.drawio`.
5. Look at the PNG before showing it. Check: no overlapping text, no arrow through a box,
   labels readable at 100%, box and arrow counts match the source, colours match the palette.
6. Report the file paths. Keep the `.drawio`; delete scratch files.

## Common mistakes

| Mistake | Fix |
|---|---|
| Converting Mermaid text through the CLI | Write native XML so the result isn't Mermaid-shaped |
| Merging boxes ("10 servers" as one box) to look tidy | Keep one box per named component, inside its container |
| Banner, legend and shadows "to look professional" | They read as generated. Remove them |
| Different colours for the same thing across diagrams | Fix the meaning once per doc set |
| Dense web of arrows | Merge into one labelled arrow per group |
| Showing the diagram without looking at the render | Open the PNG and check it first |
