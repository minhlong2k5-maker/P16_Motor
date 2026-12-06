# P16 – Bản làm lại dùng module (đề xuất 04/12, CHƯA chốt với khách)
Kiến trúc: 1 bo đế (carrier PCB) 2 lớp cắm module bằng header; trên bo chỉ giữ phần không có module tốt.

## Chốt trước khi vẽ
1. Hợp đồng mới (thiết kế SCH+PCB, có firmware không, ai chịu rủi ro module khác mô tả).
2. Đề bài gốc (vòng dòng–tốc độ → bắt buộc đo dòng analog nhanh).
3. Động cơ thật: áp, dòng định mức/khởi động, encoder (xung, 5V/3V3), ảnh/link (vd JGB37-520 12V).

## Khối
| Khối | Đề xuất | Ghi chú |
|---|---|---|
| MCU | Blue Pill F103C8 (giữ firmware/pinmap) hoặc Black Pill F401/F411 | Blue Pill VN hay là chip nhái CKS32/APM32 |
| 12→5V | module buck MP1584/LM2596/XL4015 | bỏ lỗi B-02 |
| 3V3 | LDO trên Blue Pill | bỏ J_IMEAS/INA219 nếu đề không bắt buộc |
| Cầu H | module nhận logic 3V3: Cytron MD10C hoặc DRV8871 | KHÔNG L298N; BTS7960 phải kiểm VIH 3V3 |
| Đo dòng | giữ shunt + INA240 trên bo đế (hoặc ACS712-05B nếu chỉ demo) | ACS712 5V, nhiễu |
| OCP | LM393 cửa sổ, VCC = +5V cố định | sửa D-01 |
| VM/OVLO | 330k/68k | sửa D-02 |
| Encoder | header + RC + kéo lên 5V | thứ tự chân theo động cơ thật |
Giữ pinmap: TIM1 PWM PA9/PA10, BKIN PB12, TIM4 enc PB6/PB7, ADC PA0/PA1/PA4.

## Rủi ro
- Thứ tự chân module Shopee đổi theo lô → khách mua module trước, đo rồi mới chốt footprint.
- Mức logic 3V3↔5V giữa MCU và driver.
- Dòng motor về thẳng âm nguồn, không qua GND Blue Pill.

## Thứ tự
Chốt yêu cầu+giá → build_spec.json → SCH → user tự đặt linh kiện, AI kiểm → route (motor bằng region, mass sao) → DRC → Gerber xuất TỪ ALTIUM.
Có thể mở `projects/P16_Module/` khi khách chốt.
