---
name: crazyflie-swarm-preflight
description: Checks to build into code that flies two or more Crazyflies together, and the order to run first flights in. Use when writing or reviewing a multi-Crazyflie flight script with cflib, planning a swarm trajectory, or preparing a first flight with a Flow deck or motion capture.
metadata:
  domain: flight
  evidence: offline
  tested_with: A multi-drone flight planner run in a simple simulator with automated tests; cflib 0.1.34 calls checked with the radio faked. Not flown.
  maintainer: sujal712
---

# Crazyflie swarm pre-flight

A checklist for multi-drone flight scripts. Read "Not verified" first: it has been exercised in simulation only.

## Check the whole plan before any motor turns

Sample the plan in small time steps (20 ms was used) and refuse to fly if any of these fail:

- **Horizontal gap** between every pair of drones stays above a minimum (0.5 m was used). Ignore height on purpose. A drone flying under another is pushed down by its downwash, so vertical spacing does not count as separation.
- **Geofence.** Every drone stays inside the room limits with a margin.
- **Speed** stays under a limit.

Give every drone the same list of timed segments (take off, move to start, trace, return, land) so they start and end each segment together. A plan where two drones follow each other round a figure of eight puts both at the crossing point at the same time; the check above must reject it.

## Watch the flight and land on trouble

Compare measured positions with the plan about 20 times a second. Land every drone where it is if:

- a drone is far from its planned position (0.5 m was used),
- two drones are too close (0.3 m was used),
- a drone leaves the geofence,
- a drone stops reporting position for 1 s,
- a radio link or the motion-capture feed is lost,
- the operator presses Ctrl-C, or the script raises an error.

Say plainly in the tool's output that landing in place limits damage and does not prevent a collision that is already happening, and that a drone with a lost radio link cannot be commanded at all.

## Choose how setpoints are sent

- **High-level go-to commands:** the drone's onboard planner flies each straight move. If the PC fails, the drone finishes its move and hovers. Use this for first flights and for polygons.
- **Streamed position setpoints:** needed for curves. If the stream stops, the firmware cuts the motors after about two seconds. Keep streamed sections for after the go-to flights work.

## Setup that must be true

- **One Crazyradio for several drones:** same channel and data rate, different addresses.
- **Motion capture:** one rigid body per drone, named as in your config, z up. Confirm positions arrive in metres. If you do not send orientation, power each drone on flat and facing the +x axis.
- **Flow deck only:** place each drone exactly on its planned start point, all facing the same way. Drift is not corrected, so the gap between drones is not really measured.

## First flights, in this order

Stop at the first step that fails.

1. Connect and print position and battery with motors off. Move a drone by hand and check the numbers follow.
2. One drone: take off, hover 5 s, land. Repeat for each drone.
3. One drone: the full path.
4. All drones: hover.
5. All drones: the full path, starting with a square at 0.5 m height.

Ask the operator to type a word before motors start. Wear eye protection and keep people out of the flight area.

## Not verified

- No real flight and no firmware-in-the-loop run (CrazySim) has been done with this checklist. The thresholds are starting values, not tuned ones.
- The two-second motor cut-off for a stopped setpoint stream is how the firmware's setpoint watchdog is described; it was not measured here. Check it against your firmware version.
- More than two drones, and Lighthouse or Loco positioning, were not considered.
