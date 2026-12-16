#pragma once
// Điều khiển motor DC hai vòng: PI dòng (20 kHz) bên trong, PI tốc độ (200 Hz) bên ngoài, tự chỉnh bằng rơ-le.
// C++ thuần, không đụng phần cứng: tools/test_motor.cpp chạy đúng file này với mô hình motor.
#include <math.h>
#include <stdint.h>

class MotorCtrl {
public:
  static constexpr float DT_FAST = 50e-6f;          // 20 kHz
  static constexpr int SLOW_DIV = 100;              // vòng tốc độ mỗi 5 ms
  static constexpr float DT_SLOW = DT_FAST * SLOW_DIV;

  enum Fault : uint8_t { OK, OVERCURRENT, UNDERVOLT, OVERTEMP, ENCODER, DIRECTION, TIMEOUT };

  // --- Cấu hình cho JGB37-520 (BOM). Mọi tốc độ trong file này là của trục động cơ, trước hộp số ---
  float cpr = 44;                // 11 xung x4: số đếm x4 của encoder mỗi vòng trục gắn encoder; âm = encoder đấu ngược A/B
  float iMax = 1.5f;            // A, giới hạn dòng đặt
  float iTrip = 2.5f;           // A, ngắt; thang đo của INA240 trên mạch là +-3,3 A
  float vmMin = 9.0f;           // V
  float tempMax = 85.0f;        // độ C
  float kpI = 3.0f, kiI = 4500.0f;      // V/A, V/(A.s): test ổn định với L 0,5-5 mH, R 1,5-8 ohm
  float kpW = 0.0006f, kiW = 0.003f;    // A/rpm, A/(rpm.s): tạm, thay bằng kết quả tự chỉnh
  float loops = 2;              // 1 = chỉ vòng tốc độ ra thẳng điện áp, để so sánh; có tác dụng từ lần start() sau
  float kpV = 0.001f, kiV = 0.02f;      // V/rpm, V/(rpm.s): vòng tốc độ khi loops = 1

  // --- Lệnh (gọi từ vòng lặp chính) ---
  void start()
  {
    on_ = false;
    single_ = loops < 1.5f;
    uRef_ = 0;
    iInt_ = wInt_ = 0;
    iRef_ = 0;
    rpm_ = 0;
    target_ = 0;
    vSat_ = 0;
    nTrip_ = nUv_ = nHot_ = nSat_ = nLost_ = 0;
    tune_ = IDLE;
    first_ = true;
    fault_ = OK;
    on_ = true;
  }
  void stop() { on_ = false; tune_ = IDLE; iRef_ = 0; }
  void trip(Fault f) { if (on_) { stop(); fault_ = f; } }
  void setRpm(float rpm) { target_ = rpm; }
  void tune(float rpm) { target_ = rpm; tuneOk_ = false; n_ = 0; biasSum_ = 0; biasN_ = 0; tune_ = SETTLE; }

  bool enabled() const { return on_; }
  bool tuning() const { return on_ && tune_ != IDLE; }
  bool tuneOk() const { return tuneOk_; }
  Fault fault() const { return fault_; }
  float rpm() const { return rpm_; }
  float target() const { return target_; }
  float iRef() const { return iRef_; }
  float duty() const { return duty_; }

  // --- Ngắt ADC 20 kHz: dòng (A), điện áp motor (V) -> duty -0,95..0,95 ---
  float fast(float i, float vm)
  {
    if (!on_) { duty_ = 0; return 0; }
    nTrip_ = fabsf(i) > iTrip ? nTrip_ + 1 : 0;
    if (nTrip_ >= 3) {          // 3 mẫu liền = 150 us, bỏ qua gai nhiễu
      trip(OVERCURRENT);
      duty_ = 0;
      return 0;
    }
    const float uMax = 0.95f * vm;
    if (vm != vmLast_) { vmLast_ = vm; invVm_ = 1 / vm; }   // VM chỉ đổi 200 lần/giây, khỏi chia ở mỗi ngắt 20 kHz
    if (single_) return duty_ = fmaxf(-0.95f, fminf(0.95f, uRef_ * invVm_));
    const float e = iRef_ - i;
    float u = kpI * e + iInt_;
    // Chống bão hòa: đã chạm giới hạn thì chỉ tích phân theo chiều kéo ra
    const bool hi = u > uMax, lo = u < -uMax;
    if (!(hi && e > 0) && !(lo && e < 0)) iInt_ += kiI * DT_FAST * e;
    if (hi) u = uMax;
    if (lo) u = -uMax;
    vSat_ = hi ? 1 : lo ? -1 : 0;
    const float d = u * invVm_;
    duty_ = d;
    return d;
  }

  // --- Ngắt timer 200 Hz: bộ đếm encoder, điện áp (V), nhiệt độ (độ C, NAN = chưa cắm đầu dò) ---
  void slow(int16_t count, float vm, float temp)
  {
    if (first_) {
      for (int16_t &h : hist_) h = count;
      first_ = false;
    }
    // Tốc độ = số đếm trong 4 chu kỳ (20 ms) gần nhất; hiệu int16 tự đúng khi bộ đếm tràn
    rpm_ = (int16_t)(count - hist_[k_]) * (60.0f / (4 * DT_SLOW)) / cpr;
    hist_[k_] = count;
    k_ = (k_ + 1) & 3;
    if (!on_) return;

    nUv_ = vm < vmMin ? nUv_ + 1 : 0;
    nHot_ = temp > tempMax ? nHot_ + 1 : 0;
    if (nUv_ >= 10) return trip(UNDERVOLT);
    if (nHot_ >= 10) return trip(OVERTEMP);

    if (single_) uRef_ = speedPi(kpV, kiV, 0.95f * vm);
    else if (tune_ == RELAY) iRef_ = relay();
    else {
      iRef_ = speedPi(kpW, kiW, iMax);
      if (tune_ == SETTLE) settle();
    }
    checkEncoder();
  }

private:
  enum Tune : uint8_t { IDLE, SETTLE, RELAY };

  float speedPi(float kp, float ki, float lim)
  {
    const float e = target_ - rpm_;
    // Phần P chỉ nhận một nửa tốc độ đặt: giảm vọt lố khi đổi tốc độ, không ảnh hưởng chống tải
    const float out = kp * (0.5f * target_ - rpm_) + wInt_;
    const bool hi = out > lim, lo = out < -lim;
    // Ngừng tích phân cả khi vòng dòng đã hết điện áp, nếu không sẽ vọt lố lớn lúc giảm tốc độ đặt
    if (!((hi || vSat_ > 0) && e > 0) && !((lo || vSat_ < 0) && e < 0)) wInt_ += ki * DT_SLOW * e;
    return hi ? lim : lo ? -lim : out;
  }

  // Đang xin dòng tối đa mà trục không nhúc nhích -> đứt encoder hoặc kẹt; quay ngược hẳn -> đảo A/B
  void checkEncoder()
  {
    // Motor trở lớn chạm giới hạn điện áp trước giới hạn dòng, nên phải có thêm luật không dựa vào dòng:
    // 1,5 giây mà chưa quay nổi 100 rpm theo chiều đặt
    const float along = target_ > 0 ? rpm_ : -rpm_;
    nLost_ = fabsf(target_) >= 200 && along < 100 ? nLost_ + 1 : 0;
    if (nLost_ * DT_SLOW >= 1.5f) return trip(along < -300 ? DIRECTION : ENCODER);
    if (fabsf(iRef_) < 0.95f * iMax || iRef_ * satSign_ < 0) nSat_ = 0;
    if (fabsf(iRef_) < 0.95f * iMax) return;
    if (nSat_++ == 0) { satSign_ = iRef_; satRpm_ = rpm_; still_ = 0; }
    if ((rpm_ - satRpm_) * iRef_ < 0 && fabsf(rpm_ - satRpm_) > 300) return trip(DIRECTION);
    still_ = fabsf(rpm_) < 100 ? still_ + 1 : 0;
    if (still_ * DT_SLOW >= 0.5f) trip(ENCODER);
  }

  // Chạy PI 3 giây; trung bình dòng của giây cuối là điểm giữa cho rơ-le
  void settle()
  {
    n_++;
    if (n_ * DT_SLOW > 2) { biasSum_ += iRef_; biasN_++; }
    if (n_ * DT_SLOW < 3) return;
    bias_ = biasSum_ / biasN_;
    d_ = 0.2f * iMax;
    // Trễ lớn hơn 2 nấc phân giải tốc độ và 2 % tốc độ đặt, để nhiễu không làm rơ-le lật
    hyst_ = fmaxf(2 * 60.0f / (4 * DT_SLOW) / fabsf(cpr), 0.02f * fabsf(target_));
    up_ = true;
    cycles_ = -2;               // bỏ 2 chu kỳ đầu
    sumT_ = sumA_ = 0;
    n_ = 0;
    total_ = 0;
    max_ = min_ = rpm_;
    tune_ = RELAY;
  }

  float relay()
  {
    n_++;
    if (++total_ * DT_SLOW > 10) { trip(TIMEOUT); return 0; }
    if (rpm_ > max_) max_ = rpm_;
    if (rpm_ < min_) min_ = rpm_;
    const float e = target_ - rpm_;
    if (up_ && e < -hyst_) up_ = false;
    else if (!up_ && e > hyst_) {
      up_ = true;               // hết một chu kỳ dao động
      if (cycles_ >= 0) { sumT_ += n_ * DT_SLOW; sumA_ += (max_ - min_) / 2; }
      n_ = 0;
      max_ = min_ = rpm_;
      if (++cycles_ == 4) finishTune();
    }
    return bias_ + (up_ ? d_ : -d_);
  }

  // Rơ-le Åström-Hägglund cho biên độ a và chu kỳ Tu. Trong nửa chu kỳ motor tăng/giảm tốc gần như thẳng:
  // a = b.d.(Tu - W)/4, với b là gia tốc trên mỗi ampe (rpm/s/A), W = 20 ms là cửa sổ đo tốc độ.
  // Có b thì đặt băng thông vòng tốc độ W_C, PI: Kp = W_C / b, Ti = 4 / W_C.
  // (Không dùng Ku-Tu trực tiếp: trễ của rơ-le làm Tu dài ra, hệ số tính được quá yếu.)
  void finishTune()
  {
    constexpr float W_C = 20.0f;   // rad/s; trễ tổng ~15 ms nên pha dự trữ còn ~59 độ
    const float tu = sumT_ / 4, a = sumA_ / 4;
    const float b = 4 * a / (d_ * fmaxf(tu - 4 * DT_SLOW, DT_SLOW));
    kpW = W_C / b;
    kiW = kpW * W_C / 4;
    wInt_ = bias_ + 0.5f * kpW * target_;   // chuyển êm: P đang bằng -0,5.kp.target
    tuneOk_ = true;
    tune_ = IDLE;
  }

  volatile bool on_ = false;
  volatile Fault fault_ = OK;
  volatile float iRef_ = 0, target_ = 0, rpm_ = 0, duty_ = 0;
  volatile int8_t vSat_ = 0;
  volatile float uRef_ = 0;
  bool single_ = false;
  float vmLast_ = 0, invVm_ = 0;
  float iInt_ = 0, wInt_ = 0;
  int nTrip_ = 0, nUv_ = 0, nHot_ = 0, nSat_ = 0, still_ = 0, nLost_ = 0;
  float satSign_ = 0, satRpm_ = 0;
  int16_t hist_[4] = {};
  int k_ = 0;
  bool first_ = true;

  volatile Tune tune_ = IDLE;
  volatile bool tuneOk_ = false;
  bool up_ = false;
  int n_ = 0, total_ = 0, cycles_ = 0, biasN_ = 0;
  float bias_ = 0, biasSum_ = 0, d_ = 0, hyst_ = 0, max_ = 0, min_ = 0, sumT_ = 0, sumA_ = 0;
};
