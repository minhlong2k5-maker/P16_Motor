# P16_Motor — Cascaded Current/Speed DC Motor Controller (STM32F103)

Brushed DC motor driver with PWM-synchronous shunt current sensing, two control loops (current inside, speed outside)
and Åström–Hägglund relay auto-tuning.

> *Bộ điều khiển động cơ DC hai vòng dòng – tốc độ, đo dòng shunt, tự chỉnh PID, dùng STM32F103C8T6.*

## Hardware (Rev 3)

| Block | Parts |
|---|---|
| MCU | STM32F103C8T6, 8 MHz crystal |
| Power | 12 V in, XL1509-5.0 buck, AMS1117-3.3 |
| Motor stage | DRV8871 module, 25 mΩ shunt + INA240A1 |
| Feedback | JGB37-520 gear motor, 11 PPR A/B encoder; 5 V encoder supply switched by the MCU; NTC |
| Power profiling | INA219 + 0.1 Ω shunt on the 3V3 rail, J_IMEAS jumper |
| UI | I²C OLED, 4 buttons (MODE, UP, DOWN, RUN) |

## Firmware

PlatformIO + STM32duino, in [`firmware/`](firmware/):

- 20 kHz centre-aligned PWM; the ADC is triggered by TIM1 in the middle of the PWM period.
- 20 kHz current PI, 200 Hz speed PI with anti-windup, relay auto-tuning (`tune`).
- Trips on over-current, under-voltage, over-temperature, lost or reversed encoder, stalled shaft.
- Measurement commands: `step` (overshoot, settling), `sweep` (against a tachometer), `motor` (loss vs PWM frequency), `power`, `time`.
- [`firmware/tools/phan_tich.py`](firmware/tools/phan_tich.py): MAE, RMSE, Bland–Altman, Wilcoxon / paired t from the CSV logs.

```powershell
cd firmware
pio run                             # build
.\nap p16 --register --test         # flash with ST-Link, verify, run the self-test (Windows)
```

| Header | Pin 1 → last |
|---|---|
| SWD (J501) | 3V3, SWCLK, GND, SWDIO, NRST |
| UART (J502, 115200 8N1, 3.3 V) | GND, TX, RX |

Bring-up checklist: [`firmware/docs/BRINGUP.md`](firmware/docs/BRINGUP.md). Tuning and troubleshooting: [`firmware/docs/HIEU_CHINH.md`](firmware/docs/HIEU_CHINH.md) (Vietnamese).

## Layout

```
design/      Altium project (hardware)
release/     Gerber, BOM, pick & place
docs/        Design notes (Vietnamese)
firmware/    PlatformIO project
```

## Status

- [x] Schematic, PCB, fabrication files
- [x] Firmware builds; control loops tested against a motor model on a PC
- [ ] Bring-up on a real board: **the firmware has not run on hardware yet**
