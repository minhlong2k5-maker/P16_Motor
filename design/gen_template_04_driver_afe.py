"""Template sheet 04_Driver_AFE (P16 Rev3): giao tiep module DRV8871 (J403/J404/J405), shunt R404 + INA240A1 (U402),
chia ap VM + NTC, encoder J402. Dau chan tu reports/pins/*.json (lib_get_pin_list). Luoi 100 mil.
Usage: python gen_template_04_driver_afe.py [out.json]"""
import json, sys
SP = json.load(open('build_spec.json', encoding='utf-8'))
LIB = r"E:\claude_altium\projects\P16_Motor\design\P16_Rev3.SchLib"
comp = {c['designator']: c for c in SP['components'] if c['sheet'] == '04_Driver_AFE'}

# dau chan (diem noi) tuong doi goc symbol, rot 0
END = {'KF301-2P': {1: (750, 600), 2: (750, 500)}, 'R_0805': {1: (0, 0), 2: (200, 0)},
       'C_0805': {1: (200, 0), 2: (0, 0)}, 'TestPoint': {1: (0, 0)}, 'Conn_1x02': {1: (0, 0), 2: (0, -100)},
       'Conn_1x04': {1: (0, 0), 2: (0, -100), 3: (0, -200), 4: (0, -300)},
       'INA240A1DR': {8: (-200, -300), 1: (-200, -900), 6: (500, 200), 2: (200, -1500), 7: (500, -1500),
                      3: (800, -1500), 5: (1200, -600), 4: (1200, -1000)}}
def rot(p, r):
    x, y = p
    return {0: (x, y), 90: (-y, x), 180: (-x, -y), 270: (y, -x)}[r]
def sym_of(ref):
    if ref.startswith('TP'): return 'TestPoint'
    if ref[0] == 'R': return 'R_0805'
    if ref[0] == 'C': return 'C_0805'
    return {'J401': 'KF301-2P', 'J404': 'KF301-2P', 'J405': 'KF301-2P', 'J402': 'Conn_1x04',
            'J403': 'Conn_1x04', 'J406': 'Conn_1x02', 'U402': 'INA240A1DR'}[ref]
def short(ref):
    v = comp[ref]['value']; t = v.split()
    if ref == 'R404': return '25mR 1W'
    if ref == 'J406': return 'NTC PROBE'
    if ref[0] in 'RC': return t[0]
    return {'J401': 'MOTOR', 'J402': 'ENCODER', 'J403': 'DRV IN', 'J404': 'DRV VM', 'J405': 'DRV OUT',
            'U402': 'INA240A1'}.get(ref, v)
parts, wires, ports, labels = [], [], [], []
DX = 0; DY = 0  # dich tung khoi (dat lai truoc moi khoi)
FR = []
def F(x1, y1, x2, y2, title): FR.append({"x1": x1, "y1": y1, "x2": x2, "y2": y2, "title": title})  # toa do tuyet doi
def _y(p): return [p[0] + DX, p[1] + DY]
def P(ref, r, pin, ex, ey):
    s = sym_of(ref); dx, dy = rot(END[s][pin], r)
    parts.append({"designator": ref, "lib_reference": s, "library_path": LIB, "x": ex + DX - dx, "y": ey + DY - dy,
                  "rotation": r, "value": short(ref), "footprint": comp[ref]['footprint']})
def W(net, *path): wires.append({"net": net, "path": [_y(p) if isinstance(p, (list, tuple)) else p for p in path]})
def L(net, x, y, o=0): labels.append({"net": net, "at": [x + DX, y + DY], "orientation": o})
def GND(x, y): ports.append({"net": "GND", "at": [x + DX, y + DY], "style": "gnd_power", "orientation": 3})
def BAR(net, x, y): ports.append({"net": net, "at": [x + DX, y + DY], "style": "bar", "orientation": 1})
def BARD(net, x, y): ports.append({"net": net, "at": [x + DX, y + DY], "style": "bar", "orientation": 3})
HPORTS = []
def HP(net, x, y, side):  # port phan cap: dau noi tai (x,y), than keo ve phia side ('L'/'R')
    w = max(500, 100 * -(-(len(net) * 60 + 150) // 100)); x = x + DX; y = y + DY
    HPORTS.append({"name": net, "x": x - w if side == 'L' else x, "y": y, "width": w,
                   "style": "left" if side == 'L' else "right", "io_type": "bidirectional"})
def capdown(ref, net, x, ynode, yg):  # tu ray ynode -> C dung -> GND
    P(ref, 90, 1, x, ynode - 200); W(net, [x, ynode], f"{ref}.1"); W("GND", f"{ref}.2", [x, yg]); GND(x, yg)

# ===== A: tin hieu MCU -> module DRV (J403), cap VM module (J404) =====
DX, DY = 0, -300; F(300, 3550, 3700, 7300, 'DRV8871 MODULE INTERFACE')
P('R403', 0, 1, 1200, 6800); W("DRV_IN2_R", [1100, 6800], "R403.1"); HP("DRV_IN2_R", 1100, 6800, 'L')
P('R402', 0, 1, 1200, 6300); W("DRV_IN1_R", [1100, 6300], "R402.1"); HP("DRV_IN1_R", 1100, 6300, 'L')
P('J403', 0, 1, 3000, 6800)   # 05/12: 1 IN2, 2 IN1, 3 VM(module, de trong), 4 GND
W("DRV_IN2", "R403.2", [1700, 6800], "J403.1")
W("DRV_IN1", "R402.2", [1700, 6300], [2600, 6300], [2600, 6700], "J403.2")
W("GND", "J403.4", [2800, 6500], [2800, 5800]); GND(2800, 5800)
P('TP403', 0, 1, 1700, 7100); W("DRV_IN2", [1700, 6800], "TP403.1")
P('TP402', 0, 1, 1700, 6000); W("DRV_IN1", [1700, 6300], "TP402.1")
P('J404', 0, 1, 1400, 5000)
W("VM_12V", "J404.1", [2000, 5000], [2000, 5200]); BAR("VM_12V", 2000, 5200)
W("GND", "J404.2", [1700, 4900], [1700, 4500]); GND(1700, 4500)

# ===== B: OUT module -> shunt R404 -> motor J401; INA240 do Kelvin =====
DX, DY = 0, -300; F(4300, 3550, 10950, 7300, 'SHUNT + CURRENT SENSE (INA240A1)')
P('J405', 0, 1, 4800, 4300)
P('R404', 0, 1, 5600, 4300)
W("DRV_OUT1", "J405.1", [5400, 4300], "R404.1")
P('J401', 180, 1, 8400, 4300)
W("MOT_A", "R404.2", [6000, 4300], "J401.1")
W("DRV_OUT2", "J405.2", [5100, 4200], [5100, 4000], [7800, 4000], [7800, 4400], "J401.2")  # 05/12: day lien thay 2 nhan (Gemini doc nham la chap R404); cat ngang MOT_A khong cham
P('U402', 0, 8, 6400, 6300)          # IN+ (6400,6300), IN- (6400,5700)
W("DRV_OUT1", [5400, 4300], [5400, 6300], "U402.8")
W("MOT_A", [6000, 4300], [6000, 5700], "U402.1")
P('C403', 90, 1, 8500, 6700)
W("3V3", "U402.6", [7100, 6900], [8500, 6900], "C403.1"); W("3V3", [7100, 6900], [7100, 7000]); BAR("3V3", 7100, 7000)
W("GND", "C403.2", [8500, 6400]); GND(8500, 6400)
W("GND", "U402.2", [6800, 4900]); W("GND", "U402.7", [7100, 4900], [6800, 4900]); GND(6800, 4900)
W("3V3", "U402.3", [7400, 4900]); BARD("3V3", 7400, 4900)
P('R405', 0, 1, 8200, 6000); W("AFE_IMON_RAW", "U402.5", "R405.1")
capdown('C404', "AFE_IMON", 8800, 6000, 5400)
W("AFE_IMON", "R405.2", [8800, 6000], [9200, 6000], [10000, 6000]); HP("AFE_IMON", 10000, 6000, 'R')
P('TP401', 0, 1, 9200, 6300); W("AFE_IMON", [9200, 6000], "TP401.1")

# ===== C: chia ap VM (R406/R407) + NTC (R408 + header dau do J406) =====
def divider(rt, rb, c, tp, top_net, mid, xr, xc, xtp):
    BAR(top_net, xr, 3200); P(rt, 270, 1, xr, 3000); W(top_net, [xr, 3200], f"{rt}.1")
    if rb.startswith('J'):  # header dau do NTC: chan 1 = (xr,2600), chan 2 = (xr-100,2600), chan huong len
        P(rb, 270, 1, xr, 2600); W(mid, f"{rt}.2", [xr, 2700], f"{rb}.1")
        W("GND", f"{rb}.2", [xr - 300, 2600], [xr - 300, 2200]); GND(xr - 300, 2200)
    else:
        P(rb, 270, 1, xr, 2600); W(mid, f"{rt}.2", [xr, 2700], f"{rb}.1")
        W("GND", f"{rb}.2", [xr, 2200]); GND(xr, 2200)
    W(mid, [xr, 2700], [xc, 2700], [xtp, 2700], [xtp + 800, 2700]); HP(mid, xtp + 800, 2700, 'R')
    P(c, 90, 1, xc, 2500); W(mid, [xc, 2700], f"{c}.1"); W("GND", f"{c}.2", [xc, 2200]); GND(xc, 2200)
    P(tp, 0, 1, xtp, 3000); W(mid, [xtp, 2700], f"{tp}.1")
DX, DY = 4000, -300; F(4600, 1480, 10950, 3450, 'VM / NTC SENSE')
divider('R406', 'R407', 'C405', 'TP404', "VM_12V", "AFE_VM", 1000, 1600, 2200)
divider('R408', 'J406', 'C406', 'TP405', "3V3", "AFE_NTC", 4200, 4800, 5400)

# ===== D: encoder J402 (1 5V_ENC, 2 A, 3 B, 4 GND), keo len + RC -- ban gon: hang B cach A 900, port sat C407 =====
DX, DY = -6300, -500; F(300, 300, 4500, 3450, 'ENCODER INPUT')
P('J402', 0, 1, 10000, 3000)
W("5V_ENC", "J402.1", [9700, 3000], [9700, 3400], [9200, 3400], [8800, 3400], [8000, 3400]); BAR("5V_ENC", 8000, 3400)
P('C409', 90, 1, 9200, 3200); W("5V_ENC", [9200, 3400], "C409.1"); W("GND", "C409.2", [9200, 2900]); GND(9200, 2900)
P('R409', 270, 1, 8800, 3200); W("5V_ENC", [8800, 3400], "R409.1")
W("ENC_A_IN", "J402.2", [9600, 2900], [9600, 2600], [8800, 2600], [8200, 2600]); W("ENC_A_IN", "R409.2", [8800, 2600])
P('R411', 180, 1, 8200, 2600)
W("ENC_A", "R411.2", [7600, 2600], [7300, 2600]); HP("ENC_A", 7300, 2600, 'L')
P('C407', 90, 1, 7600, 2400); W("ENC_A", [7600, 2600], "C407.1"); W("GND", "C407.2", [7600, 2100]); GND(7600, 2100)
BAR("5V_ENC", 9200, 2300); P('R410', 270, 1, 9200, 2100); W("5V_ENC", [9200, 2300], "R410.1")
W("ENC_B_IN", "J402.3", [9800, 2800], [9800, 1700], [9200, 1700], [8200, 1700]); W("ENC_B_IN", "R410.2", [9200, 1700])
P('R412', 180, 1, 8200, 1700)
W("ENC_B", "R412.2", [7600, 1700], [7300, 1700]); HP("ENC_B", 7300, 1700, 'L')
P('C408', 90, 1, 7600, 1500); W("ENC_B", [7600, 1700], "C408.1"); W("GND", "C408.2", [7600, 1200]); GND(7600, 1200)
W("GND", "J402.4", [9900, 2700], [9900, 1200]); GND(9900, 1200)

json.dump(FR, open('../reports/frames_04_Driver_AFE.json', 'w'), indent=1)
json.dump(HPORTS, open('../reports/hports_04_Driver_AFE.json', 'w'), indent=1)
drawn = {p['designator'] for p in parts}
nets = {}
for n in SP['pin_to_net']:
    pins = [p for p in n['pins'] if p.split('.')[0] in drawn]
    if pins: nets[n['net']] = pins
out = {"parts": parts, "wires": wires, "ports": ports, "labels": labels, "nets": nets}
path = sys.argv[1] if len(sys.argv) > 1 else '../reports/template_04_Driver_AFE.json'
json.dump(out, open(path, 'w', encoding='utf-8'), indent=1)
print('parts', len(parts), 'chua ve:', sorted(set(comp) - drawn))
