#!/usr/bin/env python3
"""Generate a valid KiCad 9 PCB (.kicad_pcb) for the Amplificador Clase-D.
Embeds real footprints from the installed libraries, assigns nets to pads to
match the schematic netlist, adds a board outline, mounting holes and GND
copper zones on both layers. Components are auto-placed on a grid (board is
delivered placed-but-unrouted, ready for layout)."""
import os, re, uuid, math
import gen

FPD = os.environ.get("KICAD9_FOOTPRINT_DIR", "/usr/share/kicad/footprints")
OUT = os.path.join(
    os.environ.get("AMP_REPO",
                   os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "amplificador_clase.kicad_pcb")

def U(seed):
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, "amp-pcb-" + seed))

def match_paren(txt, i):
    depth = 0
    for k in range(i, len(txt)):
        if txt[k] == '(':
            depth += 1
        elif txt[k] == ')':
            depth -= 1
            if depth == 0:
                return k + 1
    raise ValueError("unbalanced")

def read_fp(fpid):
    lib, name = fpid.split(":", 1)
    p = os.path.join(FPD, lib + ".pretty", name + ".kicad_mod")
    return open(p, encoding="utf-8").read()

# ---------------- net table ----------------
netnames = ["GND"]
for c in gen.COMPONENTS:
    for n in c["nets"].values():
        if n not in netnames:
            netnames.append(n)
netcode = {n: i + 1 for i, n in enumerate(netnames)}  # 0 reserved for no-net

# ---------------- footprint emit ----------------
def place_footprint(comp, x, y, rot=0):
    txt = read_fp(comp["fp"]).rstrip()
    assert txt.startswith("(footprint")
    # set reference / value property text (first occurrences)
    txt = txt.replace('(property "Reference" "REF**"',
                      f'(property "Reference" "{comp["ref"]}"', 1)
    txt = re.sub(r'\(property "Value" "[^"]*"',
                 f'(property "Value" "{comp["value"]}"', txt, count=1)
    # insert position + uuid after the (layer "...") line of the footprint
    m = re.search(r'\(layer "[^"]+"\)\n', txt)
    ins = m.end()
    fu = U("fp-" + comp["ref"])
    at = f'{x:g} {y:g}' + (f' {rot:g}' if rot else '')
    txt = txt[:ins] + f'\t(at {at})\n\t(uuid "{fu}")\n' + txt[ins:]
    # assign nets to pads
    out = []
    idx = 0
    pat = re.compile(r'\(pad "([^"]*)"')
    while True:
        mm = pat.search(txt, idx)
        if not mm:
            out.append(txt[idx:])
            break
        padnum = mm.group(1)
        start = mm.start()
        end = match_paren(txt, start)
        pad_txt = txt[start:end]
        net = comp["nets"].get(padnum)
        if net is not None and '(net ' not in pad_txt:
            code = netcode[net]
            # insert net just before the pad's closing paren
            pad_txt = pad_txt[:-1].rstrip() + \
                f'\n\t\t(net {code} "{net}")\n\t)'
        out.append(txt[idx:start])
        out.append(pad_txt)
        idx = end
    return "".join(out)

def place_mounting_hole(ref, x, y):
    txt = read_fp("MountingHole:MountingHole_3.2mm_M3").rstrip()
    txt = re.sub(r'\(property "Reference" "[^"]*"',
                 f'(property "Reference" "{ref}"', txt, count=1)
    m = re.search(r'\(layer "[^"]+"\)\n', txt)
    ins = m.end()
    fu = U("mh-" + ref)
    txt = txt[:ins] + f'\t(at {x:g} {y:g})\n\t(uuid "{fu}")\n' + txt[ins:]
    return txt

# ---------------- layout ----------------
# Board = 150 x 100 mm (main PCB target from BOM). Origin top-left, y down.
# Curated region-based placement: power/regs top, inputs left, audio chain
# center, TPA + LC filters + speaker terminals right, digital/thermal bottom.
board_w = 150.0
board_h = 100.0

# ref -> (x, y, rotation_deg). Coordinates tuned against real courtyard boxes.
LAYOUT = {
    # ---- DC power input + buck (top band, left->right) ----
    "J8":  (18, 15, 0),    # barrel jack 24V
    "F1":  (28, 12, 0),    # fuse clip 5x20
    "D1":  (54, 9, 0),     # schottky
    "D2":  (54, 15, 0),    # TVS
    "FB1": (64, 12, 0),    # ferrite bead
    "C1":  (20, 34, 0),    # 2200uF bulk
    "U5":  (78, 13, 0),    # LM2596 buck -> +5V
    "C22": (78.72, 38.098, 0),   # input bulk cap (U5)
    "D5": (67.77, 41.848, 0),    # catch diode (U5)
    "L5": (68.525, 29.098, 0),   # power inductor (U5)
    "C21": (79.089, 26.248, 0),  # output bulk cap (U5)
    # ---- analog regulators (top-right band) ----
    "U6":  (95, 12, 0),    # LM317 +15V
    "U7":  (108, 12, 0),   # LM337 -15V
    "U11": (120, 11, 0),   # 79L05 -5V
    "R10": (95, 24, 0), "R11": (100, 24, 0),
    "R12": (108, 24, 0), "R13": (113, 24, 0),
    "C17": (95, 30, 0), "C18": (100, 30, 0),
    "C19": (119, 24, 0), "C20": (124, 24, 0),
    "J_ACN": (141, 30, 90),  # -V unreg terminal
    # ---- inputs (left column) ----
    "J1":  (16, 62, 0),    # XLR balanced in
    "R7":  (33, 49, 0), "R8": (38, 49, 0),
    "U3":  (37, 58, 0),    # THAT1200
    "U10": (18, 88, 90),   # CSR8645 module header
    "J2":  (36, 90, 0),    # RCA L/R header
    # ---- audio chain (center) ----
    "U2":  (60, 57, 0),    # PGA2311
    "U9":  (60, 73, 0),    # CD4052 selector
    "RV1": (52, 32, 0),    # dual pot (volume)
    # ---- TPA3116 + decoupling (center-right) ----
    "U1":  (98, 62, 0),    # TPA3116D2
    "C2":  (83, 51, 0), "C3": (90, 45, 0),
    "C12": (105, 59, 0), "C13": (108, 61, 0),
    "C10": (105, 63, 0), "C11": (108, 65, 0),
    # ---- LC output filters + speaker terminals (right) ----
    "L1":  (114, 50, 0), "L2": (128, 50, 0),
    "C6":  (114, 57, 0), "C7": (132, 57, 0),
    "L3":  (114, 64, 0), "L4": (128, 64, 0),
    "C8":  (114, 72, 0), "C9": (128, 72, 0),
    "J4":  (143, 53, 90),  # SPK_L terminal
    "J5":  (143, 71, 90),  # SPK_R terminal
    # ---- digital section (bottom) ----
    "U4":  (60, 90, 0),    # ATmega328P
    "Y1":  (46, 88, 0),
    "C14": (43, 95, 0), "C15": (49, 95, 0),
    "R1":  (67, 84, 0), "C16": (67, 88, 0),
    "OLED1": (83, 88, 0),  # OLED header (vertical 1x4, extends down to ~y95.6)
    "ENC1": (100, 89, 0),  # encoder
    # PWR/CLIP LEDs in a single row between U4 and OLED1, below U4's courtyard
    # (keeps the bottom-edge channel clear for ENC_SW/MUX/SPI escapes)
    "LED1": (67.5, 95.7, 0), "R5": (71.0, 95.7, 0),
    "LED2": (74.5, 95.7, 0), "R6": (78.0, 95.7, 0),
    # ---- thermal sense / fan comparator (bottom-right) ----
    "U8":  (128, 84, 0),   # LM393
    "TH1": (128, 91, 0),   # NTC
    "R2":  (122, 96, 0), "R3": (130, 96, 0), "R4": (135, 96, 0),
    "R14": (143.705, 59.498, 0),  # FAN_ON pull-up
    "R15": (139.705, 59.498, 0),  # MOSFET gate resistor
    "Q2": (121.411, 74.248, 0),   # low-side N-MOSFET (fan driver)
    "D6": (139.77, 78.848, 0),    # flyback diode (fan)
    "J6": (123.302, 40.155, 90),  # fan terminal (+5V)
}

placed = []
_fallback = 0
for comp in gen.COMPONENTS:
    if comp["ref"] in LAYOUT:
        x, y, rot = LAYOUT[comp["ref"]]
    else:  # safety net for any unplaced ref
        x = 5 + (_fallback % 10) * 4
        y = 5 + (_fallback // 10) * 4
        rot = 0
        _fallback += 1
    placed.append(place_footprint(comp, x, y, rot))

# mounting holes 4mm from each corner
mh = [
    place_mounting_hole("H1", 4, 4),
    place_mounting_hole("H2", board_w - 4, 4),
    place_mounting_hole("H3", 4, board_h - 4),
    place_mounting_hole("H4", board_w - 4, board_h - 4),
]

# ---------------- board sections ----------------
def net_decls():
    out = ['\t(net 0 "")']
    for name in netnames:
        out.append(f'\t(net {netcode[name]} "{name}")')
    return "\n".join(out)

def edge_cuts():
    x0, y0, x1, y1 = 0, 0, board_w, board_h
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    segs = []
    for (ax, ay), (bx, by) in zip(corners, corners[1:]):
        segs.append(f'\t(gr_line (start {ax:g} {ay:g}) (end {bx:g} {by:g}) '
                    f'(stroke (width 0.15) (type solid)) (layer "Edge.Cuts") '
                    f'(uuid "{U(f"edge-{ax}-{ay}-{bx}-{by}")}"))')
    return "\n".join(segs)

def gnd_zone(layer, tag):
    pts = f'(xy 0 0) (xy {board_w:g} 0) (xy {board_w:g} {board_h:g}) (xy 0 {board_h:g})'
    return f'''\t(zone
\t\t(net {netcode["GND"]})
\t\t(net_name "GND")
\t\t(layer "{layer}")
\t\t(uuid "{U("zone-"+tag)}")
\t\t(hatch edge 0.5)
\t\t(connect_pads (clearance 0.25))
\t\t(min_thickness 0.25)
\t\t(fill (thermal_gap 0.5) (thermal_bridge_width 0.5))
\t\t(polygon (pts {pts}))
\t)'''

LAYERS = '''\t(layers
\t\t(0 "F.Cu" signal)
\t\t(2 "B.Cu" signal)
\t\t(9 "F.Adhes" user "F.Adhesive")
\t\t(11 "B.Adhes" user "B.Adhesive")
\t\t(13 "F.Paste" user)
\t\t(15 "B.Paste" user)
\t\t(5 "F.SilkS" user "F.Silkscreen")
\t\t(7 "B.SilkS" user "B.Silkscreen")
\t\t(1 "F.Mask" user)
\t\t(3 "B.Mask" user)
\t\t(17 "Dwgs.User" user "User.Drawings")
\t\t(19 "Cmts.User" user "User.Comments")
\t\t(21 "Eco1.User" user "User.Eco1")
\t\t(23 "Eco2.User" user "User.Eco2")
\t\t(25 "Edge.Cuts" user)
\t\t(27 "Margin" user)
\t\t(31 "F.CrtYd" user "F.Courtyard")
\t\t(29 "B.CrtYd" user "B.Courtyard")
\t\t(35 "F.Fab" user)
\t\t(33 "B.Fab" user)
\t)'''

pcb = f'''(kicad_pcb
\t(version 20241229)
\t(generator "pcbnew")
\t(generator_version "9.0")
\t(general
\t\t(thickness 1.6)
\t\t(legacy_teardrops no)
\t)
\t(paper "A3")
\t(title_block
\t\t(title "Amplificador Clase-D Profesional")
\t\t(rev "3.0")
\t\t(company "soreviv")
\t)
{LAYERS}
\t(setup
\t\t(pad_to_mask_clearance 0)
\t\t(allow_soldermask_bridges_in_footprints no)
\t\t(grid_origin 0 0)
\t)
{net_decls()}
{chr(10).join(placed)}
{chr(10).join(mh)}
{edge_cuts()}
{gnd_zone("F.Cu","f")}
{gnd_zone("B.Cu","b")}
)
'''

if __name__ == "__main__":
    open(OUT, "w").write(pcb)
    print(f"PCB written: {len(placed)} footprints, {len(netnames)} nets, "
          f"board {board_w:g}x{board_h:g} mm")
