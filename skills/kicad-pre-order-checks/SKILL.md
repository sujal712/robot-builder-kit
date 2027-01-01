---
name: kicad-pre-order-checks
description: What to run and what to check by hand before sending a KiCad board to a fabrication and assembly house. Use when a KiCad design was generated or routed by script or by an agent, when preparing gerbers, BOM and placement files, or when asked whether a board is ready to order.
metadata:
  domain: pcb
  evidence: tool
  tested_with: KiCad 10.0.9 on Windows, a small 4-layer board generated and autorouted by script. Nothing was fabricated.
  maintainer: sujal712
---

# KiCad pre-order checks

Passing ERC and DRC means the files are self-consistent. It does not mean the board works. This skill covers both halves.

## 1. Run the rule checks from the command line

```
kicad-cli sch erc --severity-all -o erc.rpt board.kicad_sch
kicad-cli pcb drc --severity-all --schematic-parity -o drc.rpt board.kicad_pcb
```

- `--schematic-parity` makes DRC compare the board with the schematic. Without it a board can pass with a net missing.
- Read the report files, not just the exit text. In `drc.rpt`, look for the `Found N unconnected` line and count lines containing `; error`.
- Report warnings with their cause. "12 silkscreen overlaps" is fine to accept; an unexplained warning is not.

## 2. Measure what the autorouter did

An autorouter will happily put signal tracks on inner layers meant to be ground planes, which cuts the planes into pieces. Run `cookbook/kicad/copper-layer-report` and check:

- how many segments and nets sit on each inner layer,
- whether each ground zone fills as one piece,
- that there is no copper inside a radio module's antenna keep-out on any layer.

If two signal layers are not enough for the autorouter on your placement, the fix is hand routing, a looser placement or a bigger board. Marking the inner layers as planes and re-running left connections open in every attempt on the test board.

## 3. Things no rule check catches

Check each against a datasheet or a real part, and say which ones you could not check:

- **Footprints drawn from a drawing.** A module footprint made from the vendor's outline drawing needs checking against a real module, including parts on its underside.
- **Pin maps from community libraries.** For small multi-source parts such as dual MOSFETs, confirm the pin map against the datasheet of the exact part being bought.
- **Power track widths.** Confirm battery, charger and supply rails have the widths you intended, and that wide tracks still fit fine-pitch pads.
- **Charger and regulator heat.** Look for thermal vias under exposed pads and a temperature input that is actually connected. A grounded temperature pin usually means no protection.
- **USB-C.** If the connector's power pin shares a net with the battery, a compliant charger may refuse to start. Check CC resistors are fitted.
- **Lines between two power domains.** A powered chip driving a line into an unpowered one leaks current through the protection diodes. Series resistors only limit it.
- **Via drill sizes.** Stock thermal-via footprints can use 0.2 mm drills, which some vendors charge extra for.

## 4. Assembly files

- **Part rotations.** The placement file's rotations often differ from the assembly house's convention. Check every part in the vendor's placement preview, especially SOT-23, SOIC, modules and connectors.
- **Panel rules.** Vendors set a minimum panel size for assembly and rules for tabs, fiducials and tooling holes. Look these up on the vendor's site at order time; they change.
- **Stock.** Look up every part number for stock on the day. Name the parts that are low.
- **Stack-up.** The thickness and dielectric in the board file must match a stack-up the vendor offers.

## 5. Say what the status is

End with one line that a reader cannot misread, for example: "ERC 0 errors, DRC 0 errors and 0 unconnected, 13 cosmetic warnings. Not released for fabrication: two footprints are unchecked against real parts."

## Not verified

- No board checked this way has been fabricated or powered, so the list in section 3 is a set of risks found in review, not proven failures.
- KiCad versions before 10. Older releases may not have `--schematic-parity`; check `kicad-cli pcb drc --help`.
- Vendor-specific rules are deliberately left out because they change.
