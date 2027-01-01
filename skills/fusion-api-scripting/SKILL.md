---
name: fusion-api-scripting
description: Pitfalls and working patterns for writing Autodesk Fusion Python API scripts that build or edit a multi-part assembly. Use when generating or debugging a Fusion script, importing STEP files by script, setting materials and mass, merging bodies, or driving Fusion through an MCP server.
metadata:
  domain: cad
  evidence: tool
  tested_with: Autodesk Fusion on Windows, December 2026, scripts run through an MCP server to build a multi-part assembly
  maintainer: sujal712
---

# Fusion API scripting

Each point below cost at least one failed run on a real assembly. Check them before writing a script, and when a script fails for no clear reason.

## Units

The API works in centimetres, whatever the document units are. Write dimensions in mm and multiply by 0.1 in one place. See `cookbook/fusion/script-helpers` for helpers that do this.

## Before adding components

- **Design intent.** Recent Fusion builds give a design a Part, Assembly or Hybrid intent. A Part document refuses extra components. If the script adds components, set `design.designIntent` to the hybrid type (`HybridDesignIntentType`) first.
- **Large STEP imports can switch the design to direct modelling.** After an import, check `design.designType`. If it is no longer parametric, set `design.designType = adsk.fusion.DesignTypes.ParametricDesignType` before relying on the timeline.

## Bodies

- **Names and appearances are lost when imported bodies are added inside a base feature.** Rename after `finishEdit()`. Read appearances from the native bodies, not from assembly proxies.
- **Combine/Join keeps disjoint bodies separate.** To get one body from pieces that do not touch, union them with `TemporaryBRepManager` in a new base feature, then delete the originals with `component.features.removeFeatures.add(body)`.
- **`circularPattern.bodies` may not return the new body.** Record the `entityToken` of every body before the pattern and find the new ones by difference afterwards.

## Appearances and materials

- **`Appearances.itemByName` raises "invalid name" for some strings.** Loop over the collection and compare names yourself.
- **Setting density.** Copy a library material with `design.materials.addByCopy(libMat, name)`, then set `materialProperties.itemById('structural_Density').value`. The value is in kg/m³.
- **Do not trust library densities for foams.** The library "Polyurethane Foam" density was far too high for a real foam; set the density from the part's datasheet mass instead.

## Sketch geometry

- **Loft to a point fails on airfoil sections.**
- **A closed fitted spline with a thin trailing edge self-intersects.** Draw an open spline and close it with a straight trailing-edge line.

## Running through an MCP server

- **A long script can pass the MCP timeout while Fusion keeps working.** After a timeout, query the design state. Do not run the script again until you know what the first run did, or you get duplicates.
- **Vendor STEP files contain surprises.** An imported assembly can contain the same part twice. Count bodies after import.

## Not verified

- Fusion on macOS, and Fusion builds after December 2026.
- `DesignTypes.ParametricDesignType` and `removeFeatures.add` are copied from working scripts. The full enum path for `HybridDesignIntentType` is not; look it up in the API reference.
- Nothing here covers the manufacturing, drawing or electronics workspaces.
