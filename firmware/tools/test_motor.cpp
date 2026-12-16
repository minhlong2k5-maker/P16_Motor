// Chạy bộ điều khiển thật (include/motor_ctrl.h) với mô hình motor DC trên máy tính.
//   g++ -O2 -Wall -Wextra -Iinclude tools/test_motor.cpp -o logs/test_motor.exe && logs/test_motor.exe
// Motor mặc định là giả định; jgb() là motor trong BOM (JGB37-520) theo số liệu người bán. Vẫn quét dải rộng.
#include <stdio.h>
#include <stdlib.h>
#include <algorithm>
#include "motor_ctrl.h"
#include "motor_report.h"

static int bad = 0;
static void check(bool ok, const char *name, float a, const char *unit)
{
  if (!ok) bad++;
  printf("%s %-46s %8.2f %s\n", ok ? "ok " : "SAI", name, a, unit);
}

static float noise() { return (rand() / (float)RAND_MAX - 0.5f) * 2; }

struct Sim {
  float R = 3.0f, L = 2e-3f, K = 0.019f, J = 7.2e-6f, coulomb = 0.002f, load = 0, vm = 12.0f, temp = 30;
  int cpr = 44;
  float encGain = 1;             // 0 = đứt encoder, -1 = đảo A/B
  double theta = 0, encOff = 0;   // double: quay lau ma dung float thi goc bi lam tron, lech toc do 1-2 %
  float i = 0, w = 0, u = 0, iPeak = 0;
  long tick = 0;
  MotorCtrl c;

  Sim() { c.cpr = cpr; }
  float rpm() const { return w * 9.5493f; }

  void step()                    // 1 chu kỳ PWM 50 us
  {
    for (int k = 0; k < 10; k++) {
      const float dt = MotorCtrl::DT_FAST / 10;
      // Ngắt cầu (coast): dòng tắt qua diode, coi như hở mạch
      if (c.enabled()) i += (u - R * i - K * w) / L * dt;
      else i = 0;
      float drive = K * i - load;
      float fr = coulomb;
      if (fabsf(w) < 0.5f && fabsf(drive) < fr) w = 0;
      else w += (drive - (w > 0 ? fr : w < 0 ? -fr : drive > 0 ? fr : -fr)) / J * dt;
      theta += w * dt;
    }
    iPeak = std::max(iPeak, fabsf(i));
    float meas = roundf((i + 0.010f * noise()) / 0.0016f) * 0.0016f;   // nhiễu 10 mA, 1 LSB ADC = 1,6 mA
    float duty = c.fast(meas, vm);
    u = duty * vm;               // tính ở chu kỳ này, có tác dụng từ chu kỳ sau như preload của TIM1
    if (++tick % MotorCtrl::SLOW_DIV == 0)
      c.slow((int16_t)(long)floor((encOff + encGain * theta) / 6.283185307 * cpr), vm, temp);
  }
  void run(float s) { for (long n = lroundf(s / MotorCtrl::DT_FAST); n > 0; n--) step(); }
};

// JGB37-520 12 V, tính từ dòng không tải, dòng kẹt, tốc độ không tải. L và J không ai công bố: giả định.
// 0: bản 1:56, 107 rpm, 60 mA, kẹt 1,2 A (Seeed). 1: bản nhanh ~10000 rpm ở trục động cơ, kẹt 3,5 A.
static void jgb(Sim &s, int kind)
{
  s.J = 4e-6f;
  if (kind == 0) { s.R = 10; s.K = 0.0182f; s.L = 5e-3f; s.coulomb = 0.0011f; }
  else { s.R = 3.4f; s.K = 0.01095f; s.L = 2e-3f; s.coulomb = 0.00175f; }
}

struct Resp { float overshoot, settle, err; };
static Resp stepTo(Sim &s, float target, float secs)
{
  s.c.setRpm(target);
  float peak = 0, settle = 0;
  double sum = 0;
  long n = lroundf(secs / MotorCtrl::DT_FAST), cnt = 0;
  for (long k = 0; k < n; k++) {
    s.step();
    float r = s.rpm() / target;
    peak = std::max(peak, r);
    if (fabsf(r - 1) > 0.03f) settle = k * MotorCtrl::DT_FAST;
    if (k > n * 2 / 3) { sum += r; cnt++; }
  }
  return {(peak - 1) * 100, settle, (float)fabs(sum / cnt - 1) * 100};
}

static void checkStep(const char *name, Resp r, float maxOver = 10)
{
  char b[96];
  snprintf(b, sizeof b, "%s: vot lo", name);
  check(r.overshoot <= maxOver, b, r.overshoot, "%");
  snprintf(b, sizeof b, "%s: xac lap 3%%", name);
  check(r.settle < 1.5f, b, r.settle, "s");
  snprintf(b, sizeof b, "%s: sai so xac lap", name);
  check(r.err <= 1, b, r.err, "%");
}

int main()
{
  srand(1);
  {
    Sim s;
    s.c.start();
    checkStep("0->3000 rpm", stepTo(s, 3000, 3));
    check(s.iPeak < s.c.iMax * 1.2f, "dong dinh khi khoi dong", s.iPeak, "A");
    s.load = 0.008f;
    s.run(0.6f);
    check(fabsf(s.rpm() - 3000) < 90, "them tai 0,42 A, sau 0,6 s", s.rpm(), "rpm");
    s.load = 0;
    s.run(1);
    s.c.setRpm(20000);           // không thể đạt: kiểm bão hòa tích phân
    s.run(3);
    s.c.setRpm(2000);
    s.run(1.0f);
    check(fabsf(s.rpm() - 2000) < 60, "thoat bao hoa, sau 1 s ve 2000", s.rpm(), "rpm");
    check(s.c.fault() == MotorCtrl::OK, "khong bao loi gia", s.c.fault(), "");
    s.c.stop();
    s.run(2);
    check(!s.c.enabled() && fabsf(s.rpm()) < 1, "stop: motor dung", s.rpm(), "rpm");
  }
  {
    Sim s;
    s.c.start();
    checkStep("chieu nghich 0->-3000", stepTo(s, -3000, 3));
    s.c.setRpm(3000);
    s.run(2);
    check(fabsf(s.rpm() - 3000) < 60 && s.c.fault() == MotorCtrl::OK, "dao chieu -3000 -> 3000", s.rpm(), "rpm");
  }

  // Vòng dòng ổn định khi R, L motor khác giả định: khóa rotor, so dòng thật với dòng đặt
  for (float L : {0.5e-3f, 1e-3f, 2e-3f, 5e-3f})
    for (float R : {1.5f, 3.0f, 8.0f}) {
      Sim s;
      s.L = L; s.R = R; s.J = 1;
      s.c.start();
      s.c.setRpm(3000);
      s.run(0.05f);
      float worst = 0;
      for (int k = 0; k < 2000; k++) {
        s.step();
        worst = std::max(worst, fabsf(s.i - std::min(s.c.iRef(), 0.95f * s.vm / R)));
      }
      char b[96];
      snprintf(b, sizeof b, "vong dong L=%.1f mH R=%.1f: lech lon nhat", L * 1e3f, R);
      check(worst < 0.1f, b, worst * 1000, "mA");
    }

  // Tự chỉnh rồi thử bước, quét quán tính và số xung encoder
  for (float J : {3e-6f, 7.2e-6f, 2e-5f, 5e-5f})
    for (int cpr : {44, 400, 2000}) {
      Sim s;
      s.J = J; s.cpr = s.c.cpr = cpr;
      s.c.start();
      s.c.tune(2500);
      float t = 0;
      while (s.c.tuning() && t < 20) { s.run(0.1f); t += 0.1f; }
      char b[96];
      snprintf(b, sizeof b, "J=%.0fe-7 cpr=%d tu chinh", J * 1e7f, cpr);
      check(s.c.tuneOk() && s.c.fault() == MotorCtrl::OK, b, t, "s");
      s.c.stop();
      s.run(6);
      s.c.start();
      checkStep(b, stepTo(s, 3000, 4));
    }

  // Motor thật trong BOM: hai vòng, một vòng, tự chỉnh, và lỗi có sẵn từ lúc khởi động
  for (int kind : {0, 1})
    for (int loops : {2, 1}) {
      char b[96];
      auto name = [&](const char *t) { snprintf(b, sizeof b, "JGB%d %d vong: %s", kind, loops, t); return b; };
      auto make = [&](Sim &s) { jgb(s, kind); s.c.loops = loops; };
      for (float rpm : {1000.0f, 3000.0f, 4500.0f}) {
        Sim s;
        make(s);
        s.c.start();
        char t[24];
        snprintf(t, sizeof t, "%.0f rpm", rpm);
        // một vòng là đối chứng, không đòi đạt chỉ tiêu 10 %
        checkStep(name(t), stepTo(s, rpm, 4), loops == 1 ? 30 : 10);
        check(s.iPeak < (loops == 1 ? s.c.iTrip : s.c.iMax * 1.2f) && s.c.fault() == MotorCtrl::OK, name("dong dinh"), s.iPeak, "A");
      }
      for (float rpm : {600.0f, 3000.0f, -3000.0f}) {
        auto fails = [&](const char *what, MotorCtrl::Fault want, float J, float enc) {
          Sim s;
          make(s);
          s.J = J;
          s.encGain = enc;
          s.c.start();
          s.c.setRpm(rpm);
          s.run(2);
          // một vòng không giới hạn dòng: kẹt trục thì ngắt quá dòng cũng là đúng
          const bool trip = loops == 1 && want == MotorCtrl::ENCODER && s.c.fault() == MotorCtrl::OVERCURRENT;
          check((s.c.fault() == want || trip) && !s.c.enabled(), name(what), s.c.fault(), "");
        };
        fails("ket truc tu dau", MotorCtrl::ENCODER, 1e3f, 1);
        fails("dut encoder tu dau", MotorCtrl::ENCODER, 4e-6f, 0);
        fails("encoder nguoc tu dau", MotorCtrl::DIRECTION, 4e-6f, -1);
      }
      Sim s;
      make(s);
      s.c.start();
      s.c.setRpm(-3000);
      s.run(2);
      s.c.setRpm(3000);
      s.run(2);
      check(fabsf(s.rpm() - 3000) < 60 && s.c.fault() == MotorCtrl::OK, name("dao chieu"), s.rpm(), "rpm");
    }
  for (int kind : {0, 1}) {
    Sim s;
    jgb(s, kind);
    s.c.start();
    s.c.tune(3000);
    s.run(13);
    check(s.c.tuneOk(), "JGB tu chinh", s.c.kpW * 1e6f, "uA/rpm");
    s.c.stop();
    s.run(3);
    s.c.start();
    s.c.setRpm(3000);
    StepMeter m(3000);
    float peak = 0;
    for (int k = 0; k < 800; k++) {
      s.run(MotorCtrl::DT_SLOW);
      m.add(s.c.rpm());
      peak = std::max(peak, s.rpm());
    }
    check(fabsf(m.overshoot() - std::max(0.0f, (peak / 3000 - 1) * 100)) < 2, "StepMeter khop vot lo that", m.overshoot(), "%");
    check(m.settle > 0.02f && m.settle < 1, "StepMeter thoi gian xac lap", m.settle, "s");
  }
  {
    Agreement g;
    for (float d : {1.0f, -1.0f, 2.0f, 2.0f}) g.add(100 + d, 100);
    check(fabsf(g.mae() - 1.5f) < 1e-4f && fabsf(g.bias() - 1) < 1e-4f && fabsf(g.limit() - 1.96f * 1.41421f) < 1e-3f, "MAE, Bland-Altman", g.limit(), "");
  }

  // Bảo vệ
  auto expect = [](const char *name, MotorCtrl::Fault f, void (*setup)(Sim &), float secs) {
    Sim s;
    s.c.start();
    s.c.setRpm(2000);
    s.run(1);
    setup(s);
    s.run(secs);
    check(s.c.fault() == f && !s.c.enabled(), name, s.c.fault(), "");
    s.c.setRpm(2000);
    s.run(0.1f);
    check(!s.c.enabled(), "  van tat khi chua start lai", 0, "");
  };
  expect("dut encoder", MotorCtrl::ENCODER, [](Sim &s) { s.encOff = s.theta; s.encGain = 0; }, 2);
  expect("ket truc", MotorCtrl::ENCODER, [](Sim &s) { s.J = 1e3f; s.w = 0; }, 2);
  expect("sut ap VM", MotorCtrl::UNDERVOLT, [](Sim &s) { s.vm = 7; }, 0.2f);
  expect("qua nhiet", MotorCtrl::OVERTEMP, [](Sim &s) { s.temp = 90; }, 0.2f);
  expect("qua dong (chap motor)", MotorCtrl::OVERCURRENT, [](Sim &s) { s.L = 2e-5f; s.R = 0.2f; }, 0.2f);
  {
    Sim s;
    s.encGain = -1;
    s.c.start();
    s.c.setRpm(2000);
    s.run(1);
    check(s.c.fault() == MotorCtrl::DIRECTION, "encoder dao chieu", s.rpm(), "rpm");
    Sim r;
    r.encGain = -1;
    r.c.cpr = -r.cpr;
    r.c.start();
    r.c.setRpm(2000);
    r.run(2);
    check(r.c.fault() == MotorCtrl::OK && fabsf(-r.c.rpm() + 2000) < 60, "encoder nguoc, sua bang cpr am", r.c.rpm(), "rpm");
    Sim n;
    n.temp = NAN;
    n.c.start();
    n.c.setRpm(2000);
    n.run(1);
    check(n.c.fault() == MotorCtrl::OK, "khong cam NTC van chay", n.rpm(), "rpm");
  }
  printf("%d loi\n", bad);
  return bad != 0;
}
