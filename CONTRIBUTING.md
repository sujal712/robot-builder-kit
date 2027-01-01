# Contributing

One pull request adds or changes one entry. Entries live in their own folders, so two pull requests rarely touch the same file.

Before you open a pull request:

```
pip install pyyaml
python scripts/validate.py
```

Do not edit `INDEX.md`. It is rebuilt after each merge.

## The one rule

Say what you actually ran. An honest `untested` entry is welcome. An entry marked `hardware` that was never on hardware will be sent back.

Evidence levels, weakest first: `untested`, `upstream-default`, `offline`, `tool`, `sim`, `hardware`. The README explains each.

## 1. Add a test report (smallest contribution)

Run an existing entry on your setup, then add `reports/<your-github-user>-<YYYY-MM-DD>.yaml` inside that entry's folder:

```yaml
by: your-github-user
date: 2027-01-15
evidence: tool            # offline, tool, sim or hardware
environment: Ubuntu 24.04, KiCad 10.0.9, Claude Code
result: works             # works, partly or broken
notes: Opened a 2-layer project, ran DRC and read the report back. Creating a new project failed once and worked on retry.
```

A `broken` report is as useful as a `works` one. If your report shows an entry working at a higher level than it is labelled, raise the entry's `evidence` in the same pull request.

## 2. Add an MCP server

Create `mcp-servers/<short-name>/server.yaml`:

```yaml
name: Example MCP Server
repo: https://github.com/owner/name
controls: KiCad                     # the tool or hardware it drives
domain: pcb                         # cad, pcb, flight, ros, sim, printing or embedded
license: MIT                        # as the repository states it
summary: "One or two sentences, in your own words, on what an agent can do with it."
checked: 2027-01-15                 # the day you looked at the repository
evidence: untested
```

Anything above `untested` needs a report in `reports/` (see section 1).

## 3. Add an airframe

Create `airframes/<autopilot>/<short-name>/airframe.yaml`. The autopilot folder is one of `px4`, `ardupilot`, `betaflight`, `inav`, `crazyflie`.

```yaml
name: 7-inch long range, 6S
firmware: ArduCopter 4.6.0
frame:
  type: Quadrotor X
  wheelbase_mm: 295
  prop: 7x4x3
  motors: 2807 1300KV
  battery: 6S 4000 mAh Li-ion
  all_up_weight_g: 1150             # required if evidence is hardware
source: own-build                   # or upstream
evidence: hardware
notes: What was tuned and how, what it flew like, and anything a copier must change.
params:
  ATC_RAT_RLL_P: 0.11
  ATC_RAT_PIT_P: 0.13
```

- List only the parameters you changed from the firmware defaults.
- `hardware` and `sim` need a report in `reports/` describing the flight or run.
- Leave out calibration values (accelerometer, compass, radio). They belong to one vehicle.
- A copy of an upstream default file uses `source: upstream`, a `source_url` pinned to a commit, and `evidence: upstream-default`.

## 4. Add a skill

Create `skills/<name>/SKILL.md`. The folder name and `name` must match.

```markdown
---
name: your-skill-name
description: What it covers and when an agent should load it. 40 characters or more.
metadata:
  domain: flight
  evidence: sim
  tested_with: PX4 v1.16 SITL with Gazebo Harmonic on Ubuntu 24.04
  maintainer: your-github-user
---

# Title

The instructions.

## Not verified

What you did not test.
```

What makes a skill worth merging:

- It comes from doing the work. Each point should be something that went wrong, or a check that caught a problem.
- It is specific: the command, the parameter name, the version.
- It is your own writing. Do not paste from documentation or from another skill collection; link to it.
- It stays under 400 lines. Put long reference material in extra files in the same folder.

## 5. Add a cookbook recipe

Create `cookbook/<tool>/<name>/` with a `README.md` and the script. The README starts with:

```markdown
---
name: your-recipe-name
tool: kicad
description: What the script does, in one or two sentences. 40 characters or more.
evidence: tool
tested_with: KiCad 10.0.9 on Ubuntu 24.04
maintainer: your-github-user
---
```

It also needs a "## Not verified" section. Scripts must not write to the user's design files unless the README says so in its first lines.

## Review

A maintainer checks that validation passes, that the evidence label matches the description of what was run, and that nothing is unsafe to follow. Expect a reply within a few days.

By contributing you agree that your contribution is released under the repository's MIT licence.

## Conduct

Be civil and stay on the subject. Maintainers may remove comments and block accounts that do otherwise.
