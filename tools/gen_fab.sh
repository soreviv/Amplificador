#!/usr/bin/env bash
# Genera el paquete de fabricacion (Gerbers + taladros + BOM + posiciones)
# para JLCPCB a partir del proyecto KiCad, de forma reproducible.
#
#   ./tools/gen_fab.sh
#
# Salida en fab/: gerbers/, bom.csv, positions.csv y los ZIP listos para subir.
set -euo pipefail

cd "$(dirname "$0")/.."
export KICAD9_FOOTPRINT_DIR="${KICAD9_FOOTPRINT_DIR:-/usr/share/kicad/footprints}"

PCB=amplificador_clase.kicad_pcb
SCH=amplificador_clase.kicad_sch
OUT=fab
GERB="$OUT/gerbers"

rm -rf "$OUT"
mkdir -p "$GERB"

# --- Gerbers (todas las capas de cobre/mascara/serigrafia/pasta + borde) ---
kicad-cli pcb export gerbers --no-protel-ext -o "$GERB" "$PCB"

# --- Taladros Excellon + mapa ---
kicad-cli pcb export drill --format excellon --drill-origin absolute \
  --excellon-units mm --generate-map --map-format gerberx2 -o "$GERB/" "$PCB"

# --- Quitar capas que el fabricante no usa (documentacion interna) ---
rm -f "$GERB"/*-B_Adhesive.gbr "$GERB"/*-F_Adhesive.gbr \
      "$GERB"/*-B_Courtyard.gbr "$GERB"/*-F_Courtyard.gbr \
      "$GERB"/*-B_Fab.gbr "$GERB"/*-F_Fab.gbr "$GERB"/*-Margin.gbr \
      "$GERB"/*-User_Comments.gbr "$GERB"/*-User_Drawings.gbr \
      "$GERB"/*-User_Eco1.gbr "$GERB"/*-User_Eco2.gbr

# --- BOM y posiciones (CPL) para ensamblaje ---
kicad-cli sch export bom \
  --fields 'Reference,Value,Footprint,${QUANTITY},${DNP}' \
  --labels 'Designator,Comment,Footprint,Qty,DNP' \
  --group-by Value --ref-range-delimiter "" -o "$OUT/bom.csv" "$SCH"

# Origen absoluto para que coincida con Gerbers/taladros (que usan absolute).
kicad-cli pcb export pos --side both --format csv --units mm \
  -o "$OUT/positions.csv" "$PCB"

# --- Empaquetar ---
( cd "$OUT" && zip -qr amplificador_clase_gerbers_jlcpcb.zip gerbers )
( cd "$OUT" && zip -q amplificador_clase_fab_completo.zip gerbers/* bom.csv positions.csv )

echo "Listo. Paquete en $OUT/"
ls -1 "$OUT"
