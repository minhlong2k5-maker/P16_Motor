#include "motor_hw.h"

MotorCtrl ctrl;
// Theo schematic: INA240A1 20 V/V x R404 25 mOhm; (R406 100k + R407 10k) / R407
float hwAmpGain = 0.5f, hwVmDiv = 11.0f;

static const uint32_t PWM_HZ = 20000;
static uint32_t arr;
static bool running = false;
static float zeroRaw, ampPerLsb, voltPerLsb;
static volatile float amp, vm, temp;
static volatile int32_t total;
static volatile uint32_t fastTicks, aliveMs, lastEntry;
static HwTiming timing;                          // chỉ ngắt 20 kHz ghi
static HardwareTimer *slowTimer;

void motorOff()
{
  digitalWrite(PIN_DRV_IN1_R, LOW);
  digitalWrite(PIN_DRV_IN2_R, LOW);
  pinMode(PIN_DRV_IN1_R, OUTPUT);
  pinMode(PIN_DRV_IN2_R, OUTPUT);
}

void encoderStart()
{
  digitalWrite(PIN_PWR_ENC_EN, HIGH);
  pinMode(PIN_PWR_ENC_EN, OUTPUT);
  pinMode(PIN_ENC_A, INPUT);                       // kéo lên 5V sẵn trên mạch, chân chịu được 5 V
  pinMode(PIN_ENC_B, INPUT);
  __HAL_RCC_TIM4_CLK_ENABLE();
  TIM4->CR1 = 0;
  TIM4->PSC = 0;
  TIM4->ARR = 0xFFFF;
  TIM4->CCMR1 = TIM_CCMR1_CC1S_0 | TIM_CCMR1_CC2S_0 | (6u << TIM_CCMR1_IC1F_Pos) | (6u << TIM_CCMR1_IC2F_Pos);
  TIM4->CCER = 0;
  TIM4->SMCR = 3u << TIM_SMCR_SMS_Pos;             // đếm cả 4 sườn
  TIM4->CR1 = TIM_CR1_CEN;
  delay(50);
  TIM4->CNT = 0;
}

// Quay thuận: IN1 = 1, IN2 thấp trong phần cấp điện, cao trong phần hãm (slow decay) -> áp motor = duty * VM.
// Cả hai chân thấp = thả trôi. Giá trị CCR có tác dụng từ chu kỳ PWM kế tiếp.
static void applyDuty(float d)
{
  if (!ctrl.enabled()) {
    TIM1->CCR1 = 0;
    TIM1->CCR2 = 0;
    return;
  }
  const uint32_t brake = arr - (uint32_t)(fabsf(d) * arr);
  TIM1->CCR1 = d >= 0 ? arr + 1 : brake;
  TIM1->CCR2 = d >= 0 ? brake : arr + 1;
}

// 20 kHz, ngay sau khi ADC đo xong 3 kênh; mẫu dòng lấy ở giữa một pha (cấp điện hoặc hãm), xa hai sườn chuyển mạch
extern "C" void ADC1_2_IRQHandler(void)
{
  const uint32_t t0 = DWT->CYCCNT;
  ADC1->SR = ~(ADC_SR_JEOC | ADC_SR_JSTRT);
  const float i = ((float)ADC1->JDR1 - zeroRaw) * ampPerLsb;
  amp = i;
  applyDuty(ctrl.fast(i, vm));
  fastTicks = fastTicks + 1;
  const uint32_t used = DWT->CYCCNT - t0;
  const uint32_t gap = t0 - lastEntry;
  lastEntry = t0;
  if (used > timing.max) timing.max = used;
  if (used < timing.min) timing.min = used;
  if (timing.n) {                                  // lần đầu chưa có khoảng cách
    if (gap > timing.gapMax) timing.gapMax = gap;
    if (gap < timing.gapMin) timing.gapMin = gap;
  }
  timing.sum += used;
  timing.n++;
}

static void slowTick()
{
  static uint32_t lastTicks;
  vm = vm + 0.2f * (ADC1->JDR2 * voltPerLsb - vm);
  temp = ntcCelsius(ADC1->JDR3);
  // Vòng lặp chính treo hoặc ngắt 20 kHz đứng -> dừng motor
  if (millis() - aliveMs > 1000 || fastTicks == lastTicks) {
    ctrl.trip(MotorCtrl::TIMEOUT);
    TIM1->CCR1 = 0;
    TIM1->CCR2 = 0;
  }
  lastTicks = fastTicks;
  const int16_t count = TIM4->CNT;
  total = total + (int16_t)(count - (int16_t)total);
  ctrl.slow(count, vm, temp);
}

// Chip lỗi nặng: kéo hai chân IN xuống thấp rồi đứng yên
extern "C" void HardFault_Handler(void)
{
  GPIOB->BSRR = (1u << (13 + 16)) | (1u << (14 + 16));
  GPIOB->CRH = (GPIOB->CRH & ~0x0FF00000u) | 0x02200000u;
  for (;;) {}
}

void hwRelease()
{
  if (!running) return;
  ctrl.stop();
  delay(1);                                        // chờ ngắt 20 kHz ghi CCR = 0 và TIM1 nạp vào
  motorOff();
  NVIC_DisableIRQ(ADC1_2_IRQn);
  slowTimer->pause();
  total = 0;
  __HAL_RCC_TIM1_FORCE_RESET();
  __HAL_RCC_TIM1_RELEASE_RESET();
  __HAL_RCC_ADC1_FORCE_RESET();
  __HAL_RCC_ADC1_RELEASE_RESET();
  running = false;
}

const char *hwStart()
{
  if (fabsf(ctrl.cpr) < 4 || fabsf(hwAmpGain) < 0.05f) return "thong so cpr hoac igain sai";
  hwRelease();
  motorOff();
  encoderStart();

  const int16_t c0 = TIM4->CNT;
  delay(100);
  if (abs((int16_t)(TIM4->CNT - c0)) > 2) return "truc dang quay, cho dung han";
  const float vdda = readVdda();
  zeroRaw = adcAvg(PIN_AFE_IMON, 256);
  if (fabsf(zeroRaw / 4095.0f - 0.5f) > 0.03f) return "diem 0 cua INA240 lech, chay lenh analog de xem";
  voltPerLsb = vdda / 4095.0f * hwVmDiv;
  ampPerLsb = vdda / 4095.0f / hwAmpGain;
  vm = adcAvg(PIN_AFE_VM) * voltPerLsb;
  if (vm < ctrl.vmMin) return "VM thap, kiem adapter 12 V";
  if (ntcCelsius(adcAvg(PIN_AFE_NTC)) > ctrl.tempMax) return "driver dang qua nong";

  CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;
  DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;

  // ADC1: nhóm injected IMON (IN7), VM (IN9), NTC (IN8), kích bằng TRGO của TIM1
  __HAL_RCC_ADC1_CLK_ENABLE();
  __HAL_RCC_ADC1_FORCE_RESET();
  __HAL_RCC_ADC1_RELEASE_RESET();
  pinMode(PIN_AFE_IMON, INPUT_ANALOG);
  pinMode(PIN_AFE_VM, INPUT_ANALOG);
  pinMode(PIN_AFE_NTC, INPUT_ANALOG);
  ADC1->CR2 = ADC_CR2_ADON;
  delay(1);
  ADC1->CR2 |= ADC_CR2_RSTCAL;
  while (ADC1->CR2 & ADC_CR2_RSTCAL) {}
  ADC1->CR2 |= ADC_CR2_CAL;
  while (ADC1->CR2 & ADC_CR2_CAL) {}
  ADC1->SMPR2 = (1u << ADC_SMPR2_SMP7_Pos) | (3u << ADC_SMPR2_SMP8_Pos) | (3u << ADC_SMPR2_SMP9_Pos);   // 7,5 / 28,5 chu kỳ
  ADC1->JSQR = (2u << ADC_JSQR_JL_Pos) | (7u << ADC_JSQR_JSQ2_Pos) | (9u << ADC_JSQR_JSQ3_Pos) | (8u << ADC_JSQR_JSQ4_Pos);
  ADC1->CR1 = ADC_CR1_SCAN | ADC_CR1_JEOCIE;
  ADC1->CR2 |= ADC_CR2_JEXTTRIG;                   // JEXTSEL = 000: TIM1_TRGO
  ADC1->SR = 0;

  total = (int16_t)TIM4->CNT;
  ctrl.start();
  amp = 0;
  temp = NAN;
  hwTiming(true);
  aliveMs = millis();
  NVIC_SetPriority(ADC1_2_IRQn, 0);
  NVIC_EnableIRQ(ADC1_2_IRQn);
  running = true;

  // TIM1 đếm lên-xuống 20 kHz; RCR = 1 nên mỗi chu kỳ PWM có đúng một sự kiện update, ở đỉnh hoặc đáy bộ đếm -> TRGO
  __HAL_RCC_TIM1_CLK_ENABLE();
  __HAL_RCC_TIM1_FORCE_RESET();
  __HAL_RCC_TIM1_RELEASE_RESET();
  arr = SystemCoreClock / (2 * PWM_HZ);
  TIM1->ARR = arr;
  TIM1->RCR = 1;
  TIM1->CCMR1 = (6u << TIM_CCMR1_OC1M_Pos) | TIM_CCMR1_OC1PE | (6u << TIM_CCMR1_OC2M_Pos) | TIM_CCMR1_OC2PE;
  TIM1->CCER = TIM_CCER_CC1NE | TIM_CCER_CC2NE;    // chỉ dùng ngõ N; khi CCxE = 0 thì OCxN không bị đảo
  TIM1->CR2 = TIM_CR2_MMS_1;
  TIM1->EGR = TIM_EGR_UG;
  TIM1->BDTR = TIM_BDTR_MOE;
  TIM1->CR1 = TIM_CR1_CMS_0 | TIM_CR1_ARPE | TIM_CR1_CEN;
  // PB13, PB14 = alternate function push-pull 2 MHz
  GPIOB->CRH = (GPIOB->CRH & ~0x0FF00000u) | 0x0AA00000u;

  if (!slowTimer) {
    slowTimer = new HardwareTimer(TIM3);
    slowTimer->setOverflow(1.0f / MotorCtrl::DT_SLOW + 0.5f, HERTZ_FORMAT);
    slowTimer->attachInterrupt(slowTick);
  }
  delay(1);                                        // để ngắt 20 kHz có số đo trước khi ngắt 200 Hz kiểm tra
  slowTimer->resume();
  return nullptr;
}

void hwAlive() { aliveMs = millis(); }
int32_t hwCount() { return total; }
float hwAmp() { return amp; }
float hwVm() { return vm; }
float hwTemp() { return temp; }
HwTiming hwTiming(bool reset)
{
  noInterrupts();
  const HwTiming t = timing;
  if (reset) timing = {0, 0, UINT32_MAX, 0, UINT32_MAX, 0};
  interrupts();
  return t;
}
