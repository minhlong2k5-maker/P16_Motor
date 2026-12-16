#pragma once
#include "bringup.h"
#include "motor_ctrl.h"

extern MotorCtrl ctrl;

extern float hwAmpGain;        // V/A
extern float hwVmDiv;

void motorOff();              // hai chân IN về mức thấp (cầu H thả trôi)
void encoderStart();          // cấp 5V encoder, TIM4 đếm x4
const char *hwStart();        // chuẩn bị và bật hai vòng điều khiển; nullptr = được, khác = lý do từ chối
void hwRelease();             // dừng motor, trả ADC1/TIM1 cho các lệnh test dùng analogRead
void hwAlive();               // gọi đều trong vòng lặp chính; quá 1 giây không gọi thì motor tự dừng
int32_t hwCount();            // tổng số đếm encoder từ lúc hwStart()
float hwAmp();
float hwVm();
float hwTemp();
struct HwTiming { uint32_t n, sum, min, max, gapMin, gapMax; };   // chu kỳ CPU; gap = khoảng cách giữa hai lần vào ngắt
HwTiming hwTiming(bool reset);  // ngắt 20 kHz, tính từ lúc bật hoặc lần reset trước
