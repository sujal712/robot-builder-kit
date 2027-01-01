"""Report how the copper on a KiCad board is used, layer by layer.

Run with the Python that ships with KiCad (it provides the pcbnew module):

    python copper_layer_report.py board.kicad_pcb [--nets /VIN /+3V3] [--keepout-of U1]

Prints, for each copper layer, the number of track segments, their total length and how many
nets they carry. Then, for each filled zone, how many separate pieces it fills as: a ground
plane that reports more than one piece has been cut up by routing.

--nets        also print the track widths used on these nets
--keepout-of  also measure copper inside the keep-out areas of this footprint (for example
              the antenna keep-out of a radio module); the result should be 0
The board file is only read, never written.
"""
import argparse
import collections

import pcbnew
from pcbnew import ToMM


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("board")
    ap.add_argument("--nets", nargs="*", default=[])
    ap.add_argument("--keepout-of", metavar="REF")
    args = ap.parse_args()

    b = pcbnew.LoadBoard(args.board)
    seg = collections.defaultdict(lambda: [0, 0.0, set()])
    width = collections.defaultdict(set)
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            continue
        s = seg[b.GetLayerName(t.GetLayer())]
        s[0] += 1
        s[1] += ToMM(t.GetLength())
        s[2].add(t.GetNetname())
        width[t.GetNetname()].add(round(ToMM(t.GetWidth()), 2))

    print("board thickness mm:", ToMM(b.GetDesignSettings().GetBoardThickness()),
          " copper layers:", b.GetCopperLayerCount())
    for layer in b.GetEnabledLayers().CuStack():
        name = b.GetLayerName(layer)
        n, length, nets = seg[name]
        line = f"{name}: {n} segments, {length:.0f} mm, {len(nets)} nets"
        if name.startswith("In") and nets:
            line += ": " + ", ".join(sorted(x.strip("/") for x in nets))
        print(line)

    for net in args.nets:
        print(f"{net}: widths mm {sorted(width.get(net, []))}")

    for z in b.Zones():
        if not z.GetIsRuleArea():
            filled = z.GetFilledPolysList(z.GetLayer())
            print(f"zone {z.GetZoneName() or '(unnamed)'} on {b.GetLayerName(z.GetLayer())}: "
                  f"{filled.OutlineCount()} filled piece(s), {z.GetFilledArea() / 1e12:.0f} mm2")

    if args.keepout_of:
        fp = b.FindFootprintByReference(args.keepout_of)
        if fp is None:
            raise SystemExit(f"no footprint with reference {args.keepout_of}")
        area = pcbnew.SHAPE_POLY_SET()
        for kz in fp.Zones():
            area.Append(pcbnew.SHAPE_POLY_SET(kz.Outline()))
        area.Simplify()  # the same keep-out drawn on several layers counts once
        # shrink by 0.05 mm so rounding at the keep-out edge is not counted
        area.Deflate(pcbnew.FromMM(0.05), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, pcbnew.FromMM(0.01))
        print(f"keep-out of {args.keepout_of}: {area.Area() / 1e12:.1f} mm2")
        for z in b.Zones():
            if z.GetIsRuleArea():
                continue
            fill = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(z.GetLayer()))
            fill.BooleanIntersection(area)
            print(f"  zone copper inside, {z.GetZoneName() or '(unnamed)'}: {fill.Area() / 1e12:.2f} mm2")
        n = sum(1 for t in b.GetTracks() if area.Contains(t.GetPosition()))
        print("  tracks or vias starting inside:", n)


if __name__ == "__main__":
    main()
