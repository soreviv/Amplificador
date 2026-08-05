#!/usr/bin/env python3
"""Add fixed OUT* escapes off the TPA3116D2 HTSSOP (the 0.65 mm pin pitch can't
fan out a wide track directly) and export a Specctra DSN for FreeRouting."""
import sys, pcbnew

PCB = "amplificador_clase.kicad_pcb"
DSN = sys.argv[1] if len(sys.argv) > 1 else "/tmp/amp.dsn"

b = pcbnew.LoadBoard(PCB)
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


# pad_y, B.Cu escape target x, escape y, net
for py, cx, cy, net in [(59.075, 105.775, 59.0, "OUTPR"),
                        (60.375, 108.775, 61.0, "OUTNR"),
                        (62.975, 105.775, 63.0, "OUTPL"),
                        (64.275, 108.775, 65.0, "OUTNL")]:
    track(101.65, py, 102.7, py, net, 0.3, pcbnew.F_Cu)
    via(102.7, py, net)
    track(102.7, py, cx, cy, net, 0.5, pcbnew.B_Cu)
    via(cx, cy, net)

# PVCC pin buses: link the adjacent PVCC pins of U1 so the router only has to
# feed the rail once (otherwise it leaves a floating 1 mm stub at pin 18).
track(101.65, 65.575, 101.65, 66.875, "PVCC", 0.5, pcbnew.F_Cu)
track(101.65, 57.125, 101.65, 57.775, "PVCC", 0.5, pcbnew.F_Cu)

# GND pin ties: reserve an outward stub + plane via so the router keeps clear.
for (px, py), (vx, vy) in [((55.84, 88.80), (54.60, 88.80)),
                           ((55.84, 90.40), (54.60, 90.40)),
                           ((64.16, 89.60), (65.40, 89.60)),
                           ((57.52, 74.91), (56.30, 74.91))]:
    track(px, py, vx, vy, "GND", 0.3, pcbnew.F_Cu)
    via(vx, vy, "GND")

print("export DSN:", pcbnew.ExportSpecctraDSN(b, DSN))
