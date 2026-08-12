# Lista Completa de Materiales (BOM)
## Amplificador Clase D Profesional con Bluetooth y Control Digital

---

## 📦 SEMICONDUCTORES

| Cant | Referencia | Descripción | Part Number | Fabricante | Precio Aprox (MXN) | Proveedor |
|------|------------|-------------|-------------|------------|-------------------|-----------|
| 1 | U1 | TPA3116D2 - Amplificador Clase D 2×50W | TPA3116D2DAPR | Texas Instruments | $180-220 | Mouser, LCSC |
| 1 | U2 | PGA2311 - Control Volumen Digital Estéreo | PGA2311UA | Texas Instruments | $380-450 | Mouser, Digikey |
| 1 | U3 | THAT1200 - Balanced Line Receiver | THAT1200P8 | THAT Corporation | $250-320 | Mouser, Digikey |
| 1 | U4 | ATmega328P - Microcontrolador | ATMEGA328P-AU | Microchip | $85-120 | Mouser, Electronica Steren |
| 1 | U5 | LM2596 - Buck Converter 24V→5V | LM2596S-5.0 | Texas Instruments | $45-65 | LCSC, Steren |
| 1 | U6 | LM317 - Regulador +15V | LM317T | Texas Instruments | $18-25 | SASA, Steren |
| 1 | U7 | LM337 - Regulador -15V | LM337T | Texas Instruments | $18-25 | SASA, Steren |
| 1 | U8 | LM393 - Comparador Dual | LM393DR | Texas Instruments | $12-18 | Mouser, LCSC |
| 1 | U9 | CD4052 - Multiplexer Analógico | CD4052BE | Texas Instruments | $15-22 | Steren, SASA |
| 1 | U10 | CSR8645 Módulo Bluetooth | CSR8645 Module | Varios | $180-250 | AliExpress, Mercado Libre |
| 1 | U11 | 79L05 - Regulador -5V (rail analógico PGA/CD4052) | LM79L05 | Texas Instruments | $10-15 | Mouser, LCSC |

---

## 🔌 DIODOS Y PROTECCIÓN

| Cant | Referencia | Descripción | Part Number | Fabricante | Precio Aprox (MXN) | Proveedor |
|------|------------|-------------|-------------|------------|-------------------|-----------|
| 1 | D1 | Diodo Schottky 3A 40V | 1N5822 | Vishay | $8-12 | SASA, Mouser |
| 1 | D2 | TVS Diode 30V | P6KE30A | Littelfuse | $12-18 | Mouser, LCSC |
| 2 | D3, D4 | Diodo Rectificador 1A | 1N4007 | Vishay | $2-4 c/u | SASA, Steren |
| 1 | D5 | Diodo Schottky de rueda libre (buck U5/LM2596) | 1N5822 | Vishay | $8-12 | SASA, Mouser |
| 2 | LED1, LED2 | LED 3mm Verde/Rojo | - | Genérico | $3-5 c/u | Steren, SASA |

---

## 🔧 RESISTENCIAS (1/4W, 1%, Película Metálica)

| Cant | Valor | Referencia | Precio Unit (MXN) | Total (MXN) |
|------|-------|------------|------------------|-------------|
| 10 | 470Ω | R5, etc | $2 | $20 |
| 10 | 1kΩ | R1, etc | $2 | $20 |
| 8 | 10kΩ | R4, etc | $2 | $16 |
| 4 | 47kΩ | R2, R3, etc | $2 | $8 |
| 2 | 100kΩ | - | $2 | $4 |
| 1 | 10kΩ | R14 (pull-up FAN_ON) | $2 | $2 |
| 2 | 0.1Ω 2W | R_sense (corriente) | $12 | $24 |

**Subtotal Resistencias:** ~$92

---

## 🎛️ POTENCIÓMETROS Y CONTROLES

| Cant | Referencia | Descripción | Part Number | Precio Aprox (MXN) | Proveedor |
|------|------------|-------------|-------------|-------------------|-----------|
| 1 | RV1/RV2 | Potenciómetro Dual 10kΩ Log (Volumen) | ALPS RK27112 | $450-650 | AliExpress, eBay |
| 2 | RV3, RV4 | Potenciómetro 50kΩ Lin (Bass/Treble) | ALPS RK09 | $80-120 c/u | AliExpress |
| 1 | ENC1 | Encoder Rotatorio con Switch | EC11 | $35-55 | Steren, LCSC |

**Subtotal Controles:** ~$800

---

## ⚡ CAPACITORES

### Electrolíticos (Low ESR)

| Cant | Valor | Voltaje | Referencia | Precio Unit (MXN) | Total (MXN) |
|------|-------|---------|------------|------------------|-------------|
| 2 | 2200µF | 35V | C1 | $35 | $70 |
| 4 | 100µF | 35V | C2, C22, etc | $8 | $32 |
| 1 | 100µF | 25V | C21 (salida buck U5) | $8 | $8 |
| 4 | 47µF | 50V | - | $6 | $24 |
| 6 | 10µF | 50V | - | $4 | $24 |

### Cerámicos X7R/C0G

| Cant | Valor | Voltaje | Referencia | Precio Unit (MXN) | Total (MXN) |
|------|-------|---------|------------|------------------|-------------|
| 10 | 0.1µF | 50V | C3, C10, C11 | $3 | $30 |
| 4 | 1µF | 50V | - | $4 | $16 |
| 4 | 10µF | 25V | - | $5 | $20 |

### Film Polipropileno (Audio Grade)

| Cant | Valor | Voltaje | Referencia | Precio Unit (MXN) | Total (MXN) |
|------|-------|---------|------------|------------------|-------------|
| 4 | 0.68µF | 100V | C6-C9 (filtro LC) | $25 | $100 |
| 2 | 2.2µF | 50V | C4, C5 (entrada) | $18 | $36 |
| 4 | 1µF | 100V | - | $15 | $60 |

**Subtotal Capacitores:** ~$412

---

## 🧲 INDUCTORES

| Cant | Referencia | Descripción | Part Number | Precio Aprox (MXN) | Proveedor |
|------|------------|-------------|-------------|-------------------|-----------|
| 4 | L1-L4 | Inductor 10µH 5A Toroide | SRR1260-100M | Bourns | $45-65 c/u | Mouser, LCSC |
| 1 | L5 | Inductor de potencia 33µH (buck U5/LM2596) | SRR1260-330M | Bourns | $45-65 | Mouser, LCSC |
| 1 | FB1 | Ferrite Bead 600Ω@100MHz | BLM21PG601 | Murata | $8-12 | Mouser |

**Subtotal Inductores:** ~$260

---

## 🔌 CONECTORES Y INTERFACES

| Cant | Referencia | Descripción | Precio Aprox (MXN) | Proveedor |
|------|------------|-------------|-------------------|-----------|
| 1 | J1 | Conector XLR Hembra Panel | $85-120 | Steren, SASA |
| 2 | J2, J3 | Conector RCA Hembra (par) | $45-65 | Steren |
| 4 | J4-J7 | Terminales Bornera 5mm (J4/J5 parlantes, J6 ventilador, J7 libre) | $12-18 c/u | SASA, Steren |
| 1 | J8 | Jack DC 5.5×2.1mm Panel | $15-25 | Steren |
| 1 | J9 | USB Mini/Micro Panel | $25-35 | LCSC |
| 1 | SW1 | Switch 3 posiciones | $35-55 | Steren |
| 1 | SW2 | Push Button con LED | $28-42 | Steren |
| 1 | - | Antena Bluetooth externa | $45-75 | AliExpress |

**Subtotal Conectores:** ~$450

---

## 📺 DISPLAY Y VISUALIZACIÓN

| Cant | Referencia | Descripción | Part Number | Precio Aprox (MXN) | Proveedor |
|------|------------|-------------|-------------|-------------------|-----------|
| 1 | OLED1 | Display OLED 128×64 I2C | SSD1306 | $120-180 | Mercado Libre, LCSC |
| 2 | - | LED 3mm soporte panel | - | $5-8 c/u | Steren |

**Subtotal Display:** ~$190

---

## 🔋 FUENTE DE ALIMENTACIÓN

| Cant | Referencia | Descripción | Precio Aprox (MXN) | Proveedor |
|------|------------|-------------|-------------------|-----------|
| 1 | PS1 | Fuente 24V 5A (120W) Switching | $350-550 | Mercado Libre, SASA |
| 1 | F1 | Fusible 5A Rápido 5×20mm | $8-12 | SASA |
| 1 | - | Portafusible Panel | $25-35 | Steren |
| 1 | T1 | Transformador Toroidal ±15V 0.5A (alternativo) | $280-400 | SASA, Compel |

**Subtotal Fuente:** ~$550 (con fuente switching)

---

## 🌡️ GESTIÓN TÉRMICA

| Cant | Referencia | Descripción | Precio Aprox (MXN) | Proveedor |
|------|------------|-------------|-------------------|-----------|
| 1 | HS1 | Disipador TO-220 40×25×10mm | $45-75 | SASA, LCSC |
| 1 | - | Pasta térmica 1g | $25-40 | Steren |
| 1 | - | Ventilador 40/50mm 5V (J6) | $35-55 | Mercado Libre, AliExpress |
| 1 | TH1 | Termistor NTC 10kΩ | $12-18 | Mouser, LCSC |
| 1 | Q2 | MOSFET N-Ch lógico (driver ventilador) | AO3400A | $3-6 | LCSC |
| 1 | D6 | Diodo Schottky rueda libre (ventilador) | 1N5822 | $8-12 | SASA, Mouser |
| 4 | - | Tornillos M3 + arandelas disipador | $5-8 | Tlapalería |

**Subtotal Térmico:** ~$210

---

## 📦 GABINETE Y MECÁNICA

| Cant | Descripción | Precio Aprox (MXN) | Proveedor |
|------|-------------|-------------------|-----------|
| 1 | Gabinete Aluminio 250×180×80mm | $650-950 | AliExpress, Mercado Libre |
| 20 | Tornillos M3×10mm + tuercas | $30-45 | Tlapalería |
| 8 | Espaciadores M3×10mm (standoff) | $25-35 | Steren |
| 4 | Pies de goma adhesivos | $20-30 | Steren |
| 2 | Perillas para potenciómetro | $35-55 c/u | Steren |
| 1 | Perilla encoder (grande) | $45-75 | Steren |

**Subtotal Mecánico:** ~$950

---

## 🔌 PCB

| Cant | Descripción | Especificaciones | Precio Aprox (MXN) | Proveedor |
|------|-------------|-----------------|-------------------|-----------|
| 1 | PCB Principal | 150×100mm, 4 capas, 2oz | $800-1200 (5 pzas) | JLCPCB, PCBWay |
| 1 | PCB Control | 80×60mm, 2 capas | $300-450 (5 pzas) | JLCPCB, PCBWay |

**Subtotal PCB:** ~$1400 (para 5 unidades)

---

## 📋 RESUMEN DE COSTOS (MXN)

| Categoría | Costo Estimado |
|-----------|----------------|
| Semiconductores | $1,300 - 1,700 |
| Componentes Pasivos | $1,000 - 1,300 |
| Controles y Conectores | $1,250 - 1,600 |
| Display | $190 - 220 |
| Fuente de Alimentación | $550 - 700 |
| Gestión Térmica | $210 - 280 |
| Gabinete y Mecánica | $950 - 1,300 |
| PCBs (promedio por unidad) | $420 - 550 |
| **TOTAL POR UNIDAD** | **$5,870 - 7,650** |

---

## 🛒 ESTRATEGIA DE COMPRA RECOMENDADA

### Compra Local (México)

**SASA Electrónica** - Resistencias, capacitores básicos, conectores
- Dirección: Varias sucursales en CDMX
- Web: sasa.com.mx

**Electrónica Steren** - Componentes básicos, gabinetes, herramientas
- Dirección: Múltiples sucursales
- Web: steren.com.mx

**Compel Electrónica** - Transformadores, inductores, componentes de potencia
- Dirección: Rep. de Uruguay 14, CDMX
- Web: compelelectronica.mx

### Compra Internacional

**Mouser Electronics** - ICs especializados, componentes de precisión
- Envío a México: 5-7 días
- Mínimo sin costo envío: $1,000 MXN
- Web: mouser.mx

**LCSC / JLCPCB** - Componentes SMD, PCBs
- Envío a México: 10-15 días
- Económico para cantidades
- Web: lcsc.com

**AliExpress** - Módulos, gabinetes, controles
- Envío a México: 15-30 días
- Verificar vendedores con buenas calificaciones

---

## ⚠️ NOTAS IMPORTANTES

### Reconciliación esquemático ↔ BOM (rev. 3.0)

El esquemático (`amplificador_clase.kicad_sch`) y el PCB (`amplificador_clase.kicad_pcb`)
implementan exactamente la arquitectura de este BOM: **TPA3116D2 (U1) + PGA2311 (U2) +
THAT1200 (U3) + ATmega328P (U4) + LM2596 (U5) + LM317/LM337 (U6/U7) + LM393 (U8) +
CD4052 (U9) + Bluetooth CSR8645 (U10)**. Aclaraciones:

- **U11 (79L05):** añadido para generar el rail **-5 V** que requiere la sección analógica
  del PGA2311 (VA-) y el CD4052 (VEE). Se deriva de -15 V (LM337). No estaba en el BOM
  original; es imprescindible para el control de volumen digital.
- **Rails de alimentación:** +24 V (entrada) → LM2596 (+5 V digital), LM317 (+15 V) y
  LM337 (-15 V) para THAT1200, 79L05 (-5 V). El PGA2311 usa +5 V / -5 V; el TPA3116D2
  usa PVCC = +24 V.
- **U8 (LM393):** comparador térmico. Compara el divisor del termistor NTC (TH1/R2) contra
  una referencia (R3/R4) y genera `FAN_ON` para el ventilador; el ATmega también lee el NTC
  por ADC.
- **Selección de fuente:** en lugar de un switch mecánico de 3 posiciones, la selección
  XLR/RCA/Bluetooth se hace con el **CD4052 (U9)** controlado por el ATmega y el encoder.
- **Referencias de resistencias/condensadores:** el esquemático usa designadores concretos
  (R1–R14, C1–C22, etc.); las cantidades de las tablas de pasivos siguen siendo válidas como
  lista de compra.
- **U5 (LM2596) etapa completa:** el chip pelado (LM2596S-5.0, TO-263-5) requiere componentes
  externos que antes faltaban en el esquemático: L5 (inductor 33µH) y D5 (Schottky 1N5822,
  rueda libre) entre el pin OUT y el rail +5V, más C22 (100µF, entrada) y C21 (100µF, salida).
  D5 es un componente distinto de D3/D4 (fuente toroidal opcional, ver más abajo) aunque
  comparte part number 1N5822 con D1.
- **R14:** pull-up 10kΩ en `FAN_ON` (salida open-collector de U8/LM393); sin esta resistencia
  el nivel del net queda indefinido.
- **Driver de ventilador (R15/Q2/D6/J6):** `FAN_ON` es solo el nivel lógico del comparador;
  el LM393 no puede entregar la corriente de un ventilador real. R15 (100Ω) + Q2 (MOSFET
  N-Ch AO3400A) forman un interruptor de bajo lado que conmuta el retorno del ventilador a
  GND; D6 (1N5822) absorbe el pico inductivo al apagar. El ventilador se alimenta de **+5V**
  (ventilador pequeño 40/50mm, ~100-200mA — ese rail ya existe y le sobra margen; no se usó
  PVCC/+24V para evitar un ventilador de mayor voltaje/tamaño). El pin `FAN_ON` del ATmega
  (PD4) solo **sensa** el estado; el LM393 enciende/apaga el ventilador de forma autónoma
  por hardware.

### Elementos opcionales / de chasis (no en el esquemático principal)

- **T1 + D3/D4 (1N4007):** fuente toroidal ±15 V alternativa; el esquemático toma el rail
  negativo no regulado por la bornera `J_ACN`. Poblar sólo si se usa esa fuente.
- **RV3/RV4 (bass/treble), SW1, SW2, J9 (USB), antena BT:** elementos de panel/chasis o de
  una futura placa de control; no forman parte del esquemático eléctrico de esta revisión.

### Componentes Críticos (No Sustituir)

1. **TPA3116D2** - El corazón del amplificador
2. **Inductores 10µH** - Deben ser rated para 5A mínimo
3. **Capacitores filtro LC (0.68µF)** - Film polipropileno obligatorio
4. **PGA2311** - Para calidad de audio digital

### Alternativas Económicas

Si el presupuesto es limitado, puedes:
- Omitir PGA2311 → Usar potenciómetros analógicos (-$500)
- Omitir THAT1200 → Solo entrada RCA/BT (-$300)
- Omitir display OLED → Solo LEDs (-$180)
- Gabinete MDF en lugar de aluminio (-$400)
- **Costo reducido:** ~$4,500-5,500 MXN

### Componentes que Puedes Reutilizar

- Fuente de alimentación de laptop 24V
- Gabinete de equipo viejo
- Conectores RCA de cables viejos
- Ventilador de PC

---

## 📞 CONTACTO PROVEEDORES CDMX

### Zona Centro (Rep. de Uruguay)
- Compel: Uruguay 14
- Electrónica GR: Uruguay 84
- Casa Loza: Rep. Uruguay 82

### Zona Pino Suárez
- Steren: Múltiples ubicaciones
- SASA: Pino Suárez 28

### Online con Entrega CDMX
- Mercado Libre: Entrega mismo día
- Amazon MX: 1-2 días Prime

---

## 🔧 HERRAMIENTAS NECESARIAS

| Herramienta | Necesaria | Precio Aprox (MXN) |
|-------------|-----------|-------------------|
| Soldador 60W con punta fina | ✓ | $250-400 |
| Estaño 60/40 flux core | ✓ | $80-120 |
| Multímetro digital | ✓ | $200-350 |
| Juego destornilladores | ✓ | $150-250 |
| Pinzas (punta fina, corte) | ✓ | $100-180 |
| Desoldador / Malla | ✓ | $50-100 |
| Estación aire caliente | Opcional | $800-1500 |
| Osciloscopio | Opcional | $2000+ |

---

**Última actualización:** Noviembre 2025  
**Precios aproximados en pesos mexicanos (MXN)**  
**Los precios pueden variar según disponibilidad y tipo de cambio**