"""Template sheet 03_MCU (P16 Rev3): STM32F103C8T6 + decoupling, VDDA (FB+1u+10n), NRST, BOOT0/1, HSE 8 MHz, LED PC13.
Dau chan tu reports/pins/*.json (lib_get_pin_list). Luoi 100 mil.
Usage: python gen_template_02_mcu.py [out.json]"""
import json, sys
SP = json.load(open('build_spec.json', encoding='utf-8'))
LIB = r"E:\claude_altium\projects\P16_Motor\design\P16_Rev3.SchLib"
comp = {c['designator']: c for c in SP['components'] if c['sheet'] == '03_MCU'}

PINS = json.load(open('../reports/pins/STM32.json'))
_D = {0: (1, 0), 1: (0, 1), 2: (-1, 0), 3: (0, -1)}
STM = {int(p['designator']): (p['x'] + _D[p['orientation']][0] * p['length'],
                              p['y'] + _D[p['orientation']][1] * p['length']) for p in PINS}
END = {'STM32F103C8T6': STM, 'R_0805': {1: (0, 0), 2: (200, 0)}, 'C_0805': {1: (200, 0), 2: (0, 0)},
       'TestPoint': {1: (0, 0)}, 'FB_0805': {1: (0, 0), 2: (200, 0)}, 'LED_0805': {1: (350, 200), 2: (-150, 200)},
       'Crystal_HC49-S': {1: (-150, 0), 2: (150, 0)}, 'SW_Push': {1: (-400, 100), 2: (400, 100)},
       'Conn_1x02': {1: (0, 0), 2: (0, -100)}}
def rot(p, r):
    x, y = p
    return {0: (x, y), 90: (-y, x), 180: (-x, -y), 270: (y, -x)}[r]
def sym_of(ref):
    if ref.startswith('TP'): return 'TestPoint'
    if ref[0] == 'R': return 'R_0805'
    if ref[0] == 'C': return 'C_0805'
    return {'U301': 'STM32F103C8T6', 'FB301': 'FB_0805', 'D301': 'LED_0805', 'Y301': 'Crystal_HC49-S',
            'SW301': 'SW_Push', 'J301': 'Conn_1x02'}[ref]
def short(ref):
    t = comp[ref]['value'].split()
    if ref[0] in 'RC': return t[0]
    return {'U301': 'STM32F103C8T6', 'FB301': '600R@100MHz', 'D301': 'LED RED', 'Y301': '8MHz',
            'SW301': 'RESET', 'J301': 'BOOT0'}.get(ref, comp[ref]['value'])
parts, wires, ports, labels = [], [], [], []
def P(ref, r, pin, ex, ey):
    s = sym_of(ref); dx, dy = rot(END[s][pin], r)
    parts.append({"designator": ref, "lib_reference": s, "library_path": LIB, "x": ex - dx, "y": ey - dy,
                  "rotation": r, "value": short(ref), "footprint": comp[ref]['footprint']})
def W(net, *path): wires.append({"net": net, "path": [list(p) if isinstance(p, tuple) else p for p in path]})
def L(net, x, y, o=0): labels.append({"net": net, "at": [x, y], "orientation": o})
def GND(x, y): ports.append({"net": "GND", "at": [x, y], "style": "gnd_power", "orientation": 3})
def BAR(net, x, y): ports.append({"net": net, "at": [x, y], "style": "bar", "orientation": 1})
def BARD(net, x, y): ports.append({"net": net, "at": [x, y], "style": "bar", "orientation": 3})
HPORTS = []
def HP(net, x, y, side):  # port phan cap: dau noi tai (x,y), than keo ve phia side ('L'/'R')
    w = max(500, 100 * -(-(len(net) * 60 + 150) // 100)); y = y + globals().get('DY', 0)
    HPORTS.append({"name": net, "x": x - w if side == 'L' else x, "y": y, "width": w,
                   "style": "left" if side == 'L' else "right", "io_type": "bidirectional"})
def capdown(ref, net, x, ynode, yg):
    P(ref, 90, 1, x, ynode - 200); W(net, [x, ynode], f"{ref}.1"); W("GND", f"{ref}.2", [x, yg]); GND(x, yg)

# ===== U301: goc (5600,3800) -> chan trai x=4700, phai x=6500, tren y=5200, duoi y=2300 =====
P('U301', 0, 24, 5600, 5200)
def pin(n): x, y = STM[n]; return (5600 + x, 3800 + y)

# --- nguon 3V3: VBAT + VDD_1..3 len ray y=6200, tu decoupling treo duoi ray ---
W("3V3", "U301.1", [5400, 5300], [5100, 5300], [5100, 6400], [5100, 6600]); BAR("3V3", 5100, 6600)
for n, x in ((24, 5600), (36, 5700), (48, 5800)):
    W("3V3", f"U301.{n}", [x, 6400])
W("3V3", [5100, 6400], [5600, 6400], [5700, 6400], [5800, 6400], [8300, 6400])
for ref, x in (('C308', 6300), ('C301', 6800), ('C302', 7300), ('C303', 7800), ('C304', 8300)):
    capdown(ref, "3V3", x, 6400, 5900)
W("VDDA", "U301.9", [5500, 5700], [5200, 5700]); L("VDDA", 5200, 5700)
# --- VSS ---
for n, x in ((8, 5400), (23, 5500), (35, 5600), (47, 5700)):
    W("GND", f"U301.{n}", [x, 2100])
W("GND", [5400, 2100], [5500, 2100], [5600, 2100], [5700, 2100]); W("GND", [5500, 2100], [5500, 1900]); GND(5500, 1900)

# --- VDDA: 3V3 -> FB301 -> VDDA (1uF + 10nF + TP302) ---
BAR("3V3", 2600, 6800); P('FB301', 0, 1, 2800, 6600); W("3V3", [2600, 6800], [2600, 6600], "FB301.1")
W("VDDA", "FB301.2", [3600, 6600], [4100, 6600], [4400, 6600], [4600, 6600]); L("VDDA", 4600, 6600)
capdown('C305', "VDDA", 3600, 6600, 6100); capdown('C306', "VDDA", 4100, 6600, 6100)
P('TP302', 0, 1, 4400, 6900); W("VDDA", [4400, 6600], "TP302.1")

# --- NRST: C307 + SW301 ---
W("MCU_NRST", "U301.7", [4400, 5000], [4400, 5600], [3000, 5600], "SW301.1");
P('SW301', 180, 1, 2400, 5600); W("GND", "SW301.2", [1600, 5400]); GND(1600, 5400)
capdown('C307', "MCU_NRST", 3000, 5600, 5100)
P('R304', 270, 1, 2700, 6000); W("3V3", [2700, 6200], "R304.1"); BAR("3V3", 2700, 6200); W("MCU_NRST", "R304.2", [2700, 5600])  # them 05/12
W("MCU_NRST", [3600, 5600], [3600, 5800]); HP("MCU_NRST", 3600, 5800, 'R')

# --- BOOT0: R301 keo xuong + J301 len 3V3 ---
P('J301', 180, 1, 1000, 4900)
W("MCU_BOOT0", "U301.44", [1400, 4900], "J301.1")
W("3V3", "J301.2", [1200, 5000], [1200, 5200]); BAR("3V3", 1200, 5200)
P('R301', 270, 1, 1400, 4700); W("MCU_BOOT0", [1400, 4900], "R301.1"); W("GND", "R301.2", [1400, 4400]); GND(1400, 4400)

# --- HSE 8 MHz: Y301 ngang duoi, C309/C310 xuong GND ---
P('Y301', 0, 1, 2000, 3400)
W("MCU_HSE_IN", "U301.5", [2000, 4700], "Y301.1")
W("MCU_HSE_OUT", "U301.6", [2300, 4600], "Y301.2")
W("MCU_HSE_IN", [2000, 3400], [1700, 3400]); W("MCU_HSE_OUT", [2300, 3400], [2600, 3400])
capdown('C309', "MCU_HSE_IN", 1700, 3400, 2900); capdown('C310', "MCU_HSE_OUT", 2600, 3400, 2900)

# --- LED PC13: 3V3 -> D301 (A->K) -> R303 -> PC13 ---
P('R303', 0, 2, 4300, 4200); W("MCU_LED", "U301.2", "R303.2")
P('D301', 0, 1, 3300, 4200); W("MCU_LED_K", "D301.1", "R303.1")
W("3V3", "D301.2", [2700, 4200], [2700, 4000]); BARD("3V3", 2700, 4000)

# --- MCO -> TP301 ---
P('TP301', 180, 1, 3700, 3200); W("MCU_MCO", "U301.29", "TP301.1")

# --- tin hieu ra sheet khac: nhan o dau trai cuong dai 900 (ben trai), ben phai nhan sat chan ---
for n, net in ((10, "AFE_IMON"), (11, "AFE_VM"), (12, "COMM_UART2_TX"), (13, "COMM_UART2_RX"), (14, "AFE_NTC"),
               (30, "DRV_IN1_R"), (31, "DRV_IN2_R"), (34, "MCU_SWDIO"), (37, "MCU_SWCLK")):
    x, y = pin(n); W(net, f"U301.{n}", [4600, y]); HP(net, 4600, y, 'L')
for n, net in ((18, "PWR_ENC_EN"), (42, "ENC_A"), (43, "ENC_B"), (21, "CM_I2C2_SCL"), (22, "CM_I2C2_SDA")):
    x, y = pin(n); W(net, f"U301.{n}", [6700, y]); HP(net, 6700, y, 'R')
P('TP303', 0, 1, 6600, 5300); W("PWR_ENC_EN", [6600, 5000], "TP303.1")
# --- BOOT1 (PB2): R302 keo xuong ---
W("MCU_BOOT1", "U301.20", [7700, 4800], [7700, 4700]); P('R302', 270, 1, 7700, 4700)
W("GND", "R302.2", [7700, 4400]); GND(7700, 4400)

json.dump(HPORTS, open('../reports/hports_03_MCU.json', 'w'), indent=1)
drawn = {p['designator'] for p in parts}
nets = {}
for n in SP['pin_to_net']:
    pins = [p for p in n['pins'] if p.split('.')[0] in drawn]
    if pins: nets[n['net']] = pins
out = {"parts": parts, "wires": wires, "ports": ports, "labels": labels, "nets": nets}
path = sys.argv[1] if len(sys.argv) > 1 else '../reports/template_03_MCU.json'
json.dump(out, open(path, 'w', encoding='utf-8'), indent=1)
print('parts', len(parts), 'chua ve:', sorted(set(comp) - drawn))
