# Báo cáo review P16 Rev 2.2 — Lượt 1
Ngày: 2026-12-04 · Phạm vi: Schematic (đang làm, theo từng sheet) → PCB · Người soát: …
Phương pháp: netlist + ERC tự chạy trong Altium trên bản sao `work/` (không dùng báo cáo của khách), đối chiếu PDF schematic khách xuất (`Outputs/P16_Schematic.pdf`, dạng ảnh), datasheet, firmware `p16_board.h`.
Ký hiệu: 🔴 chí mạng (bắt buộc sửa) · 🟠 cảnh báo (nên sửa) · 🔵 tối ưu. `[DS?]` = chưa có trang datasheet trích dẫn, sẽ bổ sung trước khi gửi khách.

## Tóm tắt (cập nhật theo tiến độ)
| Sheet | Trạng thái | 🔴 | 🟠 | 🔵 |
|---|---|---|---|---|
| 1 Top + toàn dự án | xong | 0 | 0 | 4 |
| 2 Power | xong | 0 | 1 | 3 |
| 3 PowerMonitor | xong | 0 | 1 | 1 |
| 4 MCU | xong | 0 | 0 | 1 |
| 5 IO_Encoder | xong | 0 | 0 | 2 |
| 6 Driver_AFE_OCP | xong | 0 | 2 | 1 |
| **Tổng schematic** | | **0** | **4** | **12** |
| PCB | xong (trừ silk/cơ khí) | 0 | 4 | 4 |
| **Tổng cộng** | | **0** | **8** | **16** |

Còn mở trước khi gửi khách: tra mẫu ≥10 mã BOM; ảnh khoanh đỏ cho mục 🟠. (Mục `[DS?]`: thông số theo tài liệu hãng phổ biến, chưa trích số trang.)

---
## Sheet 1 — Top (P16_Top.SchDoc) + toàn dự án
Đã soát: 5 sheet symbol, tên entry khớp port các sheet con (netlist 68 net, không net trùng tên/tách đôi); ERC tự chạy: 56 mục (8 error, 48 warning), 0 suppressed.

| ID | Mức | Vị trí | Ref/Net | Lỗi | Cách sửa | Ảnh |
|---|---|---|---|---|---|---|
| T-01 | 🔵 | Port nguồn ở 4 sheet con | +3V3, +3V3_AFE, +3V3_RAW, +5V, +5V_SW, VM_12V | ERC còn 8 **error** "Nets with possible connection problems": power pin của U1/U2/U3/U4/U5/U6/U7/U8 nối port đặt kiểu Input/Output. Không sai mạch nhưng ERC không sạch thì lỗi thật dễ bị lẫn. | Đặt I/O Type của các port nguồn = Unspecified (hoặc Passive), chạy lại ERC đến 0 error. | — |
| T-02 | 🔵 | 5 sheet con | +3V3, +5V, +5V_SW, +3V3_AFE, +3V3_RAW, VM_12V | 15 warning "Global power-object scope changes": cùng một rail vừa dùng power port vừa dùng port cùng tên → Altium hạ power port về cục bộ. Kết nối vẫn đúng (đi qua port) nhưng người đọc dễ hiểu là rail toàn cục. | Chọn một kiểu: hoặc chỉ power port (bỏ port/sheet entry nguồn), hoặc chỉ port. | — |
| T-03 | 🔵 | Outputs | P16_Schematic.pdf | PDF schematic là ảnh raster, không tìm/chọn được chữ, phóng to bị vỡ. | Xuất PDF vector từ Altium (Smart PDF/OutJob). | — |
| T-04 | 🔵 | Sheet 3, 4, 5 (cột port 2 bên) | PWR_ENC_EN, PWR_AFE_EN, I2C2_SCL/SDA, UART2_TX/RX, LED_*_N, SW_USER_N… | Nhãn net đè lên chữ trong port; sheet MCU vẽ chiếm ~1/3 khổ giấy nên chữ quá nhỏ khi in A4. | Kéo nhãn ra khỏi thân port; phóng mạch MCU cho đầy khổ. | ảnh: chờ |

## Sheet 2 — Power (P16_Power.SchDoc)
Đã soát (đúng): buck TPS54302 Vout = 0,596 × (1 + 100k/13,5k) = 5,01 V [DS? Vref]; EN 100k/22k → bật ở ≈ 6,7 V [DS? ngưỡng EN]; tụ BOOT 100 nF/16 V; tụ vào C20 10 µF 50 V X7R (mã CL31B106KBHNNNE) + C21 100 nF; tụ ra 2 × 22 µF 10 V + 100 nF; LDO AP2112K 5 V → 3,3 V, tải ước ~60 mA → tỏa ~0,1 W; EN LDO kéo lên +5V qua R30; ngược cực D1 SS54 + TVS D2 SMBJ15A + cầu chì F1.

| ID | Mức | Vị trí | Ref/Net | Lỗi | Cách sửa | Ảnh |
|---|---|---|---|---|---|---|
| P-01 | 🟠 | Đầu vào 12 V | F1 (1812L400DR) | Chưa xác minh được mã 1812L400DR tồn tại ở Littelfuse và định mức áp Vmax. Dòng PTC 1812 dòng ≥ 3 A thường chỉ chịu 6–8 V; PTC dưới định mức áp khi ngắt ở 12 V có thể hỏng/cháy. [DS?] | Chọn PTC có Vmax ≥ 16 V (dư cho xung TVS) và Ihold ≈ 3–4 A, ghi rõ hãng + mã đầy đủ. | ảnh: chờ |
| P-02 | 🔵 | Đầu vào 12 V | D1 SS54, C_VM1, D2 | D1 nối tiếp chặn năng lượng hãm động cơ trả về nguồn: khi giảm tốc/đảo chiều, VM chỉ được giữ bởi C_VM1 470 µF và TVS. Áp kẹp SMBJ15A ~24 V sát định mức 25 V của C_VM1 [DS? SMBJ15A Vc, DRV8871 mục bulk capacitance]. D1 còn tỏa ~1,6 W ở 3 A. | Thay D1 bằng P-MOSFET chống ngược cực, hoặc nâng C_VM1 lên 35 V; firmware hạn chế hãm gấp. | — |
| P-03 | 🔵 | U3 | R30, U3-EN | Dây EN (R30 → U3-3) cắt ngang dây GND của U3/C30 ngay chỗ có ký hiệu GND, nhìn trên bản vẽ dễ hiểu là EN nối GND (netlist thực tế đúng: EN = +5V qua 10k). | Vẽ lại đoạn R30–EN không chồng lên nhánh GND. | ảnh: chờ |
| P-04 | 🔵 | BOM | D1, D2 | BOM chỉ ghi "SS54", "SMBJ15A", không có hãng → nhà lắp ráp tự chọn, thông số Vc/Vf khác nhau giữa các hãng. | Ghi hãng + mã đầy đủ (vd MDD/onsemi…). | — |

## Sheet 3 — PowerMonitor (P16_PowerMonitor.SchDoc)
Đã soát (đúng): INA219 IN+ = +3V3_PRE, IN− = +3V3 (dòng chảy dương), VS = +3V3_RAW, A0 = A1 = GND → 0x40, không trùng địa chỉ; I2C2 kéo lên 4,7k đúng 1 bộ; Q_ENC (AO3401A) + Q_ENC_DRV (MMBT3904) mặc định tắt nhờ R_LS3 100k kéo xuống; Q_AFE mặc định tắt nhờ R_LS4 kéo lên, |VGS| = 3,3 V đủ mở AO3401A [DS✓ AO3401A_AOS.pdf – trang RDS(on)@VGS=−2,5 V, cần ghi số trang]; điểm sao R_GND_PGND, R_GND_AGND 0R 0805 (vị trí đặt kiểm ở phần PCB).

| ID | Mức | Vị trí | Ref/Net | Lỗi | Cách sửa | Ảnh |
|---|---|---|---|---|---|---|
| PM-01 | 🟠 | Góc trên trái | J_IMEAS, +3V3_PRE | J_IMEAS (header 1×2) nằm nối tiếp toàn bộ nguồn +3V3 (+3V3_RAW → J_IMEAS → R_SHUNT_SYS → +3V3) nhưng BOM chỉ có header 61300211121, **không có nắp jumper** → lắp đúng BOM thì MCU không có nguồn. | Thêm nắp jumper 2,54 mm vào BOM (hoặc thay J_IMEAS bằng solder jumper/0R, giữ 2 pad đo). Ghi chú trên silk "JUMPER BẮT BUỘC". | ảnh: chờ |
| PM-02 | 🔵 | Q_AFE, Q_ENC | +3V3_AFE, +5V_SW | Load switch mở cứng (gate nối thẳng, không làm chậm). Ước tính khi Q_AFE mở: ~5 µF phía AFE chia điện tích với ~20 µF của +3V3 → +3V3 sụt tức thời cỡ 0,6 V (ước tính, chưa đo). MCU không reset (POR ~1,9 V) nhưng ADC/INA219 đọc sai lúc đó. | Thêm tụ G–S (vd 10–47 nF) + trở gate để mở chậm; hoặc firmware chỉ đo sau khi rail ổn định (đã có trễ 60 ms). | — |

## Sheet 4 — MCU (P16_MCU.SchDoc)
Đã soát (đúng): 3 × 100 nF + 10 µF trên VDD; VDDA qua ferrite FB1 + 1 µF//10 nF [DS✓ DS5319 Rev18 p77]; VSSA = AGND; HSE 8 MHz CL 18 pF với 2 × 27 pF ≈ 13,5 pF + ký sinh ✓; NRST 10k + 100 nF + nút + SWD; BOOT0 kéo xuống 10k + jumper lên 3V3; BOOT1 kéo xuống; PA13/PA14 chỉ dùng SWD, PA15/PB3/PB4 bỏ trống; LED trên PC13 dòng 1,3 mA < 3 mA [DS✓ p33 note 5]; ADC đúng kênh PA0/PA1/PA4; PWM PA9/PA10 = TIM1_CH2/CH3, PA11 = TIM1_CH4; OCP_FAULT_N → PB12 = TIM1_BKIN; I2C2 PB10/PB11; UART2 PA2/PA3.

| ID | Mức | Vị trí | Ref/Net | Lỗi | Cách sửa | Ảnh |
|---|---|---|---|---|---|---|
| M-01 | 🔵 | Cụm LSE | Y2, C12, C13 | Firmware không bật LSE (không có LSEON/RTC) → Y2 + 2 tụ thừa. Nếu giữ: STM32F1 có LSE dòng nuôi thấp, ST khuyên thạch anh CL thấp; FC-135 bản CL 12,5 pF dễ không dao động [DS? ST AN2867, Epson FC-135]. | Bỏ Y2/C12/C13 (−3 linh kiện), hoặc đổi sang FC-135 CL 7 pF + tụ tính lại. | — |

## Sheet 5 — IO_Encoder (P16_IO_Encoder.SchDoc)
Đã soát (đúng): ENC_A/ENC_B → PB6/PB7 = TIM4_CH1/CH2 (encoder mode), chân FT chịu 5 V [DS✓ DS5319 p32]; kéo lên 4,7k lên +5V_SW + nối tiếp 470R + 1 nF (fc ≈ 340 kHz); mức thấp 5 × 470/(470+4700) ≈ 0,45 V đạt VIL; LED kéo lên 3V3 qua 1k, MCU kéo xuống; nút SW_USER 10k + 100 nF; SWD 3V3/SWDIO/GND/SWCLK/NRST.

| ID | Mức | Vị trí | Ref/Net | Lỗi | Cách sửa | Ảnh |
|---|---|---|---|---|---|---|
| E-01 | 🔵 | J_ENC | ENC_A_IN, ENC_B_IN | Đầu encoder đi dây ra ngoài cạnh dây motor nhưng không có ESD/TVS; thứ tự chân 5V–A–B–GND chưa đối chiếu được với encoder thật (khách chưa gửi ảnh/datasheet). | Thêm diode ESD 5 V (vd mảng TVS 2 kênh) sau R_EA1/R_EB1; khách xác nhận thứ tự chân encoder. | — |
| E-02 | 🔵 | J_UART | UART2_TX, UART2_RX | Nhãn TX/RX theo phía MCU; người cắm USB-UART dễ cắm thẳng TX–TX. | Ghi silk "TX(MCU)→RX" hoặc in sẵn hướng mũi tên. | — |

## Sheet 6 — Driver_AFE_OCP (P16_Driver_AFE_OCP.SchDoc)
Đã soát (đúng): DRV8871 IN1/IN2 qua 100R, kéo xuống PGND 10k → motor tắt khi MCU reset; VM có 100 nF + 10 µF 50 V sát chân; ILIM 20k → ~3,2 A [DS? công thức ILIM]; shunt 25 mΩ 1 W 2512 nối tiếp OUT1 (2,5 A → 0,16 W); INA240A1 (20 V/V) → 0,5 V/A, REF1 = REF2 = 1,65 V qua buffer U7A → đo 2 chiều ±3,3 A; lọc vào 10 Ω + 1 nF, ra 100 Ω + 10 nF; ngưỡng OCP 1,2k/7,5k/1,2k từ 3,3 V → 2,90 V / 0,40 V = ±2,5 A; LM393 cửa sổ, ngõ ra open-collector wired-OR kéo lên 10k → PB12 (TIM1_BKIN, ngắt PWM bằng phần cứng timer); NTC 10k/10k + 100 nF.

| ID | Mức | Vị trí | Ref/Net | Lỗi | Cách sửa | Ảnh |
|---|---|---|---|---|---|---|
| D-01 | 🟠 | Zone 7 – OCP | U8 pin 8, C80, +5V_SW | LM393 lấy nguồn từ **+5V_SW** (rail encoder do PB0 bật/tắt). Rail tắt → U8 mất nguồn, ngõ ra hở, R_OCP_PU kéo OCP_FAULT_N lên = "không lỗi" → bảo vệ ±2,5 A mất mà không báo. Hiện an toàn nhờ firmware bật PB0 trước (main.c:124 – ghi chú khách cũng nêu), tức là an toàn phần cứng đang phụ thuộc firmware. | Cấp U8-8 và C80 từ **+5V** (không qua công tắc). IMON tối đa ~3,3 V vẫn nằm trong dải vào chung VCC−1,5 V = 3,5 V [DS? LM393 VICR]. | ảnh: chờ |
| D-02 | 🟠 | Zone 6 – đo VM | R_VM1 330k, R_VM2 100k, U7B, firmware | Thang đo VM = 3,3 × 4,3 = **14,19 V**, ngưỡng OVLO firmware **14,10 V** (p16_board.h:25,40) → dư 0,6 %. Sai số 2 trở 1 % + VDDA [DS? AP2112K độ chính xác] + MCP6002 ra sát ray [DS? VOH] lớn hơn khoảng dư → OVLO có thể không bao giờ ngắt hoặc ngắt nhầm; VM > 14,19 V thì ADC bão hòa, không biết áp thật (TVS kẹp tới ~24 V). | Đổi R_VM2 = 68k 1 % → thang ≈ 19,3 V (14,1 V ↔ 2,41 V); sửa P16_VM_FULL_SCALE_MV. | ảnh: chờ |
| D-03 | 🔵 | Zone 7 – OCP | U8, IMON_RAW | Comparator không có hồi tiếp trễ (hysteresis) và lấy IMON_RAW chưa lọc (băng thông INA240 ~400 kHz) → gần ngưỡng sẽ dao động/nhảy theo gai PWM. Nếu TIM1_BKIN để chế độ chốt (AOE = 0) thì chỉ gây ngắt nhầm, không nguy hiểm. | Thêm trở hồi tiếp dương (vài trăm k) cho mỗi kênh, hoặc RC nhỏ trên IMON_RAW vào U8; firmware để BKIN chốt. | — |

## PCB (PCB1.PcbDoc + Outputs/Gerber)
Đã soát (đúng):
- **Netlist SCH ↔ PCB (từng chân):** 358/358 chân có mặt ở cả 2 bên; 68/68 net nhiều chân trùng khít tên và thành phần; chân bỏ trống trên SCH cũng không có net trên PCB → PCB dựng đúng theo schematic.
- **Kết nối & khe hở:** 68/68 net nối đủ, 0 vi phạm clearance/mask sliver/lỗ–lỗ (5254 cặp, kiểm lại trong Altium). Luật: clearance 0,152 mm, dây nhỏ nhất 0,18 mm, via 0,3/0,6 mm (vòng 0,15 mm), lỗ–lỗ 0,254 mm → đạt mức tối thiểu JLCPCB.
- **Gerber ↔ PcbDoc:** outline 90 × 70 mm; 212 via, 21 lỗ chân cắm, 4 lỗ M3; toàn bộ pad, via, lỗ khoan và 1972/1972 đoạn dây trùng tọa độ (lệch ≤ 0,005 mm do làm tròn) → Gerber đúng là bản của PcbDoc.
- **Footprint & cực tính:** SOT-23-6 (U2), SOT-23-5 (U3), SOT-23 (Q_AFE/Q_ENC/Q_ENC_DRV), HSOP-8 + EP (U5), LQFP-48 (U1) đánh số chân đúng chiều; vạch cathode D1, D2 nằm phía chân K; dấu "+" C_VM1 phía chân dương; dấu cathode LED đúng; dấu chân 1 U1 đúng góc.
- **Dòng lớn:** VM_12V 1,0–1,2 mm, MOT_N/SHUNT 1,0–1,2 mm (cổ 0,55 mm ngắn ở chân IC), VIN 1,2 mm; các đoạn 0,3 mm của VM_12V chỉ là nhánh tới test point/cầu chia áp. U5 có 9 via tản nhiệt dưới pad EP + 13 via PGND quanh IC.
- **Mass:** 3 vùng đồng PGND/GND/AGND cả 2 mặt, nối qua R_GND_PGND, R_GND_AGND; không thấy mảnh đồng chết (mảnh nào cũng có pad/via/dây cùng net).

| ID | Mức | Vị trí | Ref/Net | Lỗi | Cách sửa | Ảnh |
|---|---|---|---|---|---|---|
| B-01 | 🟠 | Quanh U1 | C1, C3, C6, C7 | Tụ decoupling MCU đặt xa chân: C1 cách VDD_1 (chân 24) **13,1 mm**, C3 cách VDD_3 (chân 48) **14,3 mm**, C6/C7 cách VDDA (chân 9) **10,8/12,5 mm** (C2 đạt: 4,1 mm). Tụ xa = điện cảm dây lớn, mất tác dụng lọc nhiễu cao tần, ADC nhiễu. | Dời mỗi tụ 100 nF sát cặp chân VDD/VSS của nó (≤ 2–3 mm), via GND ngay tại pad tụ; C6/C7 sát chân 8–9. | ảnh: chờ |
| B-02 | 🟠 | Khối buck U2 | C20, C21, L1, R22/R23 | Vòng buck rộng: tụ vào C20 cách chân VIN **5,2 mm**, tụ cao tần C21 **7,5 mm**; L1 cách chân SW 5,4 mm; cầu FB (R23) cách chân FB **11 mm**, dây FB dài ~26 mm. Vòng dòng xung lớn → gai áp trên VIN/SW, nhiễu lan sang analog; FB dài dễ nhiễm nhiễu [DS? TPS54302 mục Layout Guidelines]. | Đặt C21 (100 nF) + C20 sát ngay cặp chân VIN–GND của U2; L1 sát chân SW; R22/R23/C_FF sát chân FB, dây FB tránh xa nút SW. | ảnh: chờ |
| B-03 | 🟠 | Khối DRV8871 U5 | C50, C51, C_VM1 | Tụ VM xa chân: C50 100 nF cách chân VM (5) **7,7 mm**, C51 10 µF **10,5 mm**; tụ bulk C_VM1 470 µF nằm ở đầu vào, cách U5 **46 mm**. Dòng motor PWM 20 kHz đi qua dây dài → gai áp VM, nhất là khi hãm [DS? DRV8871 mục Bulk Capacitance/Layout]. | Đặt 100 nF sát chân VM–PGND (≤ 2 mm); thêm tụ bulk (≥ 47–100 µF/25 V) cạnh U5 hoặc dời C_VM1 về gần U5. | ảnh: chờ |
| B-04 | 🟠 | Toàn project | 141 linh kiện | Liên kết schematic ↔ PCB bị hỏng: PCB lưu đường dẫn linh kiện dạng phẳng (`\KNQUIKRW`) trong khi project phân cấp (Top + 5 sheet) → Altium so khớp **0/141**. Lần đầu khách bấm Update PCB sau khi sửa, Altium sẽ xóa rồi thêm lại toàn bộ linh kiện, mất vị trí đặt và dây đã đi. | Trước khi sửa: Project » Component Links… → Add Pairs Matched By (Designator) → Perform Update → lưu PcbDoc; kiểm lại bằng Design » Update PCB (ECO phải rỗng). Đã thử trên bản sao: 141/141 khớp, đường dẫn thành `\<sheet>\<linh kiện>`, vị trí linh kiện, pad, dây, polygon không đổi. | — |
| B-05 | 🔵 | R_SHUNT_M | SHUNT_P, SHUNT_N | Dây đo (0,25 mm) rẽ ra tại đúng điểm dây dòng lớn đi vào pad, chưa phải Kelvin thật → đo cả sụt áp của pad/thiếc (vài % với shunt 25 mΩ), ngưỡng OCP lệch theo. Dây đo dài ~16 mm tới INA240. | Đưa 2 dây đo ra từ mép trong của pad shunt (phía không có dòng), đi song song sát nhau tới R_CS1/R_CS2. | — |
| B-06 | 🔵 | Y1, Y2, U6 | OSC_IN/OUT, OSC32, C60 | Y1 cách chân OSC 6,9–7,9 mm; Y2 8,1 mm; tụ C60 của INA240 cách chân VS 9,6 mm. | Dời Y1 (+ C10/C11) sát chân 5–6 (≤ 5 mm), C60 sát chân 6 U6. | — |
| B-07 | 🔵 | Outputs | Gerber, PcbDoc | Gerber không do Altium xuất (không có header/thuộc tính X2 của Altium) dù nội dung khớp PcbDoc; PcbDoc còn 1 region kiểu board-cutout trùng khít outline, có thể làm lỗi khi xuất Gerber/3D từ Altium. | Xóa region cutout thừa; xuất lại Gerber + drill bằng OutJob của Altium để file sản xuất truy vết được. | — |
| B-08 | 🔵 | Đường tín hiệu qua khe mass | PWM_IN1/2, IMON_ADC | PWM từ MCU (vùng GND) sang DRV8871 (vùng PGND) cắt qua khe chia mass; dòng hồi phải vòng qua R_GND_PGND ở xa (gần U1) → vòng dòng lớn. | Đặt R_GND_PGND gần đường PWM/gần DRV8871, hoặc cho dây PWM đi trên phần mass liền. | — |

Chưa kiểm ở PCB: silk đè pad / silk–silk, va chạm cơ khí 3D và khoảng cách linh kiện (công cụ chỉ đọc không chạy các luật này); tra mẫu BOM.

## Ghi chú phạm vi
- Review chỉ ra lỗi, không chỉnh file. Không cam kết mạch chạy; thứ tự chân module ngoài chỉ đúng trong phạm vi ảnh/datasheet khách cung cấp.
