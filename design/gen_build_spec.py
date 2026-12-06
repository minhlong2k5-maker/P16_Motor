# Sinh build_spec.json cho P16 Rev 3 (SCH_PLAN.md, K1-K9 + review_build_spec 04/12: S2-S8, bo cam THT de bai 3.3). Chay: python gen_build_spec.py
import json
from collections import OrderedDict, defaultdict
from pathlib import Path

DS = "projects/P16_Motor/datasheets/"
DS_STM = "datasheets/STM32F103x8B_DS5319_Rev18.pdf"
DS_240, DS_BUCK = DS + "ina240_TI.pdf", DS + "xl1509/XL1509.pdf"
DS_219, DS_P = "datasheets/INA219_TI.pdf", "datasheets/AO3401A_AOS.pdf"

# Ma gom BOM (1 ma / loai). Kiem hang CHI shop VN (thegioiic/Shopee) - reports/vn_stock_raw.txt
M = {
 "100n": ("100nF 50V X7R 0805", "C_0805", "CL21B104KBCNNNC"),
 "10n":  ("10nF 50V X7R 0805", "C_0805", "CL21B103KBANNNC"),
 "1n":   ("1nF 50V C0G 0805", "C_0805", "CL21C102JBANNNC"),
 "1u":   ("1uF 50V X7R 0805", "C_0805", "CL21B105KBFNNNE"),
 "10u":  ("10uF 50V X7R 1206", "C_1206", "CL31B106KBHNNNE"),
 "27p":  ("27pF 50V C0G 0805", "C_0805", "CL21C270JBANNNC"),
 "22uE": ("22uF 35V Al SMD 5x5.4", "CAP-ALU-SMD-5x5.5x1.4", "TBD-stock"),
}
R = lambda v: (f"{v} 1% 0805", "R_0805", "TBD-stock")  # Yageo RC0805FR-07 / UniOhm 0805W8F

comps, nets = [], defaultdict(list)

def P(des, key_or_tuple, pins, sheet, note=""):
    """pins: dict pin->net."""
    val, fp, mpn = M[key_or_tuple] if isinstance(key_or_tuple, str) else key_or_tuple
    d = OrderedDict(designator=des, value=val, part_number="TBD-stock", mpn=mpn, manufacturer="",
                    footprint=fp, pin_count=max(max(pins), len(pins)), side="Top", sheet=sheet, datasheet_url="")
    if note: d["_note"] = note
    comps.append(d)
    for p, n in pins.items():
        if n: nets[n].append(f"{des}.{p}")
    return d

def two(des, key, a, b, sheet, note=""):
    return P(des, key, {1: a, 2: b}, sheet, note)

# ================= [02]MCU (dai 2xx) =================
S = "03_MCU"
u = P("U301", ("STM32F103C8T6", "LQFP-48_7x7mm_P0.5mm", "STM32F103C8T6"), {
    1: "3V3", 2: "MCU_LED", 5: "MCU_HSE_IN", 6: "MCU_HSE_OUT", 7: "MCU_NRST", 8: "GND", 9: "VDDA",
    17: "AFE_IMON", 19: "AFE_VM", 18: "AFE_NTC",  # 05/12 remap theo layout: ADC PA7/PB1/PB0 (IN7/IN9/IN8)
    14: "MCU_BTN_DOWN", 15: "MCU_BTN_UP", 16: "MCU_BTN_MODE", 46: "MCU_BTN_RUN",  # nut PA4/PA5/PA6, RUN PB9
    41: "PWR_ENC_EN", 20: "MCU_BOOT1", 21: "CM_I2C2_SCL", 22: "CM_I2C2_SDA",
    23: "GND", 24: "3V3", 26: "DRV_IN1_R", 27: "DRV_IN2_R", 30: "COMM_UART2_TX", 31: "COMM_UART2_RX", 34: "MCU_SWDIO",
    35: "GND", 36: "3V3", 37: "MCU_SWCLK", 42: "ENC_A", 43: "ENC_B", 44: "MCU_BOOT0",
    47: "GND", 48: "3V3"}, S, "Pin theo DS5319 Rev18 Table 5 (tr.28-33). 05/12 remap: PB13/PB14 = TIM1_CH1N/CH2N (PWM, CCxNE+MOE), PA9/PA10 = USART1 TX/RX (net giu ten COMM_UART2_*), PB6/PB7 = TIM4 enc (FT 5V), TIM1_CH4 kich ADC noi")
u.update(manufacturer="STMicroelectronics", part_number="STM32F103C8T6", datasheet_url=DS_STM)
for i, c in enumerate(("C301", "C302", "C303")):
    two(c, "100n", "3V3", "GND", S, f"Decoupling VDD_{i+1} sat chan")
two("C304", "10u", "3V3", "GND", S, "Bulk MCU (de bai 4,7-10uF), gom ma 10uF 50V")
P("FB301", ("600R@100MHz ferrite", "L_0805", "CBG201209U601T"), {1: "3V3", 2: "VDDA"}, S, "VDDA = ferrite + 1uF + 10nF (de bai 3.1)")
two("C305", ("10uF 25V X5R 0805", "C_0805", "TBD-stock"), "VDDA", "GND", S); two("C306", "100n", "VDDA", "GND", S)
two("C307", "100n", "MCU_NRST", "GND", S, "NRST RC")
two("R304", R("10k"), "3V3", "MCU_NRST", S, "NRST keo len 10k (them 05/12, chong reset vat; ma 10k da co)")
P("SW301", ("RESET nut 3x6x2.5 SMD 2 chan", "SW_SMD_3x6_2pin", "TBD-stock"), {1: "MCU_NRST", 2: "GND"}, S, "User 05/12: doi sang nut SMD 3x6x2.5 2 chan giong IMU_Breath (D-79); footprint copy tu IMU_Breath.PcbLib, pad 1/2 cach 7 mm")
two("R301", R("10k"), "MCU_BOOT0", "GND", S, "BOOT0 keo xuong")
P("J301", ("BOOT0 jumper", "PinHeader_1x02_P2.54mm_Vertical", "TBD-stock"), {1: "MCU_BOOT0", 2: "3V3"}, S)
two("R302", R("10k"), "MCU_BOOT1", "GND", S, "PB2/BOOT1 keo xuong")
two("C308", "100n", "3V3", "GND", S, "VBAT (U301.1) noi thang 3V3, khong RTC; dat sat chan 1")
P("Y301", ("8MHz HC-49S THT", "Crystal_HC49-S_Vertical", "TBD-stock"), {1: "MCU_HSE_IN", 2: "MCU_HSE_OUT"}, S,
  "User 04/12 bo cam THT -> HC-49S 2 chan (pho bien, CL thuong 20pF). C=2(CL-Cstray)=2(20-5)=30 -> 27pF gom ma; kiem CL theo ma mua")
two("C309", "27p", "MCU_HSE_IN", "GND", S); two("C310", "27p", "MCU_HSE_OUT", "GND", S)
P("D301", ("LED red 0805", "LED_0805", "TBD-stock"), {1: "MCU_LED_K", 2: "3V3"}, S, "1 K, 2 A (thong nhat pin1=K nhu diode, S6); 3V3-D301-R303-PC13, sink <=3mA (DS5319 tr.33)")
two("R303", R("1k"), "MCU_LED_K", "MCU_LED", S)
# 05/12 UI: 4 nut (canh phai PCB, cot cung SW301) + OLED I2C2. Nut keo xuong GND, pull-up noi MCU, 100nF chong doi
for sw, c, net, fn in (("SW302", "C311", "MCU_BTN_MODE", "MODE"), ("SW303", "C312", "MCU_BTN_UP", "UP"),
                       ("SW304", "C313", "MCU_BTN_DOWN", "DOWN"), ("SW305", "C314", "MCU_BTN_RUN", "RUN/STOP")):
    P(sw, ("RESET nut 3x6x2.5 SMD 2 chan", "SW_SMD_3x6_2pin", "TBD-stock"), {1: net, 2: "GND"}, S, f"Nut {fn}; gom ma SW301")
    two(c, "100n", net, "GND", S, "Chong doi phim (pull-up noi ~40k, tau ~4ms); dat sat nut")
P("J302", ("XH2.54-4P dau duc thang", "XH2.54M-4", "TGIC 513 dau duc thang"), {1: "3V3", 2: "GND", 3: "CM_I2C2_SCL", 4: "CM_I2C2_SDA"}, S,
  "Module OLED 4 chan I2C noi day, thu tu 1 VCC 2 GND 3 SCL 4 SDA nhu IMU D-74 - kiem module khi mua; gom ma J402; addr 0x3C khac INA219")
# 05/12 user bo TP301 (MCO) - luu y de bai yeu cau TP MCO
P("TP302", ("VDDA", "TestPoint_Pad_D1.5mm", "-"), {1: "VDDA"}, S, "S4: dat sau FB301, canh C305")
# 05/12 user bo TP303

# ================= [03]Power (dai 3xx) - K9: XL1509-5.0 + AMS1117-3.3 theo so do user 04/12 =================
S = "02_Power"
# K12 (04/12): BE NGUYEN khoi nguon loadcellcontrol/01_Power.SchDoc (user: "phan nguon cu be nguyen tu file loadcell").
# Symbol+footprint lay tu E:/Altium_Central/00_Projects/loadcellcontrol/loadcellcontrol.IntLib. Ten trong loadcell -> P16:
# KF100->J201 F100->F201 D100->D201 D103->D202 C100->C201 C101->C202 IC100->U201 D102->D204 L100->L201 C103->C204 C102->C205
# D101->D207 C107->C206 C108->C207 D104->D205 U100->U202 C106->C208 C105->C209 D105->D206. Lech co chu dich: 100nF 0805 (gom ma), bo C104 1nF/2kV+CGND (khong vo/lo NPTH), 22uF 35V 5x5.4 (TGIC khong ban 22uF 25V 6.3).
KF = ("KF301-2-V 5.08 2P", "Con 2 KF301 5.08", "KF301-2-V")   # nhu loadcell KF100; gom ma J201/J401/J404/J405 (10A, hop day motor)
SS = ("SS54 SMA", "DO214AC-SMA", "SS54")  # 05/12 gom ma: SS34 -> SS54 SMA (D201/D204/D207)                     # nhu loadcell D100/D101/D102
P("J201", ("DC jack 5.5x2.1 THT 5A", "DC-005-5A-2.0", "TBD-stock"), {1: "VIN_RAW", 2: "GND", 3: "GND"}, S, "User 05/12: KF301 -> jack DC-005 (adapter 12V). 1=tam(+), 2=vo, 3=cong tac (EasyEDA C381116, XKB DC-005-5A-2.0); 2+3 ve GND. Dong chiu jack mua o VN phai >=3A (chua xac minh)")
P("F201", ("MF-MSMF250/16X-2 PTC 2.5A 16V", "FUSER_MF-MSMF250/16X-2", "MF-MSMF250/16X-2"), {1: "VIN_RAW", 2: "VIN_F"}, S, "loadcell F100")
P("D201", SS, {1: "VM_12V", 2: "VIN_F"}, S, "1 K, 2 A; chong nguoc (loadcell D100). K13: doi SS54 SMB vi nam tren duong VM motor (ILIM ~2,9A), SS34 SMA qua nong")
P("D202", ("TVS SMAJ18A", "DO214AC-SMA", "SMAJ18A-13-F"), {1: "VM_12V", 2: "GND"}, S, "1 K, 2 A. Loadcell D103-D105 VE NGUOC (A len rail) -> P16 da dao: K len rail")
P("C201", ("220uF 35V Al SMD 8x10.5", "tu nhom 8 (f)", "TBD-stock"), {1: "VM_12V", 2: "GND"}, S, "1 +, 2 -. loadcell C100 470uF 16V -> K13: 35V vi rail motor bi day len khi ham/dao chieu (TVS ghim ~29V)")
two("C202", "100n", "VM_12V", "GND", S, "loadcell C101")
P("U201", ("XL1509-5.0E1", "SOIC-8_YTS", "XL1509-5.0E1"), {1: "VM_12V", 2: "BUCK_SW", 3: "5V", 4: "GND", 5: "GND", 6: "GND", 7: "GND", 8: "GND"}, S,
  "loadcell IC100. Pin DS tr.2 Table1: 1 VIN 2 OUTPUT(SW) 3 FB 4 ON/OFF(thap=chay) 5-8 GND. FB lay sau cuon cam")
comps[-1].update(manufacturer="XLSEMI", datasheet_url=DS_BUCK)
P("D204", SS, {1: "BUCK_SW", 2: "GND"}, S, "Diode bat (loadcell D102). 1 K, 2 A")
P("L201", ("68uH 3.2A CDRH127", "Cuon Cam 12x12x10", "CDRH127 1280-680"), {1: "BUCK_SW", 2: "5V"}, S, "loadcell L100 68uH 2A, footprint 12x12")
P("C204", ("220uF 35V Al SMD 8x10.5", "tu nhom 8 (f)", "TBD-stock"), {1: "5V", 2: "GND"}, S, "COUT (loadcell C103). 1 +, 2 -")
two("C205", "100n", "5V", "GND", S, "loadcell C102")
P("D207", SS, {1: "5V_LDO_IN", 2: "5V"}, S, "loadcell D101: 5V -> LDO. 1 K, 2 A")
P("C206", ("220uF 35V Al SMD 8x10.5", "tu nhom 8 (f)", "TBD-stock"), {1: "5V_LDO_IN", 2: "GND"}, S, "Cin LDO (loadcell C107 22uF/25V); 1 +, 2 -")
two("C207", "100n", "5V_LDO_IN", "GND", S, "loadcell C108")
P("D205", ("TVS SMAJ5.0A", "DO214AC-SMA", "SMAJ5.0A"), {1: "5V_LDO_IN", 2: "GND"}, S, "loadcell D104 (tren 5V_LDO_IN). 1 K, 2 A")
P("U202", ("AMS1117-3.3", "SOT223", "AMS1117-3.3"), {1: "GND", 2: "3V3_RAW", 3: "5V_LDO_IN", 4: "3V3_RAW"}, S,
  "loadcell U100 (Khue AMS1117 SMD): 1 GND, 2+4(tab) OUT, 3 IN -> N2 xong")
comps[-1].update(manufacturer="XBLW/AMS")
P("C208", ("220uF 35V Al SMD 8x10.5", "tu nhom 8 (f)", "TBD-stock"), {1: "3V3_RAW", 2: "GND"}, S, "Cout LDO (loadcell C106); 1 +, 2 -"); two("C209", "100n", "3V3_RAW", "GND", S, "loadcell C105")
P("D206", ("TVS SMAJ3.3A", "DO214AC-SMA", "SMAJ3.3A"), {1: "3V3_RAW", 2: "GND"}, S, "loadcell D105. TGIC khong ban SMAJ3.3A -> mua noi khac / DNP")
# Load switch 5V_ENC (giu tu Rev 2.2, K5)
P("Q201", ("AO3401A P-MOS", "SOT-23", "AO3401A"), {1: "PWR_ENC_G", 2: "5V", 3: "5V_ENC"}, S, "1 G, 2 S, 3 D (AOS)")
comps[-1].update(manufacturer="AOS", datasheet_url=DS_P)
two("R206", R("100k"), "5V", "PWR_ENC_G", S, "Gate keo len -> mac dinh TAT")
P("Q202", ("S8050 NPN SOT-23", "SOT-23", "S8050 J3Y"), {1: "PWR_ENC_B", 2: "GND", 3: "PWR_ENC_G"}, S, "1 B, 2 E, 3 C (J3Y) - kiem lai khi nhan hang")
two("R207", R("10k"), "PWR_ENC_EN", "PWR_ENC_B", S)
two("R208", R("100k"), "PWR_ENC_B", "GND", S, "Keo xuong: MCU reset -> encoder tat")
P("D203", ("LED red 0805", "LED_0805", "TBD-stock"), {1: "PWR_LED_K", 2: "5V"}, S, "1 K, 2 A. LED nguon tren 5V")
two("R209", R("1k"), "PWR_LED_K", "GND", S)
# 05/12 user bo TP201 (VM_12V) va TP204 (GND) tren [02]Power; giu ten TP202/TP203
for d, n in (("TP202", "5V"), ("TP203", "3V3_RAW")):
    P(d, (n, "TestPoint_Pad_D1.5mm", "-"), {1: n}, S)
P("TP206", ("5V_ENC", "TestPoint_Pad_D1.5mm", "-"), {1: "5V_ENC"}, S, "S4: dat sau Q201 (drain), truoc J402")

# ================= [04]Driver_AFE (dai 4xx) - K8: DRV8871 dung MODULE cam, INA240 giu chip =================
S = "04_Driver_AFE"
P("J403", ("XH2.54-4P dau duc thang", "XH2.54M-4", "TGIC hang rao duc 1x40 798 (be)"), {1: "DRV_IN2", 2: "DRV_IN1", 3: None, 4: "GND"}, S,
  "05/12 theo silk module DRV8871 that: IN2, IN1, VM, GND. Chan 3 = VM cua module -> DE TRONG (No ERC; module lay nguon qua J404 -> cong POWER), CAM noi GND (chap 12V)")
P("J404", KF, {1: "VM_12V", 2: "GND"}, S, "Cap VM cho module DRV (day sang terminal nguon module)")
P("J405", KF, {1: "DRV_OUT1", 2: "DRV_OUT2"}, S, "Nhan OUT1/OUT2 tu terminal motor cua module")
two("R402", R("1k"), "DRV_IN1_R", "DRV_IN1", S, "Noi tiep IN1 (PB13 TIM1_CH1N) -> module"); two("R403", R("1k"), "DRV_IN2_R", "DRV_IN2", S)
P("R404", ("25mR 1% 1W 2512", "R_2512", "TBD-stock"), {1: "DRV_OUT1", 2: "MOT_A"}, S, "Shunt noi tiep motor; Kelvin o layout. User: Shopee co hang")
P("U402", ("INA240A1DR", "SOIC-8_3.9x4.9mm_P1.27mm", "INA240A1DR"), {1: "MOT_A", 2: "GND", 3: "3V3", 4: None, 5: "AFE_IMON_RAW",
  6: "3V3", 7: "GND", 8: "DRV_OUT1"}, S, "SOIC: 1 IN- 2 GND 3 REF2 4 NC 5 OUT 6 VS 7 REF1 8 IN+ (DS tr.3). REF1=GND, REF2=VS -> giua thang (tr.14). 20V/V x 25mR = 0,5V/A, +-3,3A. Shopee ZYKDZ: anh listing SOIC-8 marking I240A1 (user 04/12)")
comps[-1].update(manufacturer="Texas Instruments", datasheet_url=DS_240)
two("C403", "100n", "3V3", "GND", S, "VS 0.1uF (DS tr.23)")
two("R405", R("1k"), "AFE_IMON_RAW", "AFE_IMON", S); two("C404", "1n", "AFE_IMON", "GND", S, "RC loc truoc ADC; INA240 tai dung toi da 1nF (DS tr.5) -> 1nF C0G gom ma C407 (S3)")
two("R406", R("100k"), "VM_12V", "AFE_VM", S, "Chot tam 04/12: 100k/22k (gom ma, thay 330k/68k) -> thang 18,3V; 12V -> 2,16V")
two("R407", R("10k"), "AFE_VM", "GND", S); two("C405", "100n", "AFE_VM", "GND", S)
two("R408", R("10k"), "3V3", "AFE_NTC", S, "Phan ap NTC")
P("J406", ("NTC probe 1x2 (dau do NTC 10k B3950 co day, mua rieng)", "PinHeader_1x02_P2.54mm_Vertical", "TGIC hang rao duc 1x40 798 (be)"), {1: "AFE_NTC", 2: "GND"}, S, "05/12 thay RT401 dan: de yeu cau do nhiet driver/MOSFET -> cam dau do NTC co day, dan len IC module DRV")
two("C406", "100n", "AFE_NTC", "GND", S)
P("J401", KF, {1: "MOT_A", 2: "DRV_OUT2"}, S, "MOTOR - gom ma KF301")
# Header 1x2/1x3/1x5 (J301, J502, J501, J601) = 1 ma: hang rao 1x40 2.54 be theo so chan
P("J402", ("XH2.54-4P dau duc thang", "XH2.54M-4", "TGIC 513 dau duc thang"), {1: "5V_ENC", 2: "ENC_A_IN", 3: "ENC_B_IN", 4: "GND"}, S,
  "Thu tu chan theo JGB37-520 -> doi chieu cap motor that truoc PCB")
two("R409", R("10k"), "5V_ENC", "ENC_A_IN", S); two("R410", R("10k"), "5V_ENC", "ENC_B_IN", S)
two("R411", R("1k"), "ENC_A_IN", "ENC_A", S); two("R412", R("1k"), "ENC_B_IN", "ENC_B", S)
two("C407", "1n", "ENC_A", "GND", S, "RC 1k/1nF fc~160kHz >> tan so encoder"); two("C408", "1n", "ENC_B", "GND", S)
two("C409", "100n", "5V_ENC", "GND", S)
P("TP401", ("AFE_IMON", "TestPoint_Pad_D1.5mm", "-"), {1: "AFE_IMON"}, S)  # 05/12 user bo TP402-TP405
# S5: co khi (khong BOM)
for i in range(4): P(f"H{i+1}", ("Lo M3 NPTH", "MountingHole_3.2mm_M3", "-"), {1: None}, "01_Board", "4 goc, cach mep 3,5mm; NPTH khong noi mass")
# 05/12 user bo FID1/FID2 (han tay, khong PCBA)
# for i in range(2): P(f"FID{i+1}", ("Fiducial", "Fiducial_1mm_Mask2mm", "-"), {1: None}, "01_Board", "2 goc cheo mat Top")

# ================= [05]Comms (dai 5xx) =================
S = "05_Comms"
P("J501", ("SWD 1x5", "PinHeader_1x05_P2.54mm_Vertical", "TBD-stock"), {1: "3V3", 2: "MCU_SWCLK", 3: "GND", 4: "MCU_SWDIO", 5: "MCU_NRST"}, S)
P("J502", ("UART2 1x3", "PinHeader_1x03_P2.54mm_Vertical", "TBD-stock"), {1: "GND", 2: "COMM_UART2_TX", 3: "COMM_UART2_RX"}, S,
  "TX/RX theo phia MCU, silk 'TX(MCU)'; khong dua 3V3")

# ================= [06]Current_Meas (dai 6xx) =================
S = "06_Current_Meas"
P("J601", ("J_IMEAS 1x2 + nap jumper", "PinHeader_1x02_P2.54mm_Vertical", "TBD-stock"), {1: "3V3_RAW", 2: "3V3_PRE"}, S, "PM-01: BOM kem nap jumper 2,54")
P("R601", ("0R1 1% 0.5W 1206", "R_1206", "TBD-stock"), {1: "3V3_PRE", 2: "3V3"}, S, "Shunt INA219, 40mV PGA -> 400mA")
P("U601", ("INA219AIDR", "SOIC-8_3.9x4.9mm_P1.27mm", "INA219AIDR"), {1: "GND", 2: "GND", 3: "CM_I2C2_SDA", 4: "CM_I2C2_SCL",
  5: "3V3_RAW", 6: "GND", 7: "3V3", 8: "3V3_PRE"}, S, "SOIC: 1 A1 2 A0 3 SDA 4 SCL 5 VS 6 GND 7 IN- 8 IN+ (DS tr.3); A0=A1=GND -> 0x40")
comps[-1].update(manufacturer="Texas Instruments", datasheet_url=DS_219)
two("C601", "100n", "3V3_RAW", "GND", S)
two("R602", R("10k"), "3V3", "CM_I2C2_SCL", S); two("R603", R("10k"), "3V3", "CM_I2C2_SDA", S)
P("TP601", ("3V3", "TestPoint_Pad_D1.5mm", "-"), {1: "3V3"}, S)

# ---- part_number = nguon mua shop VN (04/12, reports/vn_stock_raw.txt); gia VND/cai ----
SHOP = {
 "STM32F103C8T6": "TGIC 41664", "INA240A1DR": "Shopee ZYKDZ ~33020 (165101/5c)", "INA219AIDR": "TGIC 29640",
 "XL1509-5.0E1": "TGIC 6270", "AMS1117-3.3": "TGIC XBLW 1710", "AO3401A P-MOS": "TGIC 2772", "S8050 NPN SOT-23": "TGIC J3Y 342",
 "SS34 SMA": "TGIC 2529 570", "SS54 SMB": "TGIC 798", "470uF 35V Al SMD 10x10.5": "TGIC 9054 2280", "TVS SMAJ18A": "TGIC 570", "TVS SMAJ5.0A": "TGIC 570", "TVS SMAJ3.3A": "mua sau - ma nao dung footprint SMA", "MF-MSMF250/16X-2 PTC 2.5A 16V": "TGIC Bourns 3420",
 "68uH 3.2A CDRH127": "TGIC 4284 4104", "22uF 35V Al SMD 5x5.4": "TGIC 798",
 "100nF 50V X7R 0805": "TGIC Samsung 217", "10nF 50V X7R 0805": "TGIC CCTC 217", "1nF 50V C0G 0805": "TGIC Samsung 342",
 "1uF 50V X7R 0805": "TGIC CCTC 399", "10uF 50V X7R 1206": "TGIC CCTC 3822", "27pF 50V C0G 0805": "TGIC Samsung 228",
 "600R@100MHz ferrite": "TGIC Fenghua CBG201209U601T 538", "LED red 0805": "TGIC HTGLED 262", "8MHz HC-49S THT": "TGIC HC-49S (chua kiem gia)",
 "RESET tact 6x6 THT": "TGIC nut 6x6 4 chan (chua kiem gia)", "KF301-2-V 5.08 2P": "TGIC 7864 1710", "ENCODER XH2.54-4P": "TGIC 513 dau duc thang",
 "0R1 1% 0.5W 1206": "TGIC 0.1R 1206 1% 171", "25mR 1% 1W 2512": "Shopee (user xac nhan co)", "NTC 10k B3950 0805": "Shopee (user xac nhan co)",
}
HDR = "TGIC hang rao duc 1x40 798 (be)"
for c in comps:
    v = c["value"]
    if v in SHOP: c["part_number"] = SHOP[v]
    elif v.endswith("1% 0805"): c["part_number"] = "TGIC R0805 1% 95"
    elif c["footprint"].startswith("PinHeader"): c["part_number"] = HDR
    elif c["footprint"].startswith("TestPoint") or c["footprint"].startswith("NetTie"): c["part_number"] = "-"
# ---- kiem trung chan ----
seen = {}
for n, ps in nets.items():
    for p in ps:
        assert p not in seen, f"{p} o ca {seen[p]} va {n}"; seen[p] = n

spec = OrderedDict(
    _note="build_spec P16 Rev 3 (SCH_PLAN.md K1-K9, 04/12/2026). Gom ma BOM; TBD-stock = chua chot ma shop VN.",
    board=OrderedDict(name="P16_Motor", revision="3.0", width_mm=90.0, height_mm=70.0, layers=2, thickness_mm=1.6, copper_oz=1,
                      _note="<=70x90 mm, 4 lo M3, 2 fiducial (de bai 3.4)"),
    power=OrderedDict(inputs=[OrderedDict(name="DC 12V KF301", net="VIN_RAW", voltage_v=12.0, max_current_ma=2500, protection="PTC 2.5A/16V + SS34 + SMAJ18A (nguon theo loadcell)")],
                      rails=[{"net": n, "voltage_v": v} for n, v in (("VM_12V", 11.6), ("5V", 5.0), ("5V_ENC", 5.0), ("3V3_RAW", 3.3), ("3V3", 3.3),
                                                                      ("VDDA", 3.3), ("GND", 0.0))]),
    mcu=OrderedDict(designator="U301", part_number="STM32F103C8T6", mpn="STM32F103C8T6", manufacturer="STMicroelectronics",
                    footprint="LQFP-48_7x7mm_P0.5mm", pin_count=48, vdd_range_v="2.0-3.6", programming_interface="SWD J501 1x5", datasheet_url=DS_STM),
    components=comps,
    pin_to_net=[{"net": n, "pins": ps} for n, ps in sorted(nets.items())],
    bom_extra=[{"item": "Nap jumper 2.54mm", "qty": 2, "for": "J601 (bat buoc), J301"}],
    drc_rules=OrderedDict(min_track_width_mm=0.2, min_clearance_mm=0.2, min_via_diameter_mm=0.6, min_via_hole_mm=0.3, power_track_width_mm=1.0,
                          _note="Theo DESIGN_RULES IMU muc 4; luat rieng net cong suat VM_12V/GND/DRV_OUT*/MOT_A/BUCK_SW"),
)
DNP = {"D205", "D206", "D207", "C304"}  # 05/12 variant Rev3_Build (D207 noi tat 2 pad)
for c in comps:
    if c["designator"] in DNP: c["dnp"] = True
out = Path(__file__).with_name("build_spec.json")
out.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
mp = defaultdict(list)
for c in comps: mp[(c["value"])].append(c["designator"])
NOBOM = ("TP", "H", "FID", "NT")
bom = defaultdict(list)
for c in comps:
    if not c["designator"].startswith(NOBOM) and not c.get("dnp"): bom[(c["value"], c["footprint"], c["part_number"])].append(c["designator"])
lines = [f"{v:40s} x{len(d):2d} {fp:32s} {pn}  [{','.join(d)}]" for (v, fp, pn), d in sorted(bom.items())]
Path(__file__).parent.parent.joinpath("reports", "bom_rev3.txt").write_text(chr(10).join(lines) + chr(10), encoding="utf-8")
nb = sum(len(d) for d in bom.values())
print(f"{len(comps)} linh kien ({nb} co BOM), {len(nets)} net, {len(bom)} ma BOM -> reports/bom_rev3.txt")
