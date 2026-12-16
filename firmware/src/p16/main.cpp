// P16_Motor Rev3: điều khiển motor hai vòng + kiểm tra từng khối. Lệnh qua J502 115200, gõ "help" để xem.
// Motor chỉ chạy khi có lệnh run / tune / motor hoặc bấm nút RUN; bật nguồn không bao giờ tự chạy.
#include "motor_hw.h"
#include "motor_report.h"
#include "params.h"

static TwoWire busSys(PIN_CM_I2C2_SDA, PIN_CM_I2C2_SCL);

static const float R_SHUNT = 0.1f;                 // R601, đo dòng rail 3V3
static const int MOTOR_MAX_PCT = 50;
static const float MOTOR_MAX_AMP = 1.5f;

static float readVm() { return readPinVolt(PIN_AFE_VM) * hwVmDiv; }

static void testAnalog(const char *)
{
  hwRelease();
  float vm = readVm();
  report(vm > 10.0f && vm < 13.0f, "vm", vm, " V (adapter 12 V, can 10-13)");

  float zero = adcAvg(PIN_AFE_IMON) / 4095.0f;     // motor đứng yên: INA240 phải ở giữa nguồn
  report(fabsf(zero - 0.5f) < 0.03f, "ina240", "diem 0 = ", zero * 100, " % nguon (can 47-53)");

  float t = ntcCelsius(adcAvg(PIN_AFE_NTC));
  report(t > 0 && t < 60, "ntc", t, " do C (nan hoac rat am = chua cam dau do J406)");
}

static bool screenReady;
static uint32_t screenRetry;

static void testSys(const char *)
{
  screenReady = false;                         // màn hình đo tự mở lại bus và vẽ lại sau 5 giây
  hwRelease();
  if (!i2cStart(busSys, PIN_CM_I2C2_SDA, PIN_CM_I2C2_SCL, "i2c2")) return;
  float v, a;
  if (readIna219(busSys, R_SHUNT, v, a))
    report(v > 3.1f && v < 3.5f && a > 0, "ina219", "3V3=", v, " V  I=", a * 1000, " mA");
  else report(false, "ina219", "khong tra loi o 0x40");
  testOled(busSys);
  screenRetry = millis() | 1;
}

static void testEnc(const char *)
{
  hwRelease();
  encoderStart();
  Dbg.println("Quay truc motor bang tay ~1 vong trong 10 giay...");
  bool aSeen[2] = {}, bSeen[2] = {};
  for (uint32_t t0 = millis(); millis() - t0 < 10000;) {
    aSeen[digitalRead(PIN_ENC_A)] = true;
    bSeen[digitalRead(PIN_ENC_B)] = true;
  }
  int count = (int16_t)TIM4->CNT;
  bool a = aSeen[0] && aSeen[1], b = bSeen[0] && bSeen[1];
  report(a, "enc A", a ? "co xung" : "dung im");
  report(b, "enc B", b ? "co xung" : "dung im");
  report(abs(count) > 10, "enc dem", count, " xung (x4)");
}

// Số thứ n (từ 0) trong chuỗi tham số, không có thì lấy mặc định
static float argNum(const char *arg, int n, float none)
{
  while (*arg == ' ') arg++;
  while (n-- && arg) { arg = strchr(arg, ' '); while (arg && *arg == ' ') arg++; }
  return arg && *arg ? parseNum(arg) : none;
}

// Cộng dồn số đếm encoder khi không chạy ngắt 200 Hz; phải gọi trước khi TIM4 đi quá 32767 xung
static int32_t encTotal;
static void encPoll() { encTotal += (int16_t)((uint16_t)TIM4->CNT - (uint16_t)encTotal); }

// motor <%> [kHz] [giây]: duty cố định, không điều khiển. Dùng để thử chiều quay và đo tổn hao theo tần số PWM.
static void runMotor(const char *arg)
{
  hwRelease();
  const int pct = argNum(arg, 0, 0);
  const float khz = argNum(arg, 1, 20), secs = argNum(arg, 2, 1);
  if (pct == 0 || abs(pct) > MOTOR_MAX_PCT || khz < 1 || khz > 50 || secs < 1 || secs > 600) {
    Dbg.println("Cach dung: motor 20 | motor -20 | motor 40 5 60 (40 %, 5 kHz, 60 giay). Toi da 50 %. Ke chac motor truoc.");
    return;
  }
  if (readVm() < 9.0f) {
    report(false, "motor", "VM duoi 9 V, khong chay");
    return;
  }
  flushInput();
  encoderStart();
  encTotal = 0;
  motorOff();
  delay(200);
  const float zero = readPinVolt(PIN_AFE_IMON, 256);

  // Cùng kiểu băm với vòng điều khiển: một chân giữ cao, chân kia thấp = cấp điện, cao = hãm
  const uint32_t high = pct > 0 ? PIN_DRV_IN1_R : PIN_DRV_IN2_R, chop = pct > 0 ? PIN_DRV_IN2_R : PIN_DRV_IN1_R;
  const uint32_t channel = pct > 0 ? 2 : 1;        // PB13 = TIM1_CH1N, PB14 = TIM1_CH2N
  HardwareTimer tim(TIM1);
  digitalWrite(high, HIGH);
  tim.setPWM(channel, chop, khz * 1000, 100);

  float peak = 0, sum = 0, speed = 0, mean = 0;
  int n = 0, sec = 0;
  int32_t lastCount = 0;
  const char *why = nullptr;
  const uint32_t t0 = millis();
  for (uint32_t t = 0; !why && t < secs * 1000; t = millis() - t0) {
    const float duty = abs(pct) / 100.0f * min(1.0f, t / 500.0f);   // tăng dần trong 0,5 giây
    tim.setCaptureCompare(channel, (1 - duty) * 4095, RESOLUTION_12B_COMPARE_FORMAT);
    const float amp = (readPinVolt(PIN_AFE_IMON, 64) - zero) / hwAmpGain;
    encPoll();
    sum += amp;
    n++;
    if (fabsf(amp) > fabsf(peak)) peak = amp;
    if (fabsf(amp) > MOTOR_MAX_AMP) why = "DA NGAT: qua dong";
    if (Dbg.available()) why = "dung theo yeu cau";
    if ((int)(t / 1000) == sec && t + 20 < secs * 1000) continue;
    sec = t / 1000;                                // mỗi giây và lúc sắp hết giờ: chốt số trung bình
    mean = sum / n;
    speed = (encTotal - lastCount) / ctrl.cpr;
    const float temp = ntcCelsius(adcAvg(PIN_AFE_NTC));
    if (secs > 1 && n > 10) {
      Dbg.print("t="); Dbg.print(sec); Dbg.print(" I="); Dbg.print(mean, 3); Dbg.print(" A VM="); Dbg.print(readVm());
      Dbg.print(" V truc dong co="); Dbg.print(speed * 60, 0); Dbg.print(" rpm T="); Dbg.println(temp, 1);
    }
    if (temp > ctrl.tempMax) why = "DA NGAT: qua nhiet";
    if (t + 20 >= secs * 1000) break;
    lastCount = encTotal;
    sum = n = 0;
  }
  tim.pause();
  motorOff();
  encPoll();

  if (why) {
    report(false, "motor", why, ", dinh ", peak, " A");
    return;
  }
  report(true, "motor", "dong ", mean, " A, dinh ", peak, " A, encoder ", encTotal, " xung");
  const bool ampOk = (mean > 0) == (pct > 0), encOk = (encTotal * ctrl.cpr > 0) == (pct > 0), moved = abs(encTotal) > 10;
  report(ampOk, "chieu dong", ampOk ? "dung" : "nguoc: go set igain -0.5");
  report(moved && encOk, "chieu encoder", !moved ? "khong co xung" : encOk ? "dung" : "nguoc: go set cpr -44");
}

static void testBtn(const char *)
{
  hwRelease();
  static const uint32_t pins[] = {PIN_MCU_BTN_MODE, PIN_MCU_BTN_UP, PIN_MCU_BTN_DOWN, PIN_MCU_BTN_RUN};
  static const char *const names[] = {"nut MODE", "nut UP", "nut DOWN", "nut RUN"};
  watchButtons(pins, names, 4, LOW);
}

static void testVddaP16(const char *arg) { hwRelease(); testVdda(arg); }

// ---------- Điều khiển hai vòng ----------
// ctrl tính theo trục động cơ; mọi số người dùng gõ và thấy là của trục ra = trục động cơ / gear
static const float RPM_MAX = 12000;                // trục động cơ
static float gear = 1;
static float target = 3000;                        // thông số "rpm": tốc độ khi bấm nút RUN

static float outRpm() { return ctrl.rpm() / gear; }
static float turns(int32_t count) { return count / ctrl.cpr / gear; }

static const char *stateName()
{
  static const char *const F[] = {"", "QUA DONG", "SUT AP VM", "QUA NHIET", "MAT ENCODER", "ENCODER NGUOC", "QUA THOI GIAN"};
  if (ctrl.fault() != MotorCtrl::OK) return F[ctrl.fault()];
  return ctrl.tuning() ? "TU CHINH" : ctrl.enabled() ? "DANG CHAY" : "DUNG";
}

static bool startAt(float rpm)
{
  if (!ctrl.enabled()) {
    const char *why = hwStart();
    if (why) {
      report(false, "run", why);
      return false;
    }
  }
  target = rpm;
  ctrl.setRpm(rpm * gear);
  return true;
}

static bool parseRpm(const char *arg, float &rpm)
{
  rpm = parseNum(arg);
  if (rpm != 0 && fabsf(rpm * gear) <= RPM_MAX) return true;
  report(false, "rpm", "can toc do truc ra khac 0, toi da ", RPM_MAX / gear);
  return false;
}

static void cmdStat(const char *)
{
  report(ctrl.fault() == MotorCtrl::OK, "stat", stateName(), " dat=", ctrl.target() / gear, " rpm=", outRpm(), " I=", hwAmp(),
         " A VM=", hwVm(), " V T=", hwTemp(), " C ngat=", hwTiming(false).max * 100.0f * 20000 / SystemCoreClock, "% CPU");
}

static void cmdRun(const char *arg)
{
  float rpm;
  if (parseRpm(arg, rpm) && startAt(rpm)) report(true, "run", rpm, gear == 1 ? " rpm o TRUC DONG CO (chua dat gear), go stop de dung" : " rpm o truc ra, go stop de dung");
}

static void cmdStop(const char *)
{
  hwRelease();
  report(true, "stop", "da dung");
}

static void cmdTune(const char *arg)
{
  float rpm;
  if (ctrl.loops < 1.5f) {
    report(false, "tune", "chi tu chinh khi hai vong: go set loops 2");
    return;
  }
  if (!parseRpm(arg, rpm) || !startAt(rpm)) return;
  flushInput();
  ctrl.tune(rpm * gear);
  Dbg.println("Tu chinh, toi da 13 giay...");
  while (ctrl.tuning()) {
    hwAlive();
    if (Dbg.available()) hwRelease();              // gõ phím bất kỳ để dừng
  }
  const bool ok = ctrl.tuneOk() && ctrl.fault() == MotorCtrl::OK;
  hwRelease();
  report(ok, "tune", ok ? "xong, da dung motor. Thu run, chay tot thi go save" : stateName());
  cmdStat("");
}

static void cmdLog(const char *arg)
{
  const uint32_t ms = constrain(parseNum(arg), 1, 60) * 1000;
  flushInput();
  Dbg.println("ms,rpm_dat,rpm,A_dat,A,VM,duty");
  const uint32_t t0 = millis();
  for (uint32_t next = 0; next < ms && !Dbg.available(); next += 20) {
    while (millis() - t0 < next) {}
    hwAlive();
    const float v[] = {ctrl.target() / gear, outRpm(), ctrl.iRef(), hwAmp(), hwVm(), ctrl.duty()};
    Dbg.print(millis() - t0);
    for (float x : v) { Dbg.print(','); Dbg.print(x, 3); }
    Dbg.println();
  }
}

// Quay tay trục ra đúng N vòng -> tính tỉ số hộp số. Tự kết thúc khi trục đứng yên 3 giây.
static void cmdGear(const char *arg)
{
  const float n = argNum(arg, 0, 0);
  if (n < 1 || n > 50) {
    Dbg.println("Cach dung: gear 5 roi quay tay truc ra dung 5 vong. Truc nang khong quay duoc thi set gear <ti so in tren tem>.");
    return;
  }
  hwRelease();
  encoderStart();
  encTotal = 0;
  Dbg.println("Quay truc ra, xong thi de yen 3 giay...");
  int32_t before = 0;
  const uint32_t t0 = millis();
  for (uint32_t moved = t0; millis() - t0 < 60000 && (abs(encTotal) < 20 || millis() - moved < 3000);) {
    encPoll();
    if (abs(encTotal - before) > 2) { before = encTotal; moved = millis(); }
  }
  const float g = fabsf(encTotal / ctrl.cpr / n);
  if (g < 1 || g > 1000) {
    report(false, "gear", "dem duoc ", encTotal, " xung, khong hop ly");
    return;
  }
  target *= gear / g;
  gear = g;
  report(true, "gear", "1:", g, " (", encTotal, " xung). So voi tem motor, go save de luu");
}

// ---------- Đo cho báo cáo ----------
static bool startFromRest(float rpm)               // hwStart() đòi trục đứng yên, chờ motor trôi hết đà
{
  hwRelease();
  encoderStart();
  encTotal = 0;
  int32_t before = 0;
  for (uint32_t t0 = millis(), still = t0; millis() - t0 < 10000 && millis() - still < 300;) {
    encPoll();
    if (encTotal != before) { before = encTotal; still = millis(); }
  }
  return startAt(rpm);
}

static void cmdStep(const char *arg)
{
  float rpm;
  const bool curve = argNum(arg, 1, 0) != 0;       // step <rpm> 1: in cả đường cong, 200 dòng/giây
  if (!parseRpm(arg, rpm)) return;
  if (curve) Dbg.println("ms,rpm_dat,rpm,A");
  if (!startFromRest(rpm)) return;
  StepMeter m(rpm);
  const uint32_t t0 = millis();
  int32_t c = 0;
  uint32_t tc = 0;
  float peak = 0;
  for (uint32_t next = 5; next <= 4000; next += 5) {
    while (millis() - t0 < next) {}
    hwAlive();
    m.add(outRpm());
    peak = max(peak, fabsf(hwAmp()));
    if (curve) {
      Dbg.print(next); Dbg.print(','); Dbg.print(rpm, 1); Dbg.print(','); Dbg.print(outRpm(), 1); Dbg.print(','); Dbg.println(hwAmp(), 2);
    }
    if (next == 2500) { c = hwCount(); tc = micros(); }
  }
  const float mean = turns(hwCount() - c) * 60e6f / (micros() - tc), err = fabsf(mean / rpm - 1) * 100;
  const bool alive = ctrl.enabled();
  if (!alive) report(false, "step", stateName());
  hwRelease();
  if (!alive) return;
  Dbg.print(ctrl.loops < 1.5f ? "MOT vong, kpv=" : "HAI vong, kpw=");
  Dbg.print(ctrl.loops < 1.5f ? ctrl.kpV : ctrl.kpW, 6);
  Dbg.print(" ki=");
  Dbg.println(ctrl.loops < 1.5f ? ctrl.kiV : ctrl.kiW, 6);
  report(m.overshoot() <= 10, "vot lo", m.overshoot(), " % (dat <= 10)");
  report(m.settle < 4, "xac lap 5 %", m.settle, " s, dong dinh ", peak, " A");
  report(err <= 1, "sai so xac lap", err, " % (dat <= 1)");
}

// 10 điểm tốc độ, mỗi điểm người đo gõ số trên máy đo laser -> MAE, Bland–Altman
static void cmdSweep(const char *arg)
{
  static const int N = 10;
  float top;
  if (!parseRpm(arg, top) || !startFromRest(top / N)) return;
  flushInput();
  Dbg.println("Doi may do laser on dinh, go so do (rpm, so duong) roi Enter. Go x de dung.");
  Dbg.println("ms,mach,maydo");
  Agreement g;
  for (int k = 1; k <= N && ctrl.enabled(); k++) {
    ctrl.setRpm(top * k / N * gear);
    for (uint32_t t0 = millis(); millis() - t0 < 3000;) hwAlive();
    const int32_t c = hwCount();
    const uint32_t t0 = millis();
    Dbg.print("diem "); Dbg.print(k); Dbg.print("/10 dat "); Dbg.println(top * k / N);
    float ref;
    if (!askNumber(ref, [] { hwAlive(); return ctrl.enabled(); })) break;
    const float board = fabsf(turns(hwCount() - c) * 60e3f / (millis() - t0));   // trung bình từ lúc ổn định đến lúc gõ xong
    g.add(board, ref);
    Dbg.print(millis()); Dbg.print(','); Dbg.print(board, 3); Dbg.print(','); Dbg.println(ref, 3);
  }
  if (ctrl.fault() != MotorCtrl::OK) report(false, "sweep", stateName());
  hwRelease();
  report(g.n == N, "sweep", g.n, " diem, MAE=", g.mae(), " rpm, lech TB=", g.bias(), ", gioi han 95%=", g.bias() - g.limit(), " .. ", g.bias() + g.limit());
}

static void cmdTime(const char *)
{
  if (!ctrl.enabled()) {
    report(false, "time", "motor phai dang chay: go run truoc");
    return;
  }
  hwTiming(true);
  for (uint32_t t0 = millis(); millis() - t0 < 2000;) hwAlive();
  const HwTiming t = hwTiming(false);
  const float us = 1e6f / SystemCoreClock;
  report(t.max * us < 35, "ngat 20 kHz", "min ", t.min * us, " / tb ", (float)t.sum / t.n * us, " / max ", t.max * us, " us (chu ky 50 us, can duoi 35)");
  report(true, "jitter vao ngat", t.gapMin * us, " .. ", t.gapMax * us, " us. Mau dong do TIM1 kich bang phan cung, khong bi jitter nay");
}

static void cmdPower(const char *arg)
{
  hwRelease();
  digitalWrite(PIN_PWR_ENC_EN, LOW);
  screenReady = false;
  if (!i2cStart(busSys, PIN_CM_I2C2_SDA, PIN_CM_I2C2_SCL, "i2c2")) return;
  powerCommand(arg, busSys, R_SHUNT);
  screenRetry = millis() | 1;
}

// ---------- Nút và màn hình ----------
static void pollButtons()
{
  static uint32_t last;
  static uint8_t h[4] = {0xFF, 0xFF, 0xFF, 0xFF};         // nút bị giữ lúc bật nguồn không tính là nhấn
  if (millis() - last < 10) return;
  last = millis();
  const bool run = pressed(PIN_MCU_BTN_RUN, LOW, h[0]), up = pressed(PIN_MCU_BTN_UP, LOW, h[1]), down = pressed(PIN_MCU_BTN_DOWN, LOW, h[2]);
  const bool mode = pressed(PIN_MCU_BTN_MODE, LOW, h[3]);
  if (run) ctrl.enabled() ? hwRelease() : (void)startAt(target);
  if (mode && !ctrl.enabled()) target = -target;   // đổi chiều quay, chỉ khi motor đang dừng
  if (up || down) {                                // tăng/giảm độ lớn, giữ chiều
    const float step = max(1.0f, roundf(300 / gear)), size = constrain(fabsf(target) + (up ? step : -step), step, RPM_MAX / gear);
    target = target < 0 ? -size : size;
    if (ctrl.enabled()) ctrl.setRpm(target * gear);
  }
}

static void pollScreen()
{
  static uint32_t last;
  static uint8_t row;
  if (!screenReady) {
    if (screenRetry && millis() - screenRetry < 5000) return;  // chưa cắm OLED: thử lại mỗi 5 giây
    screenRetry = millis() | 1;
    if (!i2cStart(busSys, PIN_CM_I2C2_SDA, PIN_CM_I2C2_SCL, nullptr)) return;
    busSys.setClock(400000);
    screenReady = oledInit(busSys);
    return;
  }
  if (millis() - last < 60) return;                // mỗi lần vẽ một dòng để không giữ vòng lặp lâu
  last = millis();
  char s[24];
  auto fmt = [](char *out, size_t n, const char *form, float v) {   // một số lẻ; snprintf bản gọn không in được %f
    const int d = lroundf(fabsf(v) * 10);
    snprintf(out, n, form, v < 0 && d ? "-" : "", d / 10, d % 10);
  };
  switch (row) {
    case 0: {
      // Trung bình giữa hai lần vẽ (~0,25 giây) để số không nhảy theo nấc encoder
      static int32_t c0;
      static uint32_t t0;
      const int32_t c = hwCount();
      const float rpm = ctrl.enabled() && millis() != t0 ? turns(c - c0) * 60e3f / (millis() - t0) : 0;
      c0 = c;
      t0 = millis();
      if (gear < 10) snprintf(s, sizeof s, "%d RPM", (int)lroundf(rpm));
      else fmt(s, sizeof s, "%s%d.%d RPM", rpm);
      oledLine(busSys, 0, s, true);
      break;
    }
    case 1: fmt(s, sizeof s, "DAT %s%d.%d RPM", target); oledLine(busSys, 3, s, false); break;
    case 2: {
      const int ma = lroundf((ctrl.enabled() ? hwAmp() : 0) * 1000), dv = lroundf(hwVm() * 10);
      if (ctrl.enabled()) snprintf(s, sizeof s, "%d MA  %d.%d V", ma, dv / 10, dv % 10);
      else s[0] = 0;                               // ADC chỉ đo khi đang điều khiển, không hiện số cũ
      oledLine(busSys, 5, s, false);
      break;
    }
    case 3: oledLine(busSys, 7, stateName(), false); break;
  }
  row = (row + 1) & 3;
  if (row == 0) screenReady = i2cPing(busSys, 0x3C);
}

const Param PARAMS[] = {
  {"cpr", &ctrl.cpr, -20000, 20000, "so dem moi vong TRUC DONG CO (11 xung x4); am = encoder dau nguoc"},
  {"gear", &gear, 1, 1000, "ti so hop so, lenh gear tu do; 1 = tinh theo truc dong co"},
  {"igain", &hwAmpGain, -5, 5, "V/A cua mach do dong; am = do nguoc chieu"},
  {"vdiv", &hwVmDiv, 1, 30, "he so chia ap VM; chinh theo dong ho do"},
  {"imax", &ctrl.iMax, 0.1f, 2.0f, "A, gioi han dong dat"},
  {"itrip", &ctrl.iTrip, 0.2f, 3.0f, "A, ngat qua dong"},
  {"vmmin", &ctrl.vmMin, 6, 20, "V, ngat khi VM thap hon"},
  {"tmax", &ctrl.tempMax, 40, 110, "do C, ngat qua nhiet"},
  {"kpi", &ctrl.kpI, 0.01f, 50, "vong dong, V/A"},
  {"kii", &ctrl.kiI, 0, 50000, "vong dong, V/(A.s)"},
  {"kpw", &ctrl.kpW, 0, 1, "vong toc do, A/rpm (tune tu tinh)"},
  {"kiw", &ctrl.kiW, 0, 10, "vong toc do, A/(rpm.s) (tune tu tinh)"},
  {"loops", &ctrl.loops, 1, 2, "2 = dong + toc do, 1 = chi toc do (de so sanh)"},
  {"kpv", &ctrl.kpV, 0, 1, "che do mot vong, V/rpm"},
  {"kiv", &ctrl.kiV, 0, 10, "che do mot vong, V/(rpm.s)"},
  {"rpm", &target, -RPM_MAX, RPM_MAX, "toc do truc ra khi bam nut RUN"},
};
const int PARAM_COUNT = sizeof(PARAMS) / sizeof(PARAMS[0]);

void beforeSave() { hwRelease(); }                 // ghi Flash làm ngắt 20 kHz đứng

const Cmd CMDS[] = {
  {"chip", "ID chip, thach anh", true, testChip},
  {"vdda", "do 3V3 qua VREFINT", true, testVddaP16},
  {"analog", "VM 12V, diem 0 INA240, NTC", true, testAnalog},
  {"sys", "INA219, OLED", true, testSys},
  {"btn", "4 nut (bam tay)", false, testBtn},
  {"enc", "encoder (quay tay)", false, testEnc},
  {"motor", "motor <%> [kHz] [giay]: duty co dinh, khong dieu khien", false, runMotor},
  {"gear", "gear <so vong>: quay tay truc ra de do ti so hop so", false, cmdGear},
  {"run", "run <rpm truc ra>: chay", false, cmdRun},
  {"stop", "dung motor", false, cmdStop},
  {"tune", "tune <rpm>: tu chinh vong toc do", false, cmdTune},
  {"step", "step <rpm> [1]: do vot lo, xac lap, sai so; them 1 de in duong cong", false, cmdStep},
  {"sweep", "sweep <rpm toi da>: 10 diem so voi may do laser", false, cmdSweep},
  {"time", "thoi gian ngat 20 kHz min/tb/max, jitter (khi motor dang chay)", false, cmdTime},
  {"power", "dong rail 3V3 theo che do run/slow/sleep/stop/standby", false, cmdPower},
  {"stat", "trang thai", false, cmdStat},
  {"log", "log <giay>: in CSV 50 dong/giay", false, cmdLog},
};
const int CMD_COUNT = sizeof(CMDS) / sizeof(CMDS[0]);

void setup()
{
  motorOff();
  digitalWrite(PIN_PWR_ENC_EN, LOW);
  pinMode(PIN_PWR_ENC_EN, OUTPUT);
  // Nút nối GND, mạch không có điện trở kéo lên
  for (uint32_t p : {PIN_MCU_BTN_MODE, PIN_MCU_BTN_UP, PIN_MCU_BTN_DOWN, PIN_MCU_BTN_RUN}) pinMode(p, INPUT_PULLUP);
  boardBegin();
  paramsBegin();
}

void loop()
{
  // Vừa đổi gear mà tốc độ đặt thành vô lý: về mức an toàn, không để nút RUN chạy hết tốc
  if (fabsf(target * gear) > RPM_MAX) target = (target < 0 ? -3000 : 3000) / gear;
  hwAlive();
  boardHeartbeat();
  consolePoll();
  pollButtons();
  pollScreen();
}
