# Helpers to paste at the top of an Autodesk Fusion Python script.
# Write dimensions in millimetres. The Fusion API works in centimetres, so every helper scales by MM.
# Convention used here: +X forward, +Z up.
import math
import adsk.core, adsk.fusion

MM = 0.1
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
if not design:
    raise Exception('Open a Fusion design before running this script')
root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()


def P(name):
    """Value of a user parameter, in mm."""
    return design.userParameters.itemByName(name).value / MM


def pt(x, y, z):
    return adsk.core.Point3D.create(x * MM, y * MM, z * MM)


def vec(x, y, z):
    return adsk.core.Vector3D.create(x, y, z)


def new_comp(name):
    """Add an empty component under the root. Refuses to make a second one with the same name."""
    for o in root.occurrences:
        if o.component.name == name:
            raise Exception('Component already exists: ' + name)
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    occ.component.name = name
    return occ


def cyl(p1, p2, d, d_in=0):
    """Temporary solid cylinder from p1 to p2 with diameter d; a tube if d_in > 0."""
    b = tbm.createCylinderOrCone(pt(*p1), d / 2 * MM, pt(*p2), d / 2 * MM)
    if d_in > 0:
        inner = tbm.createCylinderOrCone(pt(*p1), d_in / 2 * MM, pt(*p2), d_in / 2 * MM)
        tbm.booleanOperation(b, inner, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    return b


def box(c, L, W, H, ang_deg=0.0):
    """Temporary box centred at c, L along X, W along Y, H along Z, turned ang_deg about Z."""
    a = math.radians(ang_deg)
    obb = adsk.core.OrientedBoundingBox3D.create(
        pt(*c), vec(math.cos(a), math.sin(a), 0), vec(-math.sin(a), math.cos(a), 0),
        L * MM, W * MM, H * MM)
    return tbm.createBox(obb)


def add_bodies(comp, named_bodies):
    """named_bodies: list of (name, temporary body). Adds them to comp inside one base feature."""
    bf = comp.features.baseFeatures.add()
    bf.startEdit()
    out = []
    for n, b in named_bodies:
        body = comp.bRepBodies.add(b, bf)
        body.name = n
        out.append(body)
    bf.finishEdit()
    return out


def polar(r, ang_deg, z):
    a = math.radians(ang_deg)
    return (r * math.cos(a), r * math.sin(a), z)
