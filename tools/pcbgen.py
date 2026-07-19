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
def place_footprint(comp, x, y):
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
    txt = txt[:ins] + f'\t(at {x:g} {y:g})\n\t(uuid "{fu}")\n' + txt[ins:]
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
MARGIN = 15.0
COLS = 9
CELL_X = 45.0
CELL_Y = 42.0
n = len(gen.COMPONENTS)
rows = math.ceil(n / COLS)
board_w = COLS * CELL_X + 2 * MARGIN
board_h = rows * CELL_Y + 2 * MARGIN + 10

placed = []
for i, comp in enumerate(gen.COMPONENTS):
    col = i % COLS
    row = i // COLS
    x = MARGIN + CELL_X / 2 + col * CELL_X
    y = MARGIN + CELL_Y / 2 + row * CELL_Y
    placed.append(place_footprint(comp, x, y))

# mounting holes at corners
mh = [
    place_mounting_hole("H1", MARGIN/2, MARGIN/2),
    place_mounting_hole("H2", board_w - MARGIN/2, MARGIN/2),
    place_mounting_hole("H3", MARGIN/2, board_h - MARGIN/2),
    place_mounting_hole("H4", board_w - MARGIN/2, board_h - MARGIN/2),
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
    print(f"PCB written: {n} footprints, {len(netnames)} nets, "
          f"board {board_w:g}x{board_h:g} mm")
