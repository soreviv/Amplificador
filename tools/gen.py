#!/usr/bin/env python3
"""Generate a valid KiCad 9 project (schematic + PCB + libs) for the
Amplificador Clase-D (BOM architecture: ATmega328P + CSR8645 BT + PGA2311 +
THAT1200 + LM2596 + LM317/337). Symbols pulled from installed KiCad libs;
custom ICs authored into a project symbol library. Connectivity via global
labels placed at exact pin connection points (validated transform)."""
import os, re, uuid
from klib import load_flat

OUT = os.environ.get("AMP_REPO",
                     os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROOT_UUID = "a11b0000-0000-4000-8000-000000000001"

def U(seed):
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, "amplificador-" + seed))

# ---------------------------------------------------------------- custom syms
def build_ic_symbol(name, ref, pins, box_w=25.4):
    """pins: list of (number, name, side) side in L/R/T/B.
    Returns (kicad_sym symbol block string, {number:(lx,ly)})."""
    L = [p for p in pins if p[2] == "L"]
    R = [p for p in pins if p[2] == "R"]
    B = [p for p in pins if p[2] == "B"]
    T = [p for p in pins if p[2] == "T"]
    pitch = 2.54
    n_side = max(len(L), len(R), 1)
    half_h = ((n_side - 1) * pitch) / 2 + 5.08
    half_w = box_w / 2
    coords = {}
    body = []
    def pin_txt(num, nm, x, y, ang, ptype="passive"):
        return (f'      (pin {ptype} line (at {x:g} {y:g} {ang}) (length 3.81)\n'
                f'        (name "{nm}" (effects (font (size 1.27 1.27))))\n'
                f'        (number "{num}" (effects (font (size 1.27 1.27)))))')
    pins_txt = []
    # left pins: connection point on far left, pin points right(0)? For a pin on
    # left side of a box, orientation 0 (points right toward body); connection
    # point (at) is the left tip.
    for i, (num, nm, _) in enumerate(L):
        y = half_h - 5.08 - i * pitch
        x = -(half_w + 3.81)
        coords[num] = (x, y)
        pins_txt.append(pin_txt(num, nm, x, y, 0))
    for i, (num, nm, _) in enumerate(R):
        y = half_h - 5.08 - i * pitch
        x = (half_w + 3.81)
        coords[num] = (x, y)
        pins_txt.append(pin_txt(num, nm, x, y, 180))
    for i, (num, nm, _) in enumerate(B):
        x = -(len(B)-1)*pitch/2 + i*pitch
        y = -(half_h + 3.81)
        coords[num] = (x, y)
        pins_txt.append(pin_txt(num, nm, x, y, 90))
    for i, (num, nm, _) in enumerate(T):
        x = -(len(T)-1)*pitch/2 + i*pitch
        y = (half_h + 3.81)
        coords[num] = (x, y)
        pins_txt.append(pin_txt(num, nm, x, y, 270))
    rect = (f'    (rectangle (start {-half_w:g} {half_h:g}) (end {half_w:g} {-half_h:g})\n'
            f'      (stroke (width 0.254) (type default)) (fill (type background)))')
    block = f'''  (symbol "amplificador_clase:{name}"
    (pin_names (offset 1.016))
    (exclude_from_sim no) (in_bom yes) (on_board yes)
    (property "Reference" "{ref}" (at {-half_w:g} {half_h+2.54:g} 0)
      (effects (font (size 1.27 1.27)) (justify left)))
    (property "Value" "{name}" (at {-half_w:g} {-half_h-2.54:g} 0)
      (effects (font (size 1.27 1.27)) (justify left)))
    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (symbol "{name}_0_1"
{rect})
    (symbol "{name}_1_1"
{chr(10).join(pins_txt)})
  )'''
    return block, coords

CUSTOM = {}   # name -> (block, coords)

def add_custom(name, ref, pins, box_w=25.4):
    CUSTOM[name] = build_ic_symbol(name, ref, pins, box_w)

add_custom("TPA3116D2", "U", [
    ("1","MODSEL","L"),("2","SDZ","L"),("3","FAULTZ","L"),("4","RINP","L"),
    ("5","RINN","L"),("6","PLIMIT","L"),("7","GVDD","L"),("8","GAIN/SLV","L"),
    ("10","LINP","L"),("11","LINN","L"),("12","MUTE","L"),("13","AM2","L"),
    ("14","AM1","L"),("15","AM0","L"),("16","SYNC","L"),
    ("17","AVCC","R"),("18","PVCC","R"),("19","PVCC","R"),("31","PVCC","R"),
    ("32","PVCC","R"),("20","BSNL","R"),("21","OUTNL","R"),("23","OUTPL","R"),
    ("24","BSPL","R"),("26","BSNR","R"),("27","OUTNR","R"),("29","OUTPR","R"),
    ("30","BSPR","R"),
    ("9","GND","B"),("22","GND","B"),("25","GND","B"),("28","GND","B"),
    ("33","PAD","B"),
], box_w=33.02)

add_custom("PGA2311", "U", [
    ("1","ZCEN","L"),("2","~{CS}","L"),("3","SDI","L"),("6","SCLK","L"),
    ("7","SDO","L"),("8","~{MUTE}","L"),("9","VINR","L"),("16","VINL","L"),
    ("11","VOUTR","R"),("14","VOUTL","R"),("4","VD+","R"),("12","VA+","R"),
    ("13","VA-","R"),("5","DGND","R"),("10","AGNDR","R"),("15","AGNDL","R"),
], box_w=25.4)

add_custom("THAT1200", "U", [
    ("2","IN-","L"),("3","IN+","L"),("1","REF","L"),("5","CM_IN","L"),
    ("6","VOUT","R"),("8","CM_OUT","R"),("7","VCC","R"),("4","VEE","R"),
], box_w=20.32)

add_custom("CSR8645_Module", "U", [
    ("1","VCC","L"),("2","GND","L"),("6","STATUS","L"),
    ("3","AOUT_L","R"),("4","AOUT_R","R"),("5","AGND","R"),
], box_w=20.32)

add_custom("SSD1306_I2C", "OLED", [
    ("1","GND","L"),("2","VCC","L"),("3","SCL","L"),("4","SDA","L"),
], box_w=17.78)

add_custom("LM393", "U", [
    ("2","IN1-","L"),("3","IN1+","L"),("6","IN2-","L"),("5","IN2+","L"),
    ("1","OUT1","R"),("7","OUT2","R"),("8","V+","R"),("4","V-","R"),
], box_w=20.32)

# ---------------------------------------------------------------- std symbols
STD_FILES = {
 "Device": "Device.kicad_sym",
 "power": "power.kicad_sym",
 "Connector": "Connector.kicad_sym",
 "Connector_Audio": "Connector_Audio.kicad_sym",
 "Diode": "Diode.kicad_sym",
 "Comparator": "Comparator.kicad_sym",
 "Analog_Switch": "Analog_Switch.kicad_sym",
 "Regulator_Linear": "Regulator_Linear.kicad_sym",
 "Regulator_Switching": "Regulator_Switching.kicad_sym",
 "Transistor_FET": "Transistor_FET.kicad_sym",
 "MCU_Microchip_ATmega": "MCU_Microchip_ATmega.kicad_sym",
}

_std_cache = {}
def std_symbol(lib_nick, part):
    key = (lib_nick, part)
    if key not in _std_cache:
        block, pins = load_flat(STD_FILES[lib_nick], lib_nick, part)
        coords = {}
        for p in pins:
            if p["unit"] in (0, 1) and p["number"] not in coords:
                coords[p["number"]] = (p["x"], p["y"])
        _std_cache[key] = (block, coords)
    return _std_cache[key]

def get_symbol(lib_id):
    lib, part = lib_id.split(":", 1)
    if lib == "amplificador_clase":
        return CUSTOM[part]
    return std_symbol(lib, part)

# ---------------------------------------------------------------- components
# Each: (ref, lib_id, value, footprint, (x,y), {pin: net})
COMPONENTS = []
def C(ref, lib_id, value, footprint, at, nets, nc=None, dnp=False):
    COMPONENTS.append(dict(ref=ref, lib_id=lib_id, value=value, fp=footprint,
                           at=at, nets=nets, nc=nc or [], dnp=dnp))

# ---- Power input & protection ----
C("J8","Connector:Barrel_Jack","DC_24V_5A","Connector_BarrelJack:BarrelJack_Horizontal",
  (30,30), {"1":"+24V_RAW","2":"GND"})
C("F1","Device:Fuse","5A","Fuse:Fuseholder_Clip-5x20mm_Littelfuse_521_Lateral_P17.00x5.00mm_D1.30mm_Horizontal",
  (55,25), {"1":"+24V_RAW","2":"+24V_FUSED"})
C("D1","Diode:1N5822","1N5822","Diode_SMD:D_SMB_Handsoldering",
  (80,25), {"2":"+24V_FUSED","1":"+24V"})
C("D2","Device:D_TVS","P6KE30A","Diode_SMD:D_SMB_Handsoldering",
  (105,30), {"1":"+24V","2":"GND"})
C("FB1","Device:FerriteBead","600R@100MHz","Inductor_SMD:L_0805_2012Metric",
  (130,25), {"1":"+24V","2":"PVCC"})
C("C1","Device:C_Polarized","2200uF/35V","Capacitor_THT:CP_Radial_D16.0mm_P7.50mm",
  (105,55), {"1":"+24V","2":"GND"})

# ---- Regulators ----
C("U5","Regulator_Switching:LM2596S-5","LM2596S-5.0","Package_TO_SOT_SMD:TO-263-5_TabPin3",
  (200,40), {"1":"+24V","2":"SW5V","3":"GND","4":"+5V","5":"GND"})
C("C22","Device:C_Polarized","100uF/35V","Capacitor_THT:CP_Radial_D8.0mm_P3.50mm",
  (195,55), {"1":"+24V","2":"GND"})
C("D5","Diode:1N5822","1N5822","Diode_SMD:D_SMB_Handsoldering",
  (215,40), {"1":"SW5V","2":"GND"})
C("L5","Device:L","33uH","Inductor_SMD:L_Bourns_SRR1260",
  (230,55), {"1":"SW5V","2":"+5V"})
C("C21","Device:C_Polarized","100uF/25V","Capacitor_THT:CP_Radial_D6.3mm_P2.50mm",
  (245,55), {"1":"+5V","2":"GND"})
C("U6","Regulator_Linear:LM317_TO-220","LM317T","Package_TO_SOT_THT:TO-220-3_Vertical",
  (200,90), {"3":"+24V","2":"+15V","1":"ADJ15"})
C("R10","Device:R","240","Resistor_SMD:R_0805_2012Metric",
  (215,95), {"1":"+15V","2":"ADJ15"})
C("R11","Device:R","2.7k","Resistor_SMD:R_0805_2012Metric",
  (215,110), {"1":"ADJ15","2":"GND"})
C("U7","Regulator_Linear:LM337_TO220","LM337T","Package_TO_SOT_THT:TO-220-3_Vertical",
  (260,90), {"2":"-VUNREG","3":"-15V","1":"ADJ-15"})
C("R12","Device:R","240","Resistor_SMD:R_0805_2012Metric",
  (275,95), {"1":"-15V","2":"ADJ-15"})
C("R13","Device:R","2.7k","Resistor_SMD:R_0805_2012Metric",
  (275,110), {"1":"ADJ-15","2":"GND"})
C("U11","Regulator_Linear:LM79L05_TO92","79L05","Package_TO_SOT_THT:TO-92_Inline_Wide",
  (320,95), {"2":"-15V","3":"-5V","1":"GND"})
C("J_ACN","Connector:Screw_Terminal_01x02","AC_-V_IN","TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
  (235,130), {"1":"-VUNREG","2":"GND"})

# ---- Balanced input (XLR -> THAT1200) ----
C("J1","Connector_Audio:XLR3","XLR_IN","Connector_Audio:Jack_XLR_Neutrik_NC3FAH1-0_Horizontal",
  (30,180), {"1":"GND","2":"XLR_HOT","3":"XLR_COLD"})
C("U3","amplificador_clase:THAT1200","THAT1200","Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
  (90,180), {"3":"XLR_HOT","2":"XLR_COLD","1":"GND","5":"GND","4":"-15V",
             "7":"+15V","6":"BAL_L","8":"GND"})

# ---- RCA line input ----
C("J2","Connector:Conn_01x03_Pin","RCA_L_R","Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
  (30,230), {"1":"RCA_L","2":"GND","3":"RCA_R"})

# ---- Bluetooth module ----
C("U10","amplificador_clase:CSR8645_Module","CSR8645","Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical",
  (30,270), {"1":"+5V","2":"GND","6":"BT_STATUS","3":"BT_L","4":"BT_R","5":"GND"})

# ---- Input selector (CD4052 dual 4:1 mux; use 2 of 4 inputs per channel) ----
# X = common; X0..X3 channel inputs; Y = common; Y0..Y3
C("U9","Analog_Switch:CD4052B","CD4052B","Package_SO:SOIC-16_3.9x9.9mm_P1.27mm",
  (150,240), {
    "16":"+5V","8":"GND","7":"-5V","6":"GND",     # VDD, VSS, VEE, INH
    "10":"MUX_A","9":"MUX_B",                       # select A,B
    "13":"SEL_L","12":"BAL_L","14":"RCA_L","15":"BT_L",  # X(com),X0,X1,X2
    "3":"SEL_R","1":"BAL_L","5":"RCA_R","2":"BT_R",      # Y(com),Y0,Y1,Y2
  }, nc=["11","4"])  # X3,Y3 unused

# ---- Digital volume (PGA2311) ----
C("U2","amplificador_clase:PGA2311","PGA2311","Package_SO:SOIC-16_3.9x9.9mm_P1.27mm",
  (240,240), {
    "1":"GND","2":"CS_PGA","3":"SPI_MOSI","6":"SPI_SCK","7":"SPI_MISO",
    "8":"MUTE_N","9":"SEL_R","16":"SEL_L","11":"VOL_R","14":"VOL_L",
    "4":"+5V","12":"+5V","13":"-5V","5":"GND","10":"GND","15":"GND",
  })

# ---- Class-D power amp (TPA3116D2) ----
C("U1","amplificador_clase:TPA3116D2","TPA3116D2DAP","Package_SO:HTSSOP-32-1EP_6.1x11mm_P0.65mm_EP5.2x11mm_Mask4.11x4.36mm_ThermalVias",
  (360,150), {
    "1":"GND","2":"AMP_EN","3":"FAULTZ","6":"GVDD","7":"GVDD","8":"GAINSLV",
    "10":"VOL_L","11":"GND","12":"MUTE_N","16":"GND",
    "4":"VOL_R","5":"GND",
    "17":"PVCC","18":"PVCC","19":"PVCC","31":"PVCC","32":"PVCC",
    "9":"GND","22":"GND","25":"GND","28":"GND","33":"GND",
    "13":"GND","14":"GND","15":"GND",
    "21":"OUTNL","23":"OUTPL","27":"OUTNR","29":"OUTPR",
    "20":"BSNL","24":"BSPL","26":"BSNR","30":"BSPR",
  })
# Bootstrap caps
C("C10","Device:C","220nF","Capacitor_SMD:C_0603_1608Metric",(420,120),{"1":"BSPL","2":"OUTPL"})
C("C11","Device:C","220nF","Capacitor_SMD:C_0603_1608Metric",(420,135),{"1":"BSNL","2":"OUTNL"})
C("C12","Device:C","220nF","Capacitor_SMD:C_0603_1608Metric",(420,150),{"1":"BSPR","2":"OUTPR"})
C("C13","Device:C","220nF","Capacitor_SMD:C_0603_1608Metric",(420,165),{"1":"BSNR","2":"OUTNR"})
# Gain-set + shutdown pull network
C("R7","Device:R","20k","Resistor_SMD:R_0805_2012Metric",(335,110),{"1":"GVDD","2":"GAINSLV"})
C("R8","Device:R","20k","Resistor_SMD:R_0805_2012Metric",(335,125),{"1":"GAINSLV","2":"GND"})
# PVCC decoupling
C("C2","Device:C_Polarized","100uF/35V","Capacitor_THT:CP_Radial_D8.0mm_P3.50mm",(330,220),{"1":"PVCC","2":"GND"})
C("C3","Device:C","100nF","Capacitor_SMD:C_0603_1608Metric",(350,220),{"1":"PVCC","2":"GND"})

# ---- LC output filters ----
C("L1","Device:L","10uH","Inductor_SMD:L_Bourns-SRN8040_8x8.15mm",(470,120),{"1":"OUTPL","2":"SPK_L+"})
C("C6","Device:C","680nF","Capacitor_SMD:C_1210_3225Metric",(490,120),{"1":"SPK_L+","2":"GND"})
C("L2","Device:L","10uH","Inductor_SMD:L_Bourns-SRN8040_8x8.15mm",(470,135),{"1":"OUTNL","2":"SPK_L-"})
C("C7","Device:C","680nF","Capacitor_SMD:C_1210_3225Metric",(490,135),{"1":"SPK_L-","2":"GND"})
C("L3","Device:L","10uH","Inductor_SMD:L_Bourns-SRN8040_8x8.15mm",(470,150),{"1":"OUTPR","2":"SPK_R+"})
C("C8","Device:C","680nF","Capacitor_SMD:C_1210_3225Metric",(490,150),{"1":"SPK_R+","2":"GND"})
C("L4","Device:L","10uH","Inductor_SMD:L_Bourns-SRN8040_8x8.15mm",(470,165),{"1":"OUTNR","2":"SPK_R-"})
C("C9","Device:C","680nF","Capacitor_SMD:C_1210_3225Metric",(490,165),{"1":"SPK_R-","2":"GND"})
C("J4","Connector:Screw_Terminal_01x02","SPK_L","TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
  (530,125),{"1":"SPK_L+","2":"SPK_L-"})
C("J5","Connector:Screw_Terminal_01x02","SPK_R","TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
  (530,160),{"1":"SPK_R+","2":"SPK_R-"})

# ---- MCU (ATmega328P) ----
C("U4","MCU_Microchip_ATmega:ATmega328P-A","ATmega328P-AU","Package_QFP:TQFP-32_7x7mm_P0.8mm",
  (150,120), {
    "4":"+5V","6":"+5V","18":"+5V","20":"+5V",
    "3":"GND","5":"GND","21":"GND",
    "7":"XTAL1","8":"XTAL2","29":"RESET_N",
    "15":"SPI_MOSI","16":"SPI_MISO","17":"SPI_SCK","14":"CS_PGA",
    "27":"I2C_SDA","28":"I2C_SCL",
    "12":"MUX_A","13":"MUX_B","30":"MUTE_N","31":"ENC_A","32":"ENC_B",
    "9":"ENC_SW","10":"LED_PWR","11":"LED_CLIP",
    "23":"NTC_SENSE","24":"BT_STATUS","25":"FAULTZ","1":"AMP_EN","2":"FAN_ON",
  }, nc=["19","22","26"])
C("Y1","Device:Crystal","16MHz","Crystal:Crystal_HC49-U_Vertical",(110,90),{"1":"XTAL1","2":"XTAL2"})
C("C14","Device:C","22pF","Capacitor_SMD:C_0603_1608Metric",(95,85),{"1":"XTAL1","2":"GND"})
C("C15","Device:C","22pF","Capacitor_SMD:C_0603_1608Metric",(95,100),{"1":"XTAL2","2":"GND"})
C("R1","Device:R","10k","Resistor_SMD:R_0805_2012Metric",(120,60),{"1":"+5V","2":"RESET_N"})
C("C16","Device:C","100nF","Capacitor_SMD:C_0603_1608Metric",(190,60),{"1":"+5V","2":"GND"})

# ---- User interface ----
C("OLED1","amplificador_clase:SSD1306_I2C","SSD1306","Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical",
  (30,110), {"1":"GND","2":"+5V","3":"I2C_SCL","4":"I2C_SDA"})
C("ENC1","Device:RotaryEncoder_Switch","EC11","Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm",
  (30,150), {"A":"ENC_A","B":"ENC_B","C":"GND","S1":"ENC_SW","S2":"GND"})
# DNP: economy alternative to U2/PGA2311 (see BOM.md). Not populated together
# with the PGA2311 path, so it must not share nets with VOL_*/SEL_* (those are
# the PGA2311's own output/input and bridging them would feed its output back
# into its input).
C("RV1","Device:R_Potentiometer_Dual","10k_LOG_DNP","Potentiometer_THT:Potentiometer_Alps_RK163_Dual_Horizontal",
  (400,270), {"1":"RV1_L_A","2":"RV1_L_W","3":"GND","4":"RV1_R_A","5":"RV1_R_W","6":"GND"},
  dnp=True)
C("LED1","Device:LED","PWR_GRN","LED_SMD:LED_0805_2012Metric",(360,290),{"2":"LED_PWR","1":"LED_A1"})
C("R5","Device:R","1k","Resistor_SMD:R_0805_2012Metric",(375,290),{"1":"LED_A1","2":"GND"})
C("LED2","Device:LED","CLIP_RED","LED_SMD:LED_0805_2012Metric",(360,305),{"2":"LED_CLIP","1":"LED_A2"})
C("R6","Device:R","1k","Resistor_SMD:R_0805_2012Metric",(375,305),{"1":"LED_A2","2":"GND"})

# ---- Thermal sensing (NTC read by MCU ADC + LM393 fan comparator) ----
C("TH1","Device:Thermistor","NTC_10k","Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal",(60,60),{"1":"+5V","2":"NTC_SENSE"})
C("R2","Device:R","10k","Resistor_SMD:R_0805_2012Metric",(80,60),{"1":"NTC_SENSE","2":"GND"})
C("R3","Device:R","10k","Resistor_SMD:R_0805_2012Metric",(60,80),{"1":"+5V","2":"TREF"})
C("R4","Device:R","4.7k","Resistor_SMD:R_0805_2012Metric",(80,80),{"1":"TREF","2":"GND"})
C("U8","amplificador_clase:LM393","LM393","Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
  (110,300), {"3":"NTC_SENSE","2":"TREF","1":"FAN_ON","8":"+5V","4":"GND",
              "5":"GND","6":"GND"}, nc=["7"])
# Pull-up for LM393 open-collector output (U8 pin1 can only pull low); the
# ATmega pin on this net must be configured as input only (senses fan status,
# never drives it -- the comparator switches the fan autonomously in hardware).
C("R14","Device:R","10k","Resistor_SMD:R_0805_2012Metric",(125,300),{"1":"+5V","2":"FAN_ON"})

# Fan power driver: FAN_ON (logic level) -> gate resistor -> low-side N-MOSFET
# switching the fan return to GND. Fan+ runs off +5V (small 5V fan; that rail
# already exists and easily covers a ~100-200mA 40/50mm fan); D6 clamps the
# motor's inductive turn-off kick.
C("R15","Device:R","100","Resistor_SMD:R_0805_2012Metric",(140,300),{"1":"FAN_ON","2":"FAN_GATE"})
C("Q2","Transistor_FET:AO3400A","AO3400A","Package_TO_SOT_SMD:SOT-23",
  (155,300), {"1":"FAN_GATE","2":"GND","3":"FAN_SW"})
C("D6","Diode:1N5822","1N5822","Diode_SMD:D_SMB_Handsoldering",
  (155,285), {"1":"+5V","2":"FAN_SW"})
C("J6","Connector:Screw_Terminal_01x02","FAN_5V","TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
  (170,300), {"1":"+5V","2":"FAN_SW"})

# Decoupling for analog ICs
C("C17","Device:C","100nF","Capacitor_SMD:C_0603_1608Metric",(120,180),{"1":"+15V","2":"GND"})
C("C18","Device:C","100nF","Capacitor_SMD:C_0603_1608Metric",(120,195),{"1":"-15V","2":"GND"})
C("C19","Device:C","100nF","Capacitor_SMD:C_0603_1608Metric",(275,240),{"1":"+5V","2":"GND"})
C("C20","Device:C","100nF","Capacitor_SMD:C_0603_1608Metric",(275,255),{"1":"-5V","2":"GND"})

# Power flags (declare externally-driven supplies)
PWR_NETS = ["+24V","+5V","GND","-VUNREG"]

# ---------------------------------------------------------------- emit sch
def sch_transform(px, py, lx, ly):
    return (px + lx, py - ly)

def snap(v):
    return round(v / 1.27) * 1.27

def emit_symbol_instance(comp):
    block, coords = get_symbol(comp["lib_id"])
    px, py = snap(comp["at"][0]), snap(comp["at"][1])
    su = U("sym-" + comp["ref"])
    lines = []
    lines.append("  (symbol")
    lines.append(f'    (lib_id "{comp["lib_id"]}")')
    lines.append(f"    (at {px:g} {py:g} 0)")
    lines.append("    (unit 1)")
    dnp_txt = "yes" if comp.get("dnp") else "no"
    lines.append(f"    (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp {dnp_txt})")
    lines.append(f'    (uuid "{su}")')
    lines.append(f'    (property "Reference" "{comp["ref"]}" (at {px:g} {py-1.27:g} 0) '
                 f'(effects (font (size 1.27 1.27)) (justify left)))')
    lines.append(f'    (property "Value" "{comp["value"]}" (at {px:g} {py+1.27:g} 0) '
                 f'(effects (font (size 1.27 1.27)) (justify left)))')
    lines.append(f'    (property "Footprint" "{comp["fp"]}" (at {px:g} {py:g} 0) '
                 f'(effects (font (size 1.27 1.27)) (hide yes)))')
    lines.append(f'    (instances (project "amplificador_clase" '
                 f'(path "/{ROOT_UUID}" (reference "{comp["ref"]}") (unit 1))))')
    lines.append("  )")
    # labels for nets
    labels = []
    for pin, net in comp["nets"].items():
        if pin not in coords:
            raise KeyError(f'{comp["ref"]} pin {pin} not in symbol {comp["lib_id"]} '
                           f'(have {sorted(coords)})')
        lx, ly = coords[pin]
        sx, sy = sch_transform(px, py, lx, ly)
        lu = U(f'lbl-{comp["ref"]}-{pin}')
        labels.append(
            f'  (global_label "{net}" (shape bidirectional) (at {sx:g} {sy:g} 0)\n'
            f'    (effects (font (size 1.27 1.27)) (justify left))\n'
            f'    (uuid "{lu}"))')
    for pin in comp["nc"]:
        lx, ly = coords[pin]
        sx, sy = sch_transform(px, py, lx, ly)
        nu = U("nc-" + comp["ref"] + "-" + pin)
        labels.append(f'  (no_connect (at {sx:g} {sy:g}) (uuid "{nu}"))')
    return "\n".join(lines), "\n".join(labels)

def emit_pwr_flags():
    out = []
    block, coords = std_symbol("power", "PWR_FLAG")
    px0, py0 = 40, 340
    for i, net in enumerate(PWR_NETS):
        px = snap(px0 + i * 25)
        py = snap(py0)
        su = U("pwr-" + net)
        lx, ly = coords["1"]
        sx, sy = sch_transform(px, py, lx, ly)
        out.append(f'''  (symbol
    (lib_id "power:PWR_FLAG")
    (at {px:g} {py:g} 0)
    (unit 1)
    (exclude_from_sim yes) (in_bom no) (on_board yes) (dnp no)
    (uuid "{su}")
    (property "Reference" "#FLG{i}" (at {px:g} {py-3:g} 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Value" "PWR_FLAG" (at {px:g} {py-5:g} 0) (effects (font (size 1.27 1.27))))
    (instances (project "amplificador_clase" (path "/{ROOT_UUID}" (reference "#FLG{i}") (unit 1))))
  )
  (global_label "{net}" (shape bidirectional) (at {sx:g} {sy:g} 0)
    (effects (font (size 1.27 1.27)) (justify left)) (uuid "{U("pwrlbl-"+net)}"))''')
    return "\n".join(out)

def build_lib_symbols():
    used = {}
    for comp in COMPONENTS:
        used[comp["lib_id"]] = True
    used["power:PWR_FLAG"] = True
    blocks = []
    for lib_id in sorted(used):
        block, _ = get_symbol(lib_id)
        blocks.append(block.rstrip())
    return "\n".join(blocks)

def build_sch():
    sym_blocks = []
    lbl_blocks = []
    for comp in COMPONENTS:
        s, l = emit_symbol_instance(comp)
        sym_blocks.append(s)
        if l:
            lbl_blocks.append(l)
    sch = f'''(kicad_sch
  (version 20250114)
  (generator "eeschema")
  (generator_version "9.0")
  (uuid "{ROOT_UUID}")
  (paper "A2")
  (title_block
    (title "Amplificador Clase-D Profesional")
    (rev "3.0")
    (company "soreviv")
    (comment 1 "TPA3116D2 + ATmega328P + CSR8645 BT + PGA2311 + THAT1200")
  )
  (lib_symbols
{build_lib_symbols()}
  )
{chr(10).join(sym_blocks)}
{chr(10).join(lbl_blocks)}
{emit_pwr_flags()}
  (sheet_instances
    (path "/" (page "1"))
  )
)
'''
    return sch

if __name__ == "__main__":
    sch = build_sch()
    open(os.path.join(OUT, "amplificador_clase.kicad_sch"), "w").write(sch)
    # write project symbol library
    libtxt = ('(kicad_symbol_lib\n  (version 20241209)\n  (generator "amplificador_gen")\n'
              '  (generator_version "9.0")\n')
    for name in CUSTOM:
        block, _ = CUSTOM[name]
        block = block.replace(f'(symbol "amplificador_clase:{name}"',
                              f'(symbol "{name}"', 1)
        libtxt += block + "\n"
    libtxt += ")\n"
    open(os.path.join(OUT, "libraries", "amplificador_clase.kicad_sym"), "w").write(libtxt)
    print("schematic + symbol lib written. components:", len(COMPONENTS))
