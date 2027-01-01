---
name: copper-layer-report
tool: kicad
description: Prints how many tracks sit on each copper layer of a KiCad board, whether each ground zone fills as one piece, and whether any copper sits inside a footprint's keep-out area.
evidence: tool
tested_with: KiCad 10.0.9 bundled Python on Windows, one 4-layer autorouted board
maintainer: sujal712
---

# Copper layer report

Use it after autorouting, to see whether the router put signals on layers you meant to keep as ground planes.

```
"C:\Program Files\KiCad\10.0\bin\python.exe" copper_layer_report.py board.kicad_pcb --nets /VIN /+3V3 --keepout-of U1
```

Use the Python that ships with KiCad; it is the one that has the `pcbnew` module. On Linux the system Python usually has it once KiCad is installed.

The output looks like this (illustrative values and net names):

```
board thickness mm: 1.6  copper layers: 4
F.Cu: 210 segments, 380 mm, 24 nets
In1.Cu: 40 segments, 150 mm, 6 nets: I2C_SCL, I2C_SDA, ...
In2.Cu: 0 segments, 0 mm, 0 nets
B.Cu: 180 segments, 340 mm, 22 nets
/VIN: widths mm [0.4]
zone GND on In1.Cu: 5 filled piece(s), 900 mm2
zone GND on In2.Cu: 1 filled piece(s), 1100 mm2
keep-out of U1: 60.0 mm2
  zone copper inside, GND: 0.00 mm2
  tracks or vias starting inside: 0
```

In this example In1 was meant to be a ground plane, and the report shows 40 signal segments on it and a ground fill in 5 pieces.

## Not verified

- KiCad versions other than 10.0.9. The `pcbnew` Python API changes between major versions.
- Linux and macOS.
- In Git Bash on Windows, net names that start with `/` are rewritten as paths. Set `MSYS_NO_PATHCONV=1` or use PowerShell.
