# BOM P16_Motor Rev 3 — bản chốt cuối trước khi đặt mạch (05/12)

Nguồn: đối chiếu trực tiếp 100% giữa Schematic (`[01]..[06]`), Variant `Rev3_Build`, và `PCB2.PcbDoc` (**94/94 linh kiện khớp hoàn toàn**).
- **Tổng số linh kiện trên PCB:** **94** = **83 linh kiện bắt buộc hàn** (`28` mã) + **4 linh kiện `[Tùy chọn / Đi xin]`** (`D202`, `D205`, `D206`, `C304` — xin được đúng mã thì hàn, không có để trống) + **1 linh kiện `[DNP — Nối tắt]`** (`D207`) + **6 Test Point đồng `[PAD]`** (không mua).
- **Cấu hình đã chốt:** Áp dụng `O1–O7`, `O9`, `O10`; giữ `Q201/Q202` (đóng cắt `5V_ENC`), `U601` (`INA219` đo dòng 3V3), `J302` (`OLED`), `FB301` (ferrite), đồng bộ 3 cổng 4P (`J302/J402/J403`) dùng `XH2.54M-4`, và 4 lỗ góc `MH1–MH4` là **NPTH Ø3.2 mm cách ly GND**.

---

## A. Danh sách đầy đủ trên mạch PCB (94/94 linh kiện — đã đánh dấu `[Tùy chọn / Xin]`, `[DNP]`, `[PAD]`)

### A1. IC / bán dẫn (10 mã bắt buộc + 3 mã TVS `[Tùy chọn / Xin]` + 1 `[DNP]`)
| # | Trạng thái | Mã linh kiện | SL | Footprint | Ref | Gợi ý Mua / Xin | Ghi chú / Nguồn |
|---:|---|---|---:|---|---|---|---|
| 1 | Hàn | `STM32F103C8T6` | 1 | LQFP-48 (7×7 P0.5) | U301 | Mua | TGIC 41664 |
| 2 | Hàn | `XL1509-5.0E1` | 1 | SOIC-8 | U201 | Mua | TGIC 6270 |
| 3 | Hàn | `AMS1117-3.3` | 1 | SOT-223 | U202 | Xin trước / Mua | Hàng phổ thông dễ xin; TGIC XBLW 1710 |
| 4 | Hàn | `INA240A1DR` | 1 | SOIC-8 | U402 | Mua | Shopee ZYKDZ ~33020 |
| 5 | Hàn | `INA219AIDR` | 1 | SOIC-8 | U601 | Mua | TGIC 29640 (đo dòng 3V3, dùng chung I2C2) |
| 6 | Hàn | `AO3401A` P-MOS | 1 | SOT-23 | Q201 | Xin lẻ / Mua | SL 1 con — thử xin lab; TGIC 2772 (đóng cắt `5V_ENC`) |
| 7 | Hàn | `S8050` NPN | 1 | SOT-23 | Q202 | Xin lẻ / Mua | SL 1 con — dễ xin lab; TGIC 342 (kích gate `Q201`) |
| 8 | Hàn | `SS54` **gói SMA** | 2 | DO214AC-SMA | D201, D204 | Xin lẻ / Mua | SL 2 con — mua đúng gói **SMA** (O2) |
| 9 | Hàn | `LED đỏ 0805` | 2 | LED_0805 | D203, D301 | Xin lẻ / Mua | SL 2 con — rất dễ xin lab; TGIC 262 |
| 10 | Hàn | `Thạch anh 8 MHz HC-49S` | 1 | THT (HC-49S) | Y301 | Xin lẻ / Mua | SL 1 con — dễ xin lab; TGIC |
| 29 | **`Tùy chọn (Xin)`** | `TVS SMAJ18A` (SMA) | 1 | DO214AC-SMA | **D202** | Đi xin (ưu tiên) | SL 1 — chống quá áp 12V (~570đ). Không có thì **để trống** *(không nối tắt!)* |
| 30 | **`Tùy chọn (Xin)`** | `TVS SMAJ5.0A` (SMA) | 1 | DO214AC-SMA | **D205** | Đi xin (tùy chọn) | SL 1 — chống quá áp 5V nội bộ. Xin được thì hàn, không có **để trống** *(không nối tắt!)* |
| 31 | **`Tùy chọn (Xin)`** | `TVS SMAJ3.3A` (SMA) | 1 | DO214AC-SMA | **D206** | Đi xin (tùy chọn) | SL 1 — chống quá áp 3.3V nội bộ. Xin được thì hàn, không có **để trống** *(không nối tắt!)* |
| — | **`[DNP]`** | `SS34` *(không mua)* | 1 | DO214AC-SMA | **D207** | KHÔNG MUA | **KHÔNG HÀN DIODE — BẮT BUỘC hàn nối tắt 2 pad** (`5V → 5V_LDO_IN`) |

### A2. Điện trở (5 mã hàn — 0805 chỉ còn 3 giá trị: `1k`, `10k`, `100k`)
| # | Trạng thái | Giá trị | SL | Footprint | Ref | Gợi ý Mua / Xin | Ghi chú |
|---:|---|---|---:|---|---|---|---|
| 11 | Hàn | `1k 1%` | 7 | R_0805 | R209, R303, R402, R403, R405, R411, R412 | Mua / Xin | O5: gộp `100R → 1k` (`ADC_SampleTime ≥ 13.5 cycles`) |
| 12 | Hàn | `10k 1%` | 10 | R_0805 | R207, R301, R302, R304, R407, R408, R409, R410, R602, R603 | Mua / Xin | O4 (`R407` 22k→10k) + O9 (`4.7k → 10k`); giữ `R602/R603` kéo I2C2 |
| 13 | Hàn | `100k 1%` | 3 | R_0805 | R206, R208, R406 | Xin lẻ / Mua | SL 3 con — dễ xin; `R406` chia áp `VM_12V` cùng `R407 = 10k` |
| 14 | Hàn | `0R1 (0.1Ω) 1% 0.5W` | 1 | R_1206 | R601 | Xin lẻ / Mua | SL 1 con — thử xin lab; shunt đo dòng `INA219` |
| 15 | Hàn | `25 mΩ 1% 1W` | 1 | R_2512 | R404 | Đã có | Shunt đo dòng motor — đã có sẵn |

### A3. Tụ điện / cuộn cảm / bảo vệ (8 mã bắt buộc + 1 mã tụ `[Tùy chọn / Xin]`)
| # | Trạng thái | Giá trị | SL | Footprint | Ref | Gợi ý Mua / Xin | Ghi chú |
|---:|---|---|---:|---|---|---|---|
| 16 | Hàn | `100nF 50V X7R` | 19 | C_0805 | C202, C205, C207, C209, C301–C303, C306, C307, C308, C311–C314, C403, C405, C406, C409, C601 | Mua / Xin | O6: `C306` 10nF→100nF |
| 17 | Hàn | `27pF 50V C0G` | 2 | C_0805 | C309, C310 | Xin lẻ / Mua | SL 2 con — thử xin lab (tụ tải 8 MHz; có thể dùng `22pF`) |
| 18 | Hàn | `1nF 50V C0G` | 3 | C_0805 | C404, C407, C408 | Xin lẻ / Mua | SL 3 con — thử xin lab (lọc RC `INA240` & Encoder) |
| 19 | Hàn | `10uF 25V X7R` | 1 | C_0805 | C305 | Xin lẻ / Mua | SL 1 con — dễ xin lab (O10: lọc `VDDA`, dùng `1uF–10uF 0805` đều được) |
| 20 | Hàn | `220uF 35V nhôm SMD` | 4 | 8×10.5 mm | C201, C204, C206, C208 | Mua | O1: dùng chung 1 mã cho cả 4 tụ nhôm 8 mm |
| 21 | Hàn | `68uH 3.2A CDRH127` | 1 | 12×12×10 | L201 | Mua | Cuộn cảm Buck `XL1509` |
| 22 | Hàn | `Ferrite 600R@100MHz` | 1 | L_0805 | FB301 | Xin lẻ / Mua | SL 1 con — thử xin lab (bất đắc dĩ nối `0R` vẫn chạy) |
| 23 | Hàn | `PTC MF-MSMF250/16X-2 (2.5A)` | 1 | 1812 | F201 | Mua | Bảo vệ quá dòng 2.5A |
| 32 | **`Tùy chọn (Xin)`** | `10uF 25V X7R 1206` | 1 | C_1206 | **C304** | Đi xin (tùy chọn) | SL 1 con — xin được `10uF 16V/25V/50V 1206` thì hàn; không có **để trống** |

### A4. Đầu nối / cơ điện / điểm đo (5 mã bắt buộc + 6 `[PAD]`)
| # | Trạng thái | Mã linh kiện | SL | Footprint | Ref | Gợi ý Mua / Xin | Ghi chú |
|---:|---|---|---:|---|---|---|---|
| 24 | Hàn | `Jack DC 5.5×2.1 THT 5A (DC-005)` | 1 | DC-005-5A-2.0 | J201 | Xin lẻ / Mua | SL 1 con — dễ xin lab; nguồn 12V vào |
| 25 | Hàn | `Domino KF301-2P 5.08` | 3 | Con 2 KF301 5.08 | J401, J404, J405 | Xin lẻ / Mua | SL 3 con — dễ xin; `MOTOR`, `DRV_VM`, `DRV_OUT` |
| 26 | Hàn | `XH2.54 4P đực thẳng` | 3 | XH2.54M-4 | J302, J402, J403 | Xin lẻ / Mua | SL 3 con — đồng bộ cả 3 cổng 4P (`OLED`, `ENC`, `DRV_IN`) |
| 27 | Hàn | `Header đực 1×40 2.54 (bẻ)` | 1 thanh | PinHeader 2.54 | J301 (2), J406 (2), J501 (5), J502 (3), J601 (2) | Xin lẻ / Mua | Tổng 14 chân — rất dễ xin |
| 28 | Hàn | `Nút nhấn SMD 3×6×2.5 2 chân` | 5 | SW_SMD_3x6_2pin | SW301–SW305 | Mua / Xin | `RST`, `MODE`, `UP`, `DN`, `RUN` |
| — | **`[PAD]`** | `Test Point Ø1.5 mm` *(pad đồng)* | 6 | TestPoint_Pad_D1.5mm | TP202 (`5V`), TP203 (`3V3_RAW`), TP206 (`5V_ENC`), TP302 (`VDDA`), TP401 (`AFE_IMON`), TP601 (`3V3`) | KHÔNG MUA | Điểm đo có sẵn trên PCB — không cần mua |

---

## B. Tóm tắt Tùy chọn / DNP & Thao tác lắp ráp / Firmware bắt buộc

| Nhóm | Ký hiệu | Thao tác khi hàn mạch |
|---|---|---|
| **`[DNP — Nối tắt]`** | **`D207`** | **KHÔNG HÀN diode — BẮT BUỘC hàn nối tắt 2 pad** bằng đoạn dây đồng/thiếc (`5V → 5V_LDO_IN`) để `AMS1117-3.3` đủ áp dropout |
| **`[Tùy chọn / Đi xin]`** | **`D202`**, **`D205`**, **`D206`**, **`C304`** | **Xin được đúng mã thì hàn; không xin được thì ĐỂ TRỐNG HOÀN TOÀN** *(tuyệt đối không nối tắt!)* |

> **Lưu ý lắp ráp & Firmware:**
> 1. **Nắp jumper `J601` (`IMEAS`) BẮT BUỘC cắm** khi chạy bình thường để cấp nguồn `3V3_RAW → 3V3` qua shunt `R601` (`0.1Ω`).
> 2. **O4 (`R407 = 10k`):** Đổi hệ số nhân đo áp `VM_12V` trong firmware từ `5.55` → **`11.0`** (`(100k + 10k) / 10k`).
> 3. **O5 (`R405 = 1k`):** Đặt `ADC_SampleTime` cho kênh `AFE_IMON` (`PA7`) tối thiểu **`13.5` hoặc `28.5` cycles**.
> 4. **`PB5` (`PWR_ENC_EN`):** Phải kéo mức CAO trong firmware để bật `Q201/Q202` cấp `5V_ENC` cho encoder. `INA219` (`0x40`) và `OLED` (`0x3C`) dùng chung bus `I2C2`.
> 5. **Thứ tự chân `J403` (`DRV_IN`, nhìn từ trái → phải trên bo):** `1 = IN2 (R403)`, `2 = IN1 (R402)`, `3 = NC`, `4 = GND`.

---

## C. Ngoài mạch (module, dây, phụ kiện)
| # | Món | SL | Cắm vào | Ghi chú |
|---:|---|---:|---|---|
| 1 | Module `DRV8871` | 1 | J403 + dây công suất | Đọc `R_ILIM` trên module khi nhận hàng |
| 2 | Động cơ DC 12V có encoder (`JGB37-520`, 6 dây) | 1 | J401 (`MOTOR`), J402 (`ENC`) | Đối chiếu thứ tự dây thực tế |
| 3 | Adapter 12V ≥ 3A, jack 5.5×2.1 | 1 | J201 (`12V IN`) | |
| 4 | Mạch nạp ST-Link V2 (mini) | 1 | J501 (`SWD`) | |
| 5 | USB–UART 3.3V (`CP2102`/`CH340`) | 1 | J502 (`UART`) | Chọn mức 3.3V |
| 6 | Màn hình OLED 0.96" I2C | 1 | J302 (`OLED`) | Kiểm tra đúng thứ tự chân `D-C-G-3V` trước khi cắm! |
| 7 | Đầu dò NTC 10k B3950 có dây | 1 | J406 (`NTC`) | |
| 8 | Nắp jumper 2.54 | 2 | J301 (`BOOT0`), J601 (`IMEAS` — bắt buộc) | |
| 9 | Dây dupont cái–cái 20 cm | 1 bó | ST-Link, UART | |
| 10 | Housing `XH2.54 4P` cái + dây bấm sẵn | 3 | `J402` (`ENC`), `J403` (`DRV_IN`), `J302` (`OLED`) | Đồng bộ 3 cổng dùng chung 1 loại dây XH 4P |
| 11 | Dây điện AWG20 (đỏ/đen) | ~1 m | `J404`, `J405`, `J401` | Dòng motor ≤ 2.9A |
| 12 | Trụ đồng/nhựa M3 + ốc M3 | 4 bộ | `MH1–MH4` | 4 lỗ góc **NPTH Ø3.2 mm cách ly GND** (vòng không đồng Ø5.7 mm) |
