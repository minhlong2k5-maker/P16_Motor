"""Template sheet 02_Power (P16 Rev3) - topo nhu loadcellcontrol/01_Power (K12/K13) + load switch 5V_ENC.
Symbol lib P16_Rev3.SchLib; toa do dau chan lay tu reports/pins/*.json (lib_get_pin_list).
Usage: python gen_template_03_power.py [out.json]"""
import json, sys
SP = json.load(open('build_spec.json', encoding='utf-8'))
LIB = r"E:\claude_altium\projects\P16_Motor\design\P16_Rev3.SchLib"
comp = {c['designator']: c for c in SP['components'] if c['sheet'] == '02_Power'}

# dau chan (diem noi dien) tuong doi goc symbol, rot 0
END = {'KF301-2P': {1: (750, 600), 2: (750, 500)}, 'MF-MSMF250/16X-2': {1: (-300, 0), 2: (300, 0)},
       'Diode_Schottky': {2: (-130, 0), 1: (170, 0)}, 'TVS_Uni': {1: (-100, 0), 2: (100, 0)},
       'CP_Alu': {1: (-190, 20), 2: (310, 20)}, 'C_0805': {1: (200, 0), 2: (0, 0)},
       'XL1509': {1: (750, 500), 2: (2300, 400), 3: (2300, 500), 4: (750, 150)},
       'L_Power': {1: (-700, -100), 2: (100, -100)}, 'AMS1117-3.3': {3: (-300, 200)},
       'AO3401A': {2: (50, 300)}, 'S8050_SOT23': {1: (-400, 0)}, 'R_0805': {1: (0, 0), 2: (200, 0)},
       'LED_0805': {2: (-150, 200), 1: (350, 200)}, 'TestPoint': {1: (0, 0)}}
def rot(p, r):
    x, y = p
    return {0: (x, y), 90: (-y, x), 180: (-x, -y), 270: (y, -x)}[r]
def sym_of(ref):
    c = comp[ref]; fp = c['footprint']; v = c['value']
    if ref.startswith('TP'): return 'TestPoint'
    if ref.startswith('R'): return 'R_0805'
    if ref == 'D203': return 'LED_0805'
    if ref.startswith('D'): return 'TVS_Uni' if 'TVS' in v else 'Diode_Schottky'
    if ref.startswith('C'): return 'C_0805' if fp == 'C_0805' else 'CP_Alu'
    return {'J201': 'DC_JACK_DC005', 'F201': 'MF-MSMF250/16X-2', 'U201': 'XL1509', 'U202': 'AMS1117-3.3',
            'L201': 'L_Power', 'Q201': 'AO3401A', 'Q202': 'S8050_SOT23'}[ref]

def short(ref):
    v = comp[ref]['value']; t = v.split()
    if ref[0] == 'C': return f"{t[0]}/{t[1]}" if t[1].endswith('V') else t[0]
    if ref[0] == 'R': return t[0]
    if ref == 'D203': return 'LED RED'
    if ref[0] == 'D': return t[1] if t[0] == 'TVS' else t[0]
    return {'J201': 'DC 12V IN', 'F201': 'PTC 2.5A', 'L201': '68uH', 'Q201': 'AO3401A', 'Q202': 'S8050'}.get(ref, v)
parts, wires, ports, labels = [], [], [], []
DY = 0   # ha khoi B, C de dong khung khong chong nhau
def _y(p): return [p[0], p[1] + DY] if isinstance(p, list) else p
def P(ref, r, pin, ex, ey):
    """Dat ref xoay r sao cho dau chan `pin` nam dung (ex, ey)."""
    ey += DY
    s = sym_of(ref); dx, dy = rot(END[s][pin], r)
    parts.append({"designator": ref, "lib_reference": s, "library_path": LIB, "x": ex - dx, "y": ey - dy,
                  "rotation": r, "value": short(ref), "footprint": comp[ref]['footprint']})
def W(net, *path): wires.append({"net": net, "path": [_y(p) for p in path]})
def L(net, x, y, o=0): labels.append({"net": net, "at": [x, y + DY], "orientation": o})
def GND(x, y): ports.append({"net": "GND", "at": [x, y + DY], "style": "gnd_power", "orientation": 3})
def BAR(net, x, y): ports.append({"net": net, "at": [x, y + DY], "style": "bar", "orientation": 1})
def down(ref, pin_lo, x, y_lo, yg):  # chan duoi -> GND
    W("GND", f"{ref}.{pin_lo}", [x, yg]); GND(x, yg)

# ===== A: 12V -> 5V (XL1509), ray y=6600 / 6500, GND y=5800; buoc linh kien dung 600 mil =====
# TestPoint: than dai ~800 mil -> dat NGANG (rot 0) tren cuong day, than ve ben phai
YG = 5800
P('J201', 180, 1, 1100, 6600)  # 05/12 jack DC: 1=+ 6600, 3=SW 6500, 2=S 6400
W("VIN_RAW", "J201.1", "F201.1"); L("VIN_RAW", 1250, 6600)
W("GND", "J201.3", [1200, 6500], [1200, YG]); GND(1200, YG); W("GND", "J201.2", [1200, 6400])
P('F201', 0, 1, 1500, 6600)
W("VIN_F", "F201.2", "D201.2"); L("VIN_F", 2200, 6600)
P('D201', 0, 2, 2400, 6600)
P('D202', 270, 1, 3200, 6400); P('C201', 270, 1, 3800, 6400); P('C202', 90, 1, 4400, 6400)
P('U201', 0, 1, 5000, 6600)
W("VM_12V", "D201.1", [2900, 6600], [3200, 6600], [3800, 6600], [4400, 6600], [4800, 6600], "U201.1")
for r, x in (('D202', 3200), ('C201', 3800), ('C202', 4400)):
    W("VM_12V", [x, 6600], f"{r}.1")
down('D202', 2, 3200, 6200, YG); down('C201', 2, 3800, 5900, YG); down('C202', 2, 4400, 6200, YG)
P('TP201', 0, 1, 2900, 6800); W("VM_12V", [2900, 6600], "TP201.1")
W("VM_12V", [4800, 6600], [4800, 6800]); BAR("VM_12V", 4800, 6800)
W("GND", "U201.4", [4900, 6250], [4900, YG]); GND(4900, YG)          # ON/OFF thap = chay
W("GND", "U201.5", "U201.6", "U201.7", "U201.8"); W("GND", "U201.5", [5800, YG]); GND(5800, YG)
P('D204', 90, 1, 6800, 6400); P('L201', 0, 1, 7000, 6500)
W("BUCK_SW", "U201.2", [6800, 6500], "L201.1"); W("BUCK_SW", [6800, 6500], "D204.1"); L("BUCK_SW", 6550, 6500)
down('D204', 2, 6800, 6100, YG)
P('C204', 270, 1, 8200, 6400); P('C205', 90, 1, 8800, 6400); P('D203', 270, 2, 9400, 6400)
P('D207', 0, 2, 9700, 6500)
W("5V", "L201.2", [8000, 6500], [8200, 6500], [8500, 6500], [8800, 6500], [9400, 6500], "D207.2")
W("5V", "U201.3", [6550, 6900], [8000, 6900], [8000, 6500])            # FB lay sau cuon cam
for r, x in (('C204', 8200), ('C205', 8800), ('D203', 9400)):
    W("5V", [x, 6500], f"{r}.{2 if r == 'D203' else 1}")
down('C204', 2, 8200, 5900, YG); down('C205', 2, 8800, 6200, YG)
P('R209', 270, 1, 9400, 5700); W("PWR_LED_K", "D203.1", "R209.1"); L("PWR_LED_K", 9400, 5800)
W("GND", "R209.2", [9400, 5400]); GND(9400, 5400)
W("5V", [8500, 6500], [8500, 6800]); BAR("5V", 8500, 6800)
P('TP202', 0, 1, 8500, 6800)
P('D205', 270, 1, 10300, 6400)
W("5V_LDO_IN", "D207.1", [10300, 6500], [10600, 6500]); W("5V_LDO_IN", [10300, 6500], "D205.1"); L("5V_LDO_IN", 10600, 6500)
down('D205', 2, 10300, 6200, YG)

# ===== B: LDO 3V3 (AMS1117), ray 4600 / 4700, GND y=3800 (truoc khi ha DY) =====
DY = -300
YG = 3800
L("5V_LDO_IN", 1000, 4600)
P('C206', 270, 1, 1400, 4400); P('C207', 90, 1, 2000, 4400); P('U202', 0, 3, 2600, 4600)
W("5V_LDO_IN", [1000, 4600], [1400, 4600], [2000, 4600], "U202.3")
W("5V_LDO_IN", [1400, 4600], "C206.1"); W("5V_LDO_IN", [2000, 4600], "C207.1")
down('C206', 2, 1400, 3900, YG); down('C207', 2, 2000, 4200, YG)
W("GND", "U202.1", [3300, YG]); GND(3300, YG)
P('C208', 270, 1, 4600, 4500); P('C209', 90, 1, 5200, 4500); P('D206', 270, 1, 5800, 4500)
W("3V3_RAW", "U202.2", [4200, 4700], [4600, 4700], [5200, 4700], [5800, 4700], [6200, 4700], [7400, 4700], [7400, 4900])
W("3V3_RAW", "U202.4", [4200, 4500], [4200, 4700])
for r, x in (('C208', 4600), ('C209', 5200), ('D206', 5800)):
    W("3V3_RAW", [x, 4700], f"{r}.1")
down('C208', 2, 4600, 4000, YG); down('C209', 2, 5200, 4300, YG); down('D206', 2, 5800, 4300, YG)
BAR("3V3_RAW", 7400, 4900)
P('TP203', 0, 1, 6200, 4900); W("3V3_RAW", [6200, 4700], "TP203.1")
P('TP204', 0, 1, 7800, 4200); W("GND", "TP204.1", [7800, YG]); GND(7800, YG)

# ===== C: load switch 5V_ENC (AO3401A + S8050), ray 2600, GND y=1000 =====
YG = 1000
BAR("5V", 1000, 2800)
P('Q201', 90, 2, 2300, 2600); P('R206', 270, 1, 1600, 2400)
W("5V", [1000, 2800], [1000, 2600], [1600, 2600], "Q201.2"); W("5V", [1600, 2600], "R206.1")
P('Q202', 0, 1, 2100, 1500)
W("PWR_ENC_G", "R206.2", [1600, 2000], [2500, 2000]); W("PWR_ENC_G", "Q201.1", [2500, 2000], "Q202.3")
L("PWR_ENC_G", 1900, 2000)
W("GND", "Q202.2", [2500, YG]); GND(2500, YG)
P('R207', 0, 1, 1200, 1500); P('R208', 270, 1, 1700, 1400)
W("PWR_ENC_B", "R207.2", [1700, 1500], "Q202.1"); W("PWR_ENC_B", [1700, 1500], "R208.1"); L("PWR_ENC_B", 1450, 1500)
down('R208', 2, 1700, 1200, YG)
# PWR_ENC_EN: port phan cap dat rieng bang sch_place_port (x400..1200, y1200 sau DY) noi thang R207.1
P('TP206', 0, 1, 3300, 2900)
W("5V_ENC", "Q201.3", [3300, 2600], [4500, 2600], [4500, 2800]); W("5V_ENC", [3300, 2600], "TP206.1")
BAR("5V_ENC", 4500, 2800)

drawn = {p['designator'] for p in parts}
nets = {}
for n in SP['pin_to_net']:
    pins = [p for p in n['pins'] if p.split('.')[0] in drawn]
    if pins: nets[n['net']] = pins
out = {"parts": parts, "wires": wires, "ports": ports, "labels": labels, "nets": nets}
path = sys.argv[1] if len(sys.argv) > 1 else '../reports/template_02_Power.json'
json.dump(out, open(path, 'w', encoding='utf-8'), indent=1)
print('parts', len(parts), 'chua ve:', sorted(set(comp) - drawn))
