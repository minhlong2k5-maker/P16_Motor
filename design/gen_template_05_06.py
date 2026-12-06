"""Template sheet 05_Comms (J501 SWD, J502 UART2) va 06_Current_Meas (J601 + R601 0R1 + INA219 tren 3V3).
Dau chan tu reports/pins/*.json. Usage: python gen_template_05_06.py  -> ../reports/template_05_Comms.json, template_06_Current_Meas.json"""
import json
SP = json.load(open('build_spec.json', encoding='utf-8'))
LIB = r"E:\claude_altium\projects\P16_Motor\design\P16_Rev3.SchLib"
END = {'R_0805': {1: (0, 0), 2: (200, 0)}, 'C_0805': {1: (200, 0), 2: (0, 0)}, 'TestPoint': {1: (0, 0)},
       'Conn_1x02': {1: (0, 0), 2: (0, -100)}, 'Conn_1x03': {1: (0, 0), 2: (0, -100), 3: (0, -200)},
       'Conn_1x05': {i: (0, -100 * (i - 1)) for i in range(1, 6)},
       'INA219AIDR': {8: (-400, 100), 7: (-400, 0), 5: (-400, -100), 6: (400, -100), 3: (400, 100), 4: (400, 0),
                      2: (-100, -300), 1: (100, -300)}}
SYM = {'J501': 'Conn_1x05', 'J502': 'Conn_1x03', 'J601': 'Conn_1x02', 'U601': 'INA219AIDR', 'R601': 'R_0805',
       'C601': 'C_0805', 'R602': 'R_0805', 'R603': 'R_0805', 'TP601': 'TestPoint'}
VAL = {'J501': 'SWD', 'J502': 'UART2', 'J601': 'J_IMEAS', 'U601': 'INA219AIDR', 'R601': '0R1 0.5W',
       'C601': '100nF', 'R602': '4.7k', 'R603': '4.7k', 'TP601': '3V3'}
def rot(p, r):
    x, y = p
    return {0: (x, y), 90: (-y, x), 180: (-x, -y), 270: (y, -x)}[r]

def sheet(name, build):
    comp = {c['designator']: c for c in SP['components'] if c['sheet'] == name}
    T = {"parts": [], "wires": [], "ports": [], "labels": []}
    OFF = [0, 0]; FR = []
    def O(x, y): return x + OFF[0], y + OFF[1]
    def P(ref, r, pin, ex, ey):
        s = SYM[ref]; dx, dy = rot(END[s][pin], r); ex, ey = O(ex, ey)
        T["parts"].append({"designator": ref, "lib_reference": s, "library_path": LIB, "x": ex - dx, "y": ey - dy,
                           "rotation": r, "value": VAL[ref], "footprint": comp[ref]['footprint']})
    def W(net, *path): T["wires"].append({"net": net, "path": [list(O(*p)) if isinstance(p, (list, tuple)) else p for p in path]})
    HP_ = []
    def L(net, x, y, side='L'):  # port phan cap thay nhan: dau noi (x,y)
        x, y = O(x, y); w = max(500, 100 * -(-(len(net) * 60 + 150) // 100))
        HP_.append({"name": net, "x": x - w if side == 'L' else x, "y": y, "width": w,
                    "style": "left" if side == 'L' else "right", "io_type": "bidirectional"})
    def GND(x, y): T["ports"].append({"net": "GND", "at": list(O(x, y)), "style": "gnd_power", "orientation": 3})
    def BAR(net, x, y): T["ports"].append({"net": net, "at": list(O(x, y)), "style": "bar", "orientation": 1})
    def SHIFT(dx, dy): OFF[0], OFF[1] = dx, dy
    def F(x1, y1, x2, y2, title):  # khung khoi (toa do sau khi dich)
        FR.append({"x1": x1, "y1": y1, "x2": x2, "y2": y2, "title": title})
    build(P, W, L, GND, BAR, SHIFT, F)
    drawn = {p['designator'] for p in T["parts"]}
    T["nets"] = {n['net']: [p for p in n['pins'] if p.split('.')[0] in drawn] for n in SP['pin_to_net']
                 if any(p.split('.')[0] in drawn for p in n['pins'])}
    json.dump(HP_, open(f'../reports/hports_{name}.json', 'w'), indent=1)
    json.dump(FR, open(f'../reports/frames_{name}.json', 'w'), indent=1)
    json.dump(T, open(f'../reports/template_{name}.json', 'w', encoding='utf-8'), indent=1)
    print(name, 'parts', len(T["parts"]), 'chua ve:', sorted(set(comp) - drawn))

def comms(P, W, L, GND, BAR, SHIFT, F):
    # khoi SWD dich len goc tren-trai (khung 7300..5450), UART2 ngay duoi
    SHIFT(-700, 1600); F(550, 5450, 3000, 7300, 'SWD DEBUG')
    # J501 SWD: 1 3V3, 2 SWCLK, 3 GND, 4 SWDIO, 5 NRST (chan quay trai, x=3000)
    P('J501', 0, 1, 3000, 5000)
    W("3V3", "J501.1", [2000, 5000], [2000, 5200]); BAR("3V3", 2000, 5200)
    W("MCU_SWCLK", "J501.2", [2900, 4900]); L("MCU_SWCLK", 2900, 4900)
    W("GND", "J501.3", [1500, 4800], [1500, 4300]); GND(1500, 4300)
    W("MCU_SWDIO", "J501.4", [2900, 4700]); L("MCU_SWDIO", 2900, 4700)
    W("MCU_NRST", "J501.5", [2900, 4600]); L("MCU_NRST", 2900, 4600)
    # J502 UART2: 1 GND, 2 TX, 3 RX
    SHIFT(-700, 1400); F(550, 3980, 3000, 5350, 'UART2')
    P('J502', 0, 1, 3000, 3500)
    W("GND", "J502.1", [1500, 3500], [1500, 3000]); GND(1500, 3000)
    W("COMM_UART2_TX", "J502.2", [2900, 3400]); L("COMM_UART2_TX", 2900, 3400)
    W("COMM_UART2_RX", "J502.3", [2900, 3300]); L("COMM_UART2_RX", 2900, 3300)

def imeas(P, W, L, GND, BAR, SHIFT, F):
    SHIFT(-1600, 1300); F(550, 4770, 6050, 7300, 'CURRENT MONITOR 3V3 (INA219)')
    # 3V3_RAW -> J601 (jumper) -> 3V3_PRE -> R601 0R1 -> 3V3 ; dong chay phai -> trai, INA219 duoi
    P('J601', 0, 1, 4600, 5300)
    W("3V3_RAW", "J601.1", [4400, 5300], [4400, 5500]); BAR("3V3_RAW", 4400, 5500)
    P('R601', 180, 1, 3600, 5200)
    W("3V3_PRE", "J601.2", [3800, 5200], "R601.1")
    W("3V3", "R601.2", [3200, 5200], [2800, 5200], [2400, 5200], [2400, 5400]); BAR("3V3", 2400, 5400)
    P('TP601', 0, 1, 2800, 5500); W("3V3", [2800, 5200], "TP601.1")
    P('U601', 0, 8, 4200, 4600)                       # IN+ (4200,4600) IN- (4200,4500) VS (4200,4400)
    W("3V3_PRE", [3800, 5200], [3800, 4600], "U601.8")
    W("3V3", [3200, 5200], [3200, 4500], "U601.7")
    W("3V3_RAW", "U601.5", [3600, 4400], [2600, 4400], [2600, 4600]); BAR("3V3_RAW", 2600, 4600)
    P('C601', 90, 1, 3600, 4200); W("3V3_RAW", [3600, 4400], "C601.1"); W("GND", "C601.2", [3600, 3900]); GND(3600, 3900)
    W("GND", "U601.6", [5100, 4400], [5100, 3900]); GND(5100, 3900)
    W("GND", "U601.2", [4500, 4000]); W("GND", "U601.1", [4700, 4000], [4500, 4000]); W("GND", [4600, 4000], [4600, 3900]); GND(4600, 3900)
    # I2C2 + keo len 4.7k
    W("CM_I2C2_SDA", "U601.3", [5300, 4600], [5300, 4900], [5800, 4900], [6600, 4900]); L("CM_I2C2_SDA", 6600, 4900, 'R')
    P('R603', 270, 1, 5800, 5200); W("CM_I2C2_SDA", "R603.2", [5800, 4900]); W("3V3", [5800, 5400], "R603.1"); BAR("3V3", 5800, 5400)
    W("CM_I2C2_SCL", "U601.4", [5400, 4500], [5400, 4100], [6200, 4100], [6600, 4100]); L("CM_I2C2_SCL", 6600, 4100, 'R')
    P('R602', 270, 1, 6200, 4400); W("CM_I2C2_SCL", "R602.2", [6200, 4100]); W("3V3", [6200, 4600], "R602.1"); BAR("3V3", 6200, 4600)

sheet('05_Comms', comms)
sheet('06_Current_Meas', imeas)
