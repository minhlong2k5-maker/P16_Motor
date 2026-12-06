# LIB_MAP — P16 Rev 3 (quét offline 04/12, nguồn: reports/lib_scan.txt)
Không quét lại thư viện: tra file này. Đường dẫn gốc:
- IMU = `E:/claude_altium/hardware/IMU_Breath/IMU_Breath.{SchLib,PcbLib}` (đã dùng thật, đã kiểm ở IMU)
- KHUE = `E:/Altium_Central/01_Libraries/Core_Master/Altium_Lib_by_KhueNguyenCreator.IntLib`
- KM = `E:/Altium_Central/01_Libraries/Core_Master/KM_ALTIUM.IntLib`
- CTY1 = `E:/Altium_Central/01_Libraries/Custom_Source/Cty1.PcbLib`; MYLIB = `.../Custom_Source/My Library.PcbLib`
- P16K = `projects/P16_Motor/work/P16_Lib.{SchLib,PcbLib}` (lib của khách Rev 2.2)
- LC = `E:/Altium_Central/00_Projects/loadcellcontrol/loadcellcontrol.IntLib` (khối nguồn K12 lấy nguyên từ đây)
(`D:\Altium-Libraly-main` trong skill không còn trên máy.)

Lib project (04/12 19:35): `design/P16_Rev3.SchLib` + `design/P16_Rev3_FP.PcbLib` (KHÔNG dùng P16_Rev3.PcbLib — rỗng). Footprint đã đổi tên theo build_spec.

Trạng thái: ✅ dùng luôn (IMU đã kiểm) · 🔍 có, phải đối chiếu DS/đo pad · ❌ không có → import EasyEDA/vẽ.

| Nhóm (designator) | Symbol | Footprint | TT |
|---|---|---|---|
| STM32F103C8T6 (U201) | IMU STM32F103C8T6 | IMU LQFP-48_7x7mm_P0.5mm | ✅ |
| R 0805 (R2xx–R6xx), NTC RT401 | IMU R_0805 | IMU R_0805 | ✅ (RT401 dùng R_0805, đổi Comment) |
| R 1206 0R1 (R601) / R 2512 25mΩ (R404) | IMU R_0805 (symbol) | IMU R_1206 / RES-2512 | ✅ / 🔍 RES-2512 cần pad Kelvin? (hiện 2 pad) |
| C 0805 / C 1206 | IMU C_0805 | IMU C_0805 / CAP-1206 | ✅ |
| FB201 ferrite 0805 | IMU FB_0805 | IMU L_0805 | ✅ |
| LED đỏ 0805 (D201, D303) | IMU LED_0805 | IMU LED_0805 | ✅ (S6: pin1=K — kiểm lại) |
| Header 1x2/1x3/1x4/1x5 (J201,J403,J501,J502,J601) | IMU Conn_1x0N | IMU PinHeader_1x0N_P2.54mm_Vertical | ✅ |
| KF301-2-V 5.08 2P (J301,J401,J404,J405) | LC CON 2 KF301 | LC Con 2 KF301 5.08 | ✅ (loadcell) |
| TestPoint (TP×17) | IMU TestPoint | IMU TestPoint_Pad_D1.5mm | ✅ |
| Fiducial (FID1–2) / Lỗ M3 (H1–4) | — | IMU FIDUCIAL-1MM / MH-M3-3.2MM | ✅ |
| PTC MF-MSMF250/16X-2 (F301) | LC | LC FUSER_MF-MSMF250/16X-2 | ✅ (loadcell) |
| Thạch anh HC-49S (Y201) | IMU Crystal_HC49-SD (đổi tên) | IMU Crystal_THT_HC49_2pin | 🔍 đo bước chân 4,88 mm |
| AO3401A (Q301) / S8050 (Q302) | IMU AO3401A / P16K NPN_SOT23 | IMU SOT-23 | 🔍 thứ tự chân S8050 J3Y (1B 2E 3C) |
| SS34 SMA (D304, D307) | LC DIODE S | LC DO214AC-SMA | ✅ (loadcell) |
| TVS SMAJ18A (D302) / SMAJ5.0A, 3.3A (D305, D306) | LC | LC DO214AC / DIOM5026X229N | 🔍 chiều chân A/K (netlist offline loadcell thấy A lên rail) |
| INA219AIDR (U601) | IMU INA219AIDR | IMU SOIC-8_3.9x4.9mm_P1.27mm | ✅ |
| INA240A1DR (U402) | P16K INA240A1DR | IMU SOIC-8_3.9x4.9mm_P1.27mm | 🔍 chân symbol khách vs DS INA240 tr.3 |
| XL1509-5.0 (U301) | LC XL1509 | LC SOIC-8_YTS | ✅ (loadcell) |
| AMS1117-3.3 (U302) | LC AMS1117 SMD | LC SOT223 | ✅ N2 xong: 1 GND, 2+4 OUT, 3 IN |
| Tact 6x6 THT (SW201) | KHUE "Nut Nhan 4 Chan Cam 6x6" | (trong KHUE) | 🔍 4 pad → spec đang 2 chân |
| XH2.54-4P (J402) | IMU Conn_1x04 | KHUE XH2.54M-4 | 🔍 XH thật bước 2,50 mm |
| Al SMD 22µF 35V 5x5.4 (C306, C308) | LC Tu Nhom | MYLIB CAP-ALU-SMD-5x5.5x1.4 (loadcell dùng 6.3, TGIC không bán) | 🔍 |
| Al SMD 220µF 25V 8x10 (C304) | LC Tu Nhom | LC tu nhom 8 (f) | ✅ (loadcell) |
| Al SMD 470µF 35V 10x10 (C301, K13 motor) | LC Tu Nhom | MYLIB CAP-ALU-SMD-G | 🔍 đo pad đúng 10x10 |
| SS54 SMB (D301, K13 motor) | KM DIODE S | IMU DIODE-SMB | ✅ |
| Cuộn 68µH CDRH127 (L301) | LC CUON CAM SMD | LC Cuon Cam 12x12x10 | ✅ (loadcell; bỏ K11) |
