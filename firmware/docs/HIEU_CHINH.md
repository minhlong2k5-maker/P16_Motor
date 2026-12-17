# Hiệu chỉnh khi mạch thật khác dự đoán
Phần lớn sai khác sửa bằng lệnh UART, không cần nạp lại. Gửi lệnh bằng `.\nap <mạch> --cmd "..."` hoặc terminal 115200.

| Lệnh (cả 3 mạch) | Tác dụng |
|---|---|
| `set` | xem mọi thông số; dấu `*` = khác mặc định trong code |
| `set <tên> <số>` | đổi ngay, mất khi reset |
| `save` | lưu Flash, giữ nguyên khi reset và khi nạp firmware mới |
| `default` | về mặc định trong code (gõ `save` nếu muốn giữ) |
| `stat` | số đo hiện tại |
| `log <giây>` | in số liệu CSV; thêm `--csv ten` để ghi vào `logs/ten.csv` |

## P16: làm đúng thứ tự
Motor trong BOM: JGB37-520 12 V, encoder 11 xung ở **trục động cơ** → `cpr` = 44, đã đặt sẵn. BOM không ghi bản bao nhiêu rpm nên tỉ số hộp số phải đo. `kpw`, `kiw` mặc định là tạm, `tune` sẽ thay.
1. `analog`, `enc`, `motor 20`, `motor -20` đạt hết rồi mới sang bước 2. Kẹp chắc motor, tháo tải.
2. `gear 5` rồi quay tay trục ra đúng 5 vòng. Hộp số quá nặng thì `set gear <tỉ số trên tem>` (bản 107 rpm là 56). Xong `save`.
   Từ đây mọi tốc độ là của **trục ra**. Chưa đặt `gear` thì là trục động cơ (nhanh gấp hàng chục lần).
3. `run <khoảng nửa tốc độ ghi trên tem>`, rồi `stat`, rồi `stop`. `ngat` (phần CPU của ngắt 20 kHz) phải dưới 70 %.
4. `tune <cùng tốc độ đó>`. Xong thì `step` kiểm, ổn thì `save`.

### Số liệu cho báo cáo P16
| Yêu cầu đề tài | Lệnh |
|---|---|
| Vọt lố ≤ 10 %, sai số xác lập ≤ 1 % | `step <rpm>`; đường cong: `.\nap p16 --cmd "step 50 1" --csv b1`, vẽ bằng `phan_tich.py buoc` |
| ≥ 10 điểm tốc độ so máy đo laser, MAE, Bland–Altman | `.\nap p16 --cmd "sweep 100" --csv s1`, gõ số của máy đo từng điểm. Đề tài đòi ≥ 100 cặp: chạy 10 lần, s1..s10 |
| Một vòng và hai vòng | `set loops 1`, `step`; `set loops 2`, `step` |
| Chỉnh tay và tự chỉnh | `set kpw`, `set kiw`, `step`; `tune`, `step` |
| Tổn hao theo tần số PWM | `motor 40 5 60`, rồi 10, 20, 40 thay cho 5; mỗi giây in dòng, VM, rpm, nhiệt độ |
| Thời gian thực thi min/tb/max, jitter | `run <rpm>` rồi `time` |
| Dòng theo chế độ năng lượng | `power` (xem dưới) |
| Dòng so với DMM | `motor 30 20 30` với DMM nối tiếp motor, so cột `I` |

- `step` đo bằng chính encoder 11 xung nên vọt lố có sai số khoảng 1–2 %.
- Mạch không đo dòng vào 12 V: muốn tính hiệu suất phải đo dòng và áp đầu vào bằng DMM.
- Vòng điều khiển luôn chạy 20 kHz; chỉ lệnh `motor` đổi được tần số PWM.
- Không dùng số liệu đã dùng để chỉnh `gear`, `igain` làm số liệu tính sai số: đề tài bắt tách hai tập.

| Triệu chứng | Sửa |
|---|---|
| `motor 20` báo chiều dòng ngược | `set igain -0.5` |
| Báo chiều encoder ngược, hoặc `run` báo ENCODER NGUOC | `set cpr -44` |
| VM lệch đồng hồ đo | `set vdiv` = 11 × (đồng hồ / số báo) |
| Dòng lệch đồng hồ đo | `set igain` = 0,5 × (số báo / đồng hồ) |
| QUA DONG ngay khi chạy, motor rít | giảm `kpi`, `kii` còn một nửa |
| MAT ENCODER | 1,5 giây mà trục chưa quay được: kẹt, đứt dây encoder, hoặc `imax` quá thấp để khởi động |
| Tốc độ lệch đều so với máy đo laser | `set gear` = gear × (số của mạch / máy đo) |
| Không lên nổi tốc độ đặt | quá tốc độ tối đa của motor ở 12 V |
| Tốc độ dao động | giảm `kpw` và `kiw` còn một nửa, hoặc `tune` lại |

Nút: RUN chạy/dừng, UP/DOWN tăng giảm 300 rpm trục động cơ (chia cho `gear`), MODE đổi chiều khi đang dừng. Motor không bao giờ tự chạy khi bật nguồn.

## Số liệu cho báo cáo: phân tích trên máy tính
Chạy ở thư mục firmware, python của máy có numpy, matplotlib.

    python tools/phan_tich.py sosanh logs/s1.csv logs/s2.csv --don-vi rpm --nguong 2
    python tools/phan_tich.py ablation logs/mot_vong.csv logs/hai_vong.csv
    python tools/phan_tich.py buoc logs/mot_vong_b.csv logs/hai_vong_b.csv

`sosanh`: ME, MAE, RMSE, MAPE, hồi quy, Bland–Altman kèm khoảng tin cậy và hình. `ablation`: Wilcoxon, paired t, kích thước hiệu ứng. `--nguong` phải chọn trước khi đo.

## Dòng theo chế độ năng lượng
`power` đo lần lượt run 72 MHz, run 8 MHz, sleep, stop bằng INA219 trên mạch. `power stop 60` giữ một chế độ 60 giây để đo bằng PPK2/DMM ở J_IMEAS; Standby chỉ đo được cách này. Thời gian ngủ chỉ gần đúng.
- Số đo là dòng **cả đường nguồn**: IMU là đường pin (gồm HC-05, thẻ SD, OLED; lệnh tự cho IMU ngủ), P16 là 3V3 (gồm OLED, INA219; không gồm encoder 5V), pH_EC_T là tổng 5V (gồm hai nguồn cách ly, nên ngủ cũng không giảm nhiều).
- INA219 chia nấc 0,1 mA: đừng dùng nó để kết luận dòng Stop/Standby cỡ µA.

