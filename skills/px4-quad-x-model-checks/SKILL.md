---
name: px4-quad-x-model-checks
description: Frame, motor-order and axis checks for a quadrotor X model that has to agree with PX4, for example a simulation model generated from CAD. Use when exporting a drone from CAD to SDF or URDF, writing CA_ROTOR parameters, or debugging a simulated PX4 quad that flips on take-off.
metadata:
  domain: flight
  evidence: offline
  tested_with: Values compared with the PX4 airframe file 4019_x500_v2 at commit 579a1e48; generator unit tests only. Not run in PX4 SITL.
  maintainer: sujal712
---

# PX4 quad X model checks

A model that disagrees with PX4 about which motor is where usually flips the moment it arms. These checks are cheap to do before the first simulator run.

## Two frames, two signs for Y

- **CAD, URDF and SDF models** normally use x forward, y left, z up.
- **PX4 body frame** is x forward, y right, z down. The `CA_ROTORn_PX` and `CA_ROTORn_PY` parameters use it, so `PY = +1` is the right-hand side.

A rotor at (+x, +y) in the model is front-left. In PX4 parameters front-left is `PX > 0, PY < 0`.

## Motor numbering and spin for quad X

From the PX4 X500 V2 airframe file (`airframes/px4/holybro-x500-v2-upstream` has a copy):

| PX4 motor | Parameter index | Position | Spin seen from above |
|---|---|---|---|
| 1 | `CA_ROTOR0` | front right | counter-clockwise |
| 2 | `CA_ROTOR1` | rear left | counter-clockwise |
| 3 | `CA_ROTOR2` | front left | clockwise |
| 4 | `CA_ROTOR3` | rear right | clockwise |

Spin comes from the sign of `CA_ROTORn_KM`. PX4's parameter definition says to use a positive value for counter-clockwise and a negative value for clockwise; the default is 0.05, and the airframe file sets -0.05 on rotors 2 and 3.

## Checks to run on a generated model

1. Each rotor link's position, converted to PX4's frame, has the signs in the table.
2. The motor index each simulator plugin is wired to matches the table. Motor 1 is index 0.
3. Propeller spin direction in the model matches the table, and diagonal pairs spin the same way.
4. The model's total mass and inertia come from real part masses, not from default material density.
5. The model's origin and axes are stated in a comment at the top of the file.

## Related settings worth stating to the user

- Firmware on the real flight controller should be the same PX4 version as the simulation, or parameters may not carry over.
- If printed landing gear was sized for a gentle touchdown, limit the descent rate with `MPC_LAND_SPEED` and say what the parts were sized for.

## Not verified

- This checklist has not been exercised in PX4 SITL or on a flight controller. The table is read from the upstream airframe file and PX4's `CA_ROTOR` parameter definitions, not observed.
- Frames other than quadrotor X.
- ArduPilot uses a different motor order. Do not apply this table to it.
