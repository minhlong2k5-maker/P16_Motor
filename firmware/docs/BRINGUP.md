# Phiếu test khi mạch về
Làm từng mạch một. Bước nào sai thì dừng ở đó, đừng cắm tiếp.

## Chuẩn bị trước
- ST-Link V2, USB-UART **mức 3,3 V**, dây Dupont cái–cái, đồng hồ đo, nguồn chỉnh được dòng (nếu mượn được).
- Cài driver ST-Link. Cắm ST-Link vào máy rồi chạy `.\nap imu --check`: nếu báo "chip không trả lời" hoặc "không thấy điện áp mạch" thay vì "Không thấy ST-Link" là driver đã chạy.

## Chung cho cả 3 mạch
1. Chưa cấp nguồn, chưa cắm module: soi cầu thiếc chân STM32, đo điện trở từng đường nguồn với GND. Gần 0 ôm là chập, dừng.
2. Cấp nguồn, đo 3V3 (3,2–3,4 V). Chip nóng thì rút ngay.
3. Nối SWD theo bảng chân trong README (hoặc skill `nap-stm32`), nối UART chéo TX/RX.
4. `.\nap <mạch> --register --test`. Chưa cắm module nào thì chỉ cần `chip` và `vdda` OK.
5. Rút nguồn, cắm từng module, cấp lại, chạy `.\nap <mạch> --cmd all`.

**Đầu cắm OLED ngược nhau:** IMU M4 và P16 J302 là `3V3, GND, SCL, SDA`; pH_EC_T J602 là `GND, 3V3, SCL, SDA`. Cắm nhầm là ngược nguồn, hỏng OLED. So chữ in trên module trước khi cắm.

## P16_Motor Rev3
| Lệnh | Kiểm khối | Đạt khi |
|---|---|---|
| `analog` | áp 12 V, điểm 0 INA240, NTC (J406) | 10–13 V; 47–53 %; nhiệt độ phòng |
| `sys` | INA219 (shunt 0,1 ôm, đo rail 3V3), OLED | 3,1–3,5 V |
| `btn` | MODE, UP, DOWN, RUN | |
| `enc` | encoder (J402), quay tay | A và B đều có xung |
| `motor 20`, `motor -20` | DRV8871 + đo dòng + chiều encoder | dòng và encoder cùng dấu với lệnh |

- J601 (J_IMEAS) phải có jumper.
- Chạy `enc` đạt rồi mới thử `motor`. Kẹp chắc motor, tháo tải, bắt đầu từ 20. Motor tự dừng sau 1 giây, tự ngắt khi dòng trên 1,5 A, tối đa 50 %.
- Motor JGB37-520 có 6 dây: 2 dây motor vào J401, 4 dây encoder vào J402 (chân 1 = 5V, 2 và 3 = A/B, 4 = GND). **Màu dây mỗi lô một khác**: dò đúng VCC, GND của encoder theo chữ in trên bo motor trước khi cắm. Đưa 12 V vào encoder là hỏng.
- Ngắt 1,5 A chỉ là phần mềm, không thay được giới hạn dòng (ILIM) của module DRV8871.
- Hệ số đo VM là **11,0** (R406 = 100k, R407 = 10k trên schematic).

## Sau khi mọi khối đạt
Chỉnh motor, hiệu chuẩn pH/EC, chỉnh nhịp thở: làm theo `docs/HIEU_CHINH.md`.

## Kết quả
| Ngày | Mạch | Bo số | Phép thử lỗi | Cách sửa |
|---|---|---|---|---|
