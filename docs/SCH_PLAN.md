# P16 – Kế hoạch schematic Rev 3 (USER ĐÃ DUYỆT K1–K7, 04/12)
Phạm vi đổi: khách đã ký hợp đồng thiết kế lại. Giao đợt 1 = **schematic** (ERC 0, đạt cổng G1 phần nguyên lý).
Đề bài: `docs/brief/Yeu_cau_de_tai_P16.txt` (bản trước khi thầy giảm tải → rút gọn như IMU D-68, giữ mục bắt buộc).
Chuẩn: SCH_STYLE.md + DESIGN_RULES.md của IMU; R/C 0805; designator theo dải trăm/sheet; net xuyên sheet = Port, rail = power port, Top Sheet.

## Sheet (giống IMU)
| File | Nội dung |
|---|---|
| [01]Top_Sheet | sheet symbol + entry |
| [02]MCU | STM32F103C8T6 LQFP48, HSE 8 MHz (không LSE), VDDA ferrite+1µ+10n, NRST 100n+nút, BOOT0 10k+jumper, LED PC13, TP MCO PA8 |
| [03]Power | **Giữ nguyên thiết kế nguồn Rev 2.2** (user 04/12, K6): F1 PTC → D1 SS54 chống ngược → D2 SMBJ15A → bulk; buck TPS54302 12→5 V; LDO AP2112K 5→3V3; + load switch 5V_ENC. Chỉ kiểm lại mã F1 (P-01) và áp tụ bulk ≥ 35 V (P-02) khi làm BOM |
| [04]Driver_AFE | DRV8871 + ILIM, shunt nối tiếp motor + INA240A1 (REF chia đôi nội), chia áp VM 330k/68k, NTC cạnh driver, đầu nối motor + encoder |
| [05]Comms | SWD 1×5 2,54, UART2 1×4, testpoint |
| [06]Current_Meas | J_IMEAS + INA219 trên rail 3V3 (I2C2) |

## Pinmap (giữ theo firmware khách để tái dùng)
PWM IN1/IN2 = PA9/PA10 (TIM1_CH2/CH3); ADC trigger TIM1_CH4 nội; ENC A/B = PB6/PB7 (TIM4, chân FT 5 V); IMON PA0, VM PA1, NTC PA4; I2C2 PB10/PB11; UART2 PA2/PA3; ENC_EN PB0; LED PC13; MCO PA8.

## Điểm đặc thù cần duyệt
Đã duyệt 04/12: K1 INA240A1 (thay INA181 của đề) · K2 INA219 + J_IMEAS trên 3V3 (có nắp jumper trong BOM) · K3 bỏ LM393, OCP = ILIM DRV8871 ~3 A · K4 ~~PGND/GND nối net tie~~ → K10 (04/12): BỎ PGND, chung 1 net GND; user tự chia mảng đồng khi đổ đồng · K11 (04/12): chỉ dùng footprint đã có trong lib — tụ nhôm 470µF→MYLIB CAP-ALU-SMD-G, 22µF→CAP-ALU-SMD-5x5.5x1.4; L301 CDRH127 3,2A→CDRH74 68µH 870mA (TGIC 13722, 2850đ; tải 5V ~0,15 A) footprint IND-7x7mm · **K12 (04/12, thay K9-đề xuất + K11): khối nguồn BÊ NGUYÊN loadcellcontrol/01_Power** (SS34 SMA ×3 gồm D307 trước LDO, 470µF 16V vào/220µF 25V ra 8x10, CDRH127 12x12, KF301, SMAJ5.0A trên 5V_LDO_IN; bỏ C303 10µF). Lệch có chủ đích: 100nF 0805 gom mã, bỏ C104 1nF/2kV+CGND, 22µF 35V 5x5.4 · **K13 (04/12): giữ thay đổi vì motor** — D301 SS54 SMB, C301 470µF 35V 10x10. ~~Cách vẽ: copy nguyên khối từ loadcellcontrol/01_Power.SchDoc~~ → 04/12 đổi sang VẼ TEMPLATE giữ nguyên tô-pô loadcell (symbol loadcell chân A/K không khớp footprint P16 pad 1/2), rồi: đổi designator theo bảng trong gen_build_spec.py, đổi D100→SS54 SMB + C100→470µF 35V, xóa C104 + port CGND, 4 tụ 100nF→0805, 2 tụ 22µF→5x5.4, đổi tên net (12V_SYS→VM_12V, 5V_SYS→5V, 3.3V_BUS→3V3_RAW), thêm load switch 5V_ENC + LED + TP của P16. TRƯỚC khi copy: kiểm chiều chân 3 TVS loadcell (netlist offline thấy A lên rail) · K5 bỏ LSE, Q_AFE, MCP6002, nút user; giữ load switch 5V_ENC · K6 giữ nguồn Rev 2.2 (diode SS54) · K7 motor tham chiếu JGB37-520 12 V encoder Hall.
Quy tắc thêm: **gom mã BOM** (cùng loại → 1 mã, định mức cao hơn vẫn dùng) + **tối ưu giá**.
Nguồn (user 04/12): giữ nguyên giá trị/loại tụ–trở của Rev 2.2 (tụ hóa dán C_VM1 hợp lý); AI chỉ soát và báo nếu sai. Kết quả soát sơ bộ: nhãn BOM C20/C21/C_VM2 ghi 25 V nhưng MPN là 50 V/25 V lẫn lộn → ghi theo MPN; ĐÃ CHỐT 04/12: R23 = 13,3k 1 % E96 (5,08 V); C_VM1 35 V low-ESR, kiểm dòng gợn ≥1,5 A RMS; 100 nF gom 1 mã 50 V; còn chờ datasheet TPS54302/AP2112K để trích trang.

## Duyệt thêm 04/12 (sau đọc datasheet)
R401 ILIM 22k (2,9 A) · bỏ 10k kéo xuống IN · bỏ RC vào INA240 · thạch anh SMD 3225 · encoder 470R→1k, 2 LED cùng mã · C301 đặt sát DRV8871.

## Trình tự
1. Chốt K1–K7 → tải datasheet vào `datasheets/`, kiểm hàng (LCSC + shop VN) → `build_spec.json` + validate.
2. Thư viện: thư viện có sẵn của user → tải sẵn (LCSC/SnapEDA/UL) → vẽ tay; từng symbol, kiểm `lib_get_pin_list`.
3. Từng sheet: template 100 mil → preview PNG → draw → ERC; Top Sheet cuối.
4. Netlist so build_spec, `hw-reviewer` phản biện, ảnh từng khung kiểm chữ đè → user duyệt.

## K8 (user 04/12): DRV8871 dùng MODULE; INA240A1 GIỮ CHIP + shunt 25 mΩ (sửa lại cùng ngày, vì module R100 chỉ đo ~1,65 A một chiều)
- DRV8871 → module DRV8871 3.6A (Shopee ~60–85k, header 4P + 2 terminal xanh). INA240 → module INA240A1 (Shopee 88.185đ, header 6P VCC/GND/GND/OUT/IN-/IN+, shunt R100 có sẵn).
- Rủi ro đã báo user: đề bài dòng 138 cấm board breakout cắm rời — user tự chịu/thoả thuận với khách.
- Hệ quả kỹ thuật cần chốt: shunt R100 × 20 V/V = 2 V/A (REF module chưa rõ, nhiều khả năng nối GND → một chiều, 3,3 V ≈ 1,65 A); ILIM trên module DRV cố định (đọc giá trị R trên module); bỏ U401, R401, U402, R404 và tụ đi kèm khỏi build_spec sau khi chốt.

## K9 (user 04/12): nguồn theo sơ đồ XL1509-5.0 + AMS1117-3.3 (thay K6: TPS54302/AP2112K/SMBJ15A)
- F100 MF-MSMF250/16 → D100 chống ngược → TVS SMAJ18A → 470uF + 100nF → XL1509-5.0 (ON/OFF=GND, FB lấy sau cuộn cảm) → L 68uH + catch diode → 220uF + 100nF = 5V_SYS → AMS1117-3.3 (22uF vào/ra + 100nF) = 3V3.
- Đề xuất của mình (chờ user duyệt): D100/D101/D102 gom 1 mã SS54 SMB (D100 nằm đường motor ~2,9 A → SS34 SMA quá nóng; SS54 SMB còn rẻ hơn SS34 SMB); bỏ D101 (sụt ~0,4 V làm AMS1117 sát dropout); bỏ D104 SMAJ5.0A, D105 SMAJ3.3A (rail nội, dòng rò lớn); bỏ C104 1nF/2kV + CGND (không có vỏ kim loại); 22uF/25V → tụ nhôm SMD 22uF 35V; giữ load switch 5V_ENC (AO3401A+S8050) từ Rev 2.2.
- Cần datasheet XL1509 (pin + cuộn cảm/tụ khuyến nghị) trước khi đưa vào build_spec.
- Áp dụng 04/12 trong gen_build_spec.py: đề xuất 1,2,4,5,6 đã áp; đề xuất 3 KHÔNG áp (user giữ TVS D305/D306 footprint SMA). Tụ ra buck = 470uF (DS XL1509 tr.3).
