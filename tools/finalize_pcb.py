#!/usr/bin/env python3
"""Import FreeRouting SES, set via minima, solid-connect + fill GND zones,
add one GND stitching via per isolated GND fill region, report connectivity."""
import sys, pcbnew

PCB = "amplificador_clase.kicad_pcb"
SES = sys.argv[1] if len(sys.argv) > 1 else "/tmp/amp.ses"

b = pcbnew.LoadBoard(PCB)
pcbnew.ImportSpecctraSES(b, SES)
bds = b.GetDesignSettings()
bds.m_ViasMinSize = pcbnew.FromMM(0.6)
bds.m_MinThroughDrill = pcbnew.FromMM(0.3)
ni = b.GetNetInfo()
codes = {ni.GetNetItem(i).GetNetname(): ni.GetNetItem(i).GetNetCode()
         for i in range(ni.GetNetCount())}


def track(x1, y1, x2, y2, net, w, layer):
    t = pcbnew.PCB_TRACK(b)
    t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(x1), pcbnew.FromMM(y1)))
    t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x2), pcbnew.FromMM(y2)))
    t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(layer); t.SetNetCode(codes[net]); b.Add(t)


def via(x, y, net):
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
    v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3))
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNetCode(codes[net]); b.Add(v)


# Tie GND pins whose local fill puddle gets pinched off: a short stub routed
# OUTWARD from the chip to a via that drops onto the main B.Cu GND plane.
GND_TIES = [((55.84, 88.80), (54.60, 88.80)),   # U4.3  (left)
            ((55.84, 90.40), (54.60, 90.40)),   # U4.5  (left)
            ((64.16, 89.60), (65.40, 89.60)),   # U4.21 (right)
            ((57.52, 74.91), (56.30, 74.91))]   # U9.6  (left)
for (px, py), (vx, vy) in GND_TIES:
    vp = pcbnew.VECTOR2I(pcbnew.FromMM(vx), pcbnew.FromMM(vy))
    for t in list(b.GetTracks()):
        if isinstance(t, pcbnew.PCB_VIA) and \
                (t.GetPosition() - vp).EuclideanNorm() < pcbnew.FromMM(0.4):
            b.Remove(t)
    track(px, py, vx, vy, "GND", 0.3, pcbnew.F_Cu)
    via(vx, vy, "GND")

for z in b.Zones():
    if z.GetNetname() == "GND":
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)

# --- Thermal vias under U1 (TPA3116D2) exposed GND pad, between the pin rows ---
for tx in (96.5, 98.0, 99.5):
    for ty in (57.5, 59.2, 60.9, 62.5):
        via(tx, ty, "GND")

pcbnew.ZONE_FILLER(b).Fill(b.Zones())

# --- GND stitching: one via per isolated GND fill region that overlaps the
#     opposite-layer GND plane ---
Z = {z.GetLayer(): z for z in b.Zones() if z.GetNetname() == "GND"}
Fl = pcbnew.F_Cu
Bl = [l for l in Z if l != Fl][0]
existing = [t.GetPosition() for t in b.GetTracks() if isinstance(t, pcbnew.PCB_VIA)]
holes = [p.GetPosition() for f in b.GetFootprints() for p in f.Pads()
         if p.GetDrillSize().x > 0]
CS = pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS


def far(pt, pts, mm):
    return all((pcbnew.ToMM(pt.x - q.x))**2 + (pcbnew.ToMM(pt.y - q.y))**2 >= mm * mm
               for q in pts)


def stitch(zone, lyr, otherpoly):
    """Place one GND via inside the region's overlap with the opposite-layer GND
    plane (guarantees the via connects both planes)."""
    n = 0
    fp = zone.GetFilledPolysList(lyr)
    for i in range(fp.OutlineCount()):
        reg = pcbnew.SHAPE_POLY_SET(); reg.AddOutline(fp.Outline(i))
        inter = pcbnew.SHAPE_POLY_SET(reg); inter.BooleanIntersection(otherpoly)
        if inter.OutlineCount() == 0 or inter.Area() < pcbnew.FromMM(1.0) ** 2:
            continue
        inter.Inflate(pcbnew.FromMM(-0.5), CS, pcbnew.FromMM(0.02))
        if inter.OutlineCount() == 0:
            continue
        for k in range(inter.OutlineCount()):
            ol = inter.Outline(k)
            if ol.PointCount() < 3:
                continue
            done = False
            for j in range(ol.PointCount()):
                c = ol.CPoint(j); pt = pcbnew.VECTOR2I(int(c.x), int(c.y))
                if far(pt, existing, 2.0) and far(pt, holes, 1.6):
                    via(pcbnew.ToMM(pt.x), pcbnew.ToMM(pt.y), "GND")
                    existing.append(pt); n += 1; done = True; break
            if done:
                break
    return n


added = stitch(Z[Fl], Fl, Z[Bl].GetFilledPolysList(Bl))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
added += stitch(Z[Bl], Bl, Z[Fl].GetFilledPolysList(Fl))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
print("stitching vias added:", added)

# --- Silkscreen cleanup: hide mounting-hole refs clipped by the board edge ---
fps = {f.GetReference(): f for f in b.GetFootprints()}
for ref in ("H1", "H2", "H3", "H4"):
    if ref in fps:
        fps[ref].Reference().SetVisible(False)

b.BuildConnectivity()
conn = b.GetConnectivity()
print("total unconnected:", conn.GetUnconnectedCount(True))
b.Save(PCB)
