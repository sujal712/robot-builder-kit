# robot-builder-kit

Material for people who build drones and robots with an AI coding agent: agent skills, a list of MCP servers with test reports, flight-controller parameter sets, and small scripts for CAD and PCB tools.

Every entry says how far it has been tested. That label is the point of the project: an agent that is told "this was only checked offline" behaves differently from one that is handed a confident paragraph.

## What is in here

| Track | Folder | One entry is | Seeded with |
|---|---|---|---|
| Skills | [`skills/`](skills) | a folder with a `SKILL.md` | Fusion API scripting, Crazyflie swarm pre-flight, KiCad pre-order checks, PX4 quad X model checks |
| MCP servers | [`mcp-servers/`](mcp-servers) | a `server.yaml` plus test reports | 18 servers for ROS, KiCad, Fusion, FreeCAD, Blender, MAVLink, Gazebo, MuJoCo, 3D printers and microcontrollers |
| Airframes | [`airframes/`](airframes) | an `airframe.yaml` with parameters | PX4 upstream defaults for the Holybro X500 V2, as a reference |
| Cookbook | [`cookbook/`](cookbook) | a script with a README | KiCad copper layer report, Fusion script helpers |

[`INDEX.md`](INDEX.md) lists every entry with its evidence level.

## Evidence levels

| Level | Meaning |
|---|---|
| `hardware` | Ran on real hardware: a flight, a fabricated board, a printed part |
| `sim` | Ran in a simulator with the real firmware or software stack |
| `tool` | Ran in the real tool (KiCad, Fusion, a slicer), but nothing was built |
| `offline` | Unit tests or comparison with documentation only |
| `upstream-default` | Copied from an upstream project, unchanged and not run by anyone here |
| `untested` | Listed, not tried |

Every skill and recipe also has a "Not verified" section. None of the 18 MCP servers has been run by this project yet; each is marked `untested` until someone files a report.

## Use it

**Skills.** Copy a skill folder into the place your agent reads skills from. For Claude Code that is `.claude/skills/` in a project or `~/.claude/skills/` for all projects:

```
git clone https://github.com/sujal712/robot-builder-kit.git
cp -r robot-builder-kit/skills/kicad-pre-order-checks ~/.claude/skills/
```

Other agents that support the `SKILL.md` format work the same way with their own folder.

**MCP servers.** Pick one from the index, read its reports, then install it from its own repository.

**Airframes.** Read the notes and the reports before loading anyone's parameters. Parameters that fly one build can crash another with a different battery, propeller or payload. Start from the upstream defaults and change one group at a time.

**Cookbook.** Each recipe's README says how to run it.

## Contribute

The smallest useful contribution is a test report: run one entry on your setup and add one small file saying what happened. New entries are one folder each. See [CONTRIBUTING.md](CONTRIBUTING.md).

Wanted most:

- reports from anyone who has run one of the listed MCP servers,
- parameter sets from builds that have actually flown,
- skills for ArduPilot, Betaflight, PX4 SITL, slicers, and ROS 2 hardware bring-up,
- corrections, with the tool version you found the problem on.

## Safety

Nothing here is a substitute for your own checks. Test in a simulator, then with propellers off, then in a safe area. Follow the drone rules where you fly.

## Licence

MIT. Entries copied from other projects keep their own licence, named in the entry.
