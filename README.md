# Amplificador Clase D Profesional — TPA3116D2

Amplificador estéreo 2×50 W Clase D con entrada balanceada, control de volumen digital, Bluetooth y microcontrolador, diseñado en **KiCad 9**.

![Esquemático](circuito.svg)

## Arquitectura (rev 3.0)

| Bloque | IC | Función |
|--------|----|---------|
| Amplificador | TPA3116D2 (U1) | Clase D 2×50 W, PVCC = +24 V |
| Volumen digital | PGA2311 (U2) | Control estéreo SPI, ±5 V |
| Entrada balanceada | THAT1200 (U3) | Line receiver XLR → single-ended |
| Microcontrolador | ATmega328P (U4) | Menú, encoder, display, selección de fuente |
| Bluetooth | CSR8645 (U10) | Módulo BT con antena externa |
| Selector de fuente | CD4052 (U9) | MUX analógico XLR/RCA/BT |
| Protección térmica | LM393 (U8) + NTC | Comparador → driver ventilador autónomo |
| Display | SSD1306 OLED 128×64 | I²C, menú y estado |
| Reguladores | LM2596 (+5 V), LM317 (+15 V), LM337 (−15 V), 79L05 (−5 V) | Rails analógico y digital |

### Diagrama de bloques

```
        ┌──────────┐
 XLR ──►│ THAT1200 │──┐
        └──────────┘  │  ┌────────┐   ┌───────────┐   ┌─────────┐
 RCA ─────────────────┼─►│ CD4052 ├──►│  PGA2311  ├──►│TPA3116D2├──► Speakers
        ┌──────────┐  │  │ (MUX)  │   │ (Vol Dig) │   │ 2×50W   │
 BT  ──►│ CSR8645  │──┘  └───┬────┘   └─────┬─────┘   └────┬────┘
        └──────────┘      SEL│          SPI  │          LC Filter
                       ┌────┴─────┐         │
                       │ATmega328P├─────────┘
                       │ Encoder  │
                       │ OLED I²C │
                       └──────────┘
```

## Estructura del repositorio

```
├── amplificador_clase.kicad_pro   # Proyecto KiCad 9
├── amplificador_clase.kicad_sch   # Esquemático (pasa ERC)
├── amplificador_clase.kicad_pcb   # PCB — componentes colocados, pendiente de ruteo
├── libraries/
│   └── amplificador_clase.kicad_sym   # Símbolos custom (TPA3116D2, PGA2311, etc.)
├── fab/
│   └── gerbers/                   # Gerbers de fabricación (pendiente)
├── tools/
│   ├── gen.py                     # Generador de esquemático
│   ├── pcbgen.py                  # Generador de layout PCB
│   ├── gen_fab.sh                 # Script para exportar Gerbers
│   ├── dsn_prep.py                # Preparación para autorouter
│   └── finalize_pcb.py            # Post-procesado del PCB
├── Guidelines.md                  # Guía técnica de diseño (reglas de layout, térmicas, EMI)
├── BOM.md                         # Lista de materiales con precios y proveedores (MX)
├── circuito.svg                   # Diagrama del circuito
└── tpa3116_pcb_layout.png         # Referencia de layout del TPA3116
```

## Cómo abrir el proyecto

1. Instalar [KiCad 9](https://www.kicad.org/download/)
2. `File → Open Project → amplificador_clase.kicad_pro`
3. Los símbolos custom se cargan automáticamente desde `libraries/`

## Estado actual

- ✅ Esquemático completo (pasa ERC — solo avisos benignos)
- ✅ 75 footprints colocados en la PCB
- ✅ BOM completa con precios y proveedores mexicanos
- ⚠️ **PCB sin rutear** — 0 tracks, 0 vías, 0 zonas de cobre
- ⚠️ **Gerbers no generados**
- ⚠️ **DRC no ejecutado** sobre diseño ruteado

## Costo estimado por unidad

**\$5,870 – \$7,650 MXN** (ver [BOM.md](BOM.md) para desglose completo)

Versión reducida (sin PGA2311, THAT1200, OLED): ~\$4,500 – \$5,500 MXN

## Documentación

- [Guidelines.md](Guidelines.md) — Reglas de diseño PCB, gestión térmica, star-ground, EMI
- [BOM.md](BOM.md) — Lista de materiales, proveedores y estrategia de compra

## Licencia

*Por definir.*
