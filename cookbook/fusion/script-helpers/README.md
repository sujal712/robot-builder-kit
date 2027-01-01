---
name: script-helpers
tool: fusion
description: A short block of helper functions to paste at the top of an Autodesk Fusion Python script, so dimensions can be written in millimetres and simple solids added to named components.
evidence: tool
tested_with: Autodesk Fusion on Windows, December 2026, used at the top of scripts that build a multi-part assembly
maintainer: sujal712
---

# Fusion script helpers

Paste `fusion_helpers.py` at the top of a script that runs inside Fusion (Scripts and Add-Ins, or an MCP server that runs Python in Fusion).

| Helper | What it does |
|---|---|
| `MM` | 0.1, the factor from millimetres to the API's centimetres |
| `P(name)` | value of a user parameter in mm |
| `pt(x, y, z)`, `vec(x, y, z)` | point in mm, direction vector |
| `new_comp(name)` | add an empty component; refuses a duplicate name |
| `cyl(p1, p2, d, d_in=0)` | temporary cylinder or tube between two points |
| `box(c, L, W, H, ang_deg=0)` | temporary box, optionally turned about Z |
| `add_bodies(comp, [(name, body), ...])` | add temporary bodies to a component in one base feature |
| `polar(r, ang_deg, z)` | point on a circle, for arm and motor positions |

Example, four arm tubes of a quad:

```python
arms = new_comp('arms')
tubes = [(f'arm_{i}', cyl((0, 0, 0), polar(250, 45 + 90 * i, 0), 16, 14)) for i in range(4)]
add_bodies(arms.component, tubes)
```

See `skills/fusion-api-scripting` for the pitfalls these helpers work around.

## Not verified

- The "is a design open" check at the top has not been run in Fusion.
- `add_bodies` names bodies while the base feature is still being edited. That worked for bodies made by these helpers. For imported bodies, rename after `finishEdit()` instead.
- The four-arm example above was written for this README and has not been run.
- Fusion on macOS.
