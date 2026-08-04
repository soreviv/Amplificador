import os, re

SYMDIR = os.environ.get("KICAD9_SYMBOL_DIR", "/usr/share/kicad/symbols")

def read_lib(fname):
    return open(os.path.join(SYMDIR, fname), encoding="utf-8").read()

def match_paren(txt, i):
    depth = 0
    for k in range(i, len(txt)):
        c = txt[k]
        if c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
            if depth == 0:
                return k + 1
    raise ValueError("unbalanced")

def extract_top_symbol(txt, part):
    # top-level symbols are indented with a single tab
    pat = '\t(symbol "' + part + '"'
    i = txt.find(pat)
    if i < 0:
        # try without tab (first line)
        pat2 = '(symbol "' + part + '"'
        i = txt.find(pat2)
        if i < 0:
            return None
    return txt[i:match_paren(txt, i)]

def find_subblocks(block, tag):
    """Yield (start,end) of every '(tag ' occurrence with matched parens."""
    out = []
    idx = 0
    needle = '(' + tag
    while True:
        i = block.find(needle, idx)
        if i < 0:
            break
        # ensure token boundary
        nxt = block[i+len(needle):i+len(needle)+1]
        if nxt not in (' ', '\n', '\t', '('):
            idx = i + len(needle)
            continue
        j = match_paren(block, i)
        out.append((i, j))
        idx = j
    return out

def parse_pins(block, part):
    """Return list of dicts: {number,name,x,y,unit}. unit from sub-symbol name suffix _U_S."""
    pins = []
    # iterate sub-symbols  (symbol "PART_U_S" ...)
    for s, e in find_subblocks(block, "symbol"):
        sub = block[s:e]
        m = re.match(r'\(symbol "([^"]+)"', sub)
        if not m:
            continue
        subname = m.group(1)
        um = re.search(r'_(\d+)_(\d+)$', subname)
        unit = int(um.group(1)) if um else 1
        for ps, pe in find_subblocks(sub, "pin"):
            pin = sub[ps:pe]
            am = re.search(r'\(at ([\-0-9.]+) ([\-0-9.]+) ([\-0-9.]+)\)', pin)
            nm = re.search(r'\(number "([^"]+)"', pin)
            nn = re.search(r'\(name "([^"]+)"', pin)
            if am and nm:
                pins.append({
                    "number": nm.group(1),
                    "name": nn.group(1) if nn else "",
                    "x": float(am.group(1)),
                    "y": float(am.group(2)),
                    "unit": unit,
                })
    return pins

def resolve_raw(txt, part):
    block = extract_top_symbol(txt, part)
    if block is None:
        raise KeyError(part)
    ext = re.search(r'\(extends "([^"]+)"', block)
    if ext:
        return resolve_raw(txt, ext.group(1))
    return part, block

def load_flat(lib_fname, lib_nick, part):
    """Return (flattened_symbol_block, pins) with the symbol renamed to
    '<lib_nick>:<part>' and self-contained (extends resolved)."""
    txt = read_lib(lib_fname)
    base_name, base_block = resolve_raw(txt, part)
    b = base_block
    if base_name != part:
        b = b.replace('"' + base_name + '_', '"' + part + '_')  # inner sub-symbols
    # outer name -> lib:part
    b = b.replace('\t(symbol "' + base_name + '"',
                  '\t(symbol "' + lib_nick + ':' + part + '"', 1)
    if not b.lstrip().startswith('(symbol "' + lib_nick):
        # block may not have leading tab
        b = re.sub(r'\(symbol "' + re.escape(base_name) + '"',
                   '(symbol "' + lib_nick + ':' + part + '"', b, count=1)
    pins = parse_pins(b, part)
    return b, pins

if __name__ == "__main__":
    for f, lib, p in [("MCU_Microchip_ATmega.kicad_sym", "MCU_Microchip_ATmega", "ATmega328P-A"),
                      ("Regulator_Switching.kicad_sym", "Regulator_Switching", "LM2596S-5"),
                      ("Comparator.kicad_sym", "Comparator", "LM393"),
                      ("Device.kicad_sym", "Device", "LED")]:
        b, pins = load_flat(f, lib, p)
        print("====", p, "npins", len(pins), "outer:", b[:40].strip().replace("\n"," "))
        for pin in sorted(pins, key=lambda z: (z["unit"], int(re.sub(r'\D', '', z["number"]) or 0))):
            print("  u%d %s %-6s (%.2f,%.2f)" % (pin["unit"], pin["number"], pin["name"], pin["x"], pin["y"]))
