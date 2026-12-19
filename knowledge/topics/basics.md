<!-- id: basics.getting_started | feature: basics | kind: setup | title: Getting started | keywords: start, begin, install, arduino ide, first step, upload, driver, port, setup, get started, new, beginner, how to start | ask: How do I get started? | next: motors.test_code, basics.parts_list | video: arduino_setup | boards: all -->
# 🚀 Getting Started with {{board}}

Do these steps one time. After that, you can upload any car sketch.

## 📝 Setup Steps
1. **Install Arduino IDE** (it is free) from arduino.cc.
{{#esp32}}
2. **Add ESP32 support**: open *File > Preferences*, then open *Boards Manager*, search **esp32** and install **esp32 by Espressif Systems**.
3. **Choose the board**: *Tools > Board > ESP32 Dev Module*.
{{/esp32}}
{{#avr}}
2. **Choose the board**: *Tools > Board > Arduino AVR Boards > {{ide_board}}*.
3. **Use a data cable**: some USB cables only charge. If no port shows up, try another cable.
{{/avr}}
4. **Connect the USB cable** and choose your *Port* in *Tools > Port*.
5. **Test it**: open the motor test sketch and click **Upload**.

## 💡 Important Notes
• If no port appears, install the USB driver (CH340 or CP210x, depending on your board).
• Upload with the motor battery **disconnected** the first time.
• Test the wiring with the motor test before trying other features.

<!-- id: basics.parts_list | feature: basics | kind: parts | title: Parts list | keywords: parts, components, list, need, buy, materials, kit, required, hardware, what do i need, build | ask: What parts do I need? | next: basics.getting_started, motors.wiring | video: basics | boards: all -->
# 🧰 Parts List — What You Need

Everything for the RC car with all four features (manual and voice control, obstacle avoidance, line following).

## 🔩 Parts Table
| Part | How many | Why you need it |
|------|----------|-----------------|
| {{board}} | 1 | The brain of the car |
| L298N motor driver | 1 | Lets the board run the motors safely |
| DC gear motors with wheels | 2 | Make the car move |
| Car chassis (the body) | 1 | Holds all the parts |
| Battery pack, 7–12V | 1 | Powers the motors |
| HC-SR04 ultrasonic sensor | 1 | Obstacle avoidance |
| IR line sensor module | 3 | Line following |
{{#avr}}
| HC-05 Bluetooth module | 1 | Phone and voice control (your {{board_short}} has no Bluetooth) |
{{/avr}}
| 1kΩ and 2kΩ resistors | 1 each | Voltage divider (see the warning below) |
| Jumper wires and breadboard | a few | Connections |

{{#esp32}}
## 💡 Important Notes
• Bluetooth is **built into** your ESP32. You do not need an extra Bluetooth module.
• Your phone controls the car, so you need an **Android phone** for Classic Bluetooth.
{{/esp32}}
{{#avr}}
## 💡 Important Notes
• Your {{board_short}} has **no Bluetooth**, so you add the HC-05 module.
• Your phone controls the car, so you need an **Android phone** for Classic Bluetooth.
{{/avr}}
• A good battery choice is two 18650 Li-ion cells in a holder (about 7.4V).

<!-- id: basics.what_is_board | feature: basics | kind: concept | title: What is the board | keywords: what is, board, microcontroller, brain, esp32, uno, nano, arduino, difference, chip, controller, what is an esp32, what is esp32, what is arduino uno, what is nano, what is a board | ask: What is the board? | next: basics.logic_levels, basics.getting_started | video: basics | boards: all -->
# 🧠 What is the {{board}}?

The {{board}} is the **brain** of your car. It reads the sensors, thinks, and then tells the motors what to do.

## 🔍 How it works (simple)
1. **Sensors** send information to the board (distance, line, phone commands).
2. **Your code** runs on the board and decides what to do.
3. **The motor driver** receives the decision and moves the wheels.

{{#esp32}}
## 📌 About your ESP32
• Works at **3.3V** (its pins must never get 5V).
• Has **Bluetooth and WiFi built in**.
• Has many pins, and almost every output pin can make PWM.
• Faster and bigger than an Uno or Nano.
{{/esp32}}
{{#uno}}
## 📌 About your Uno
• Works at **5V**, which is easy and forgiving for beginners.
• Has **no Bluetooth**, so we add an HC-05 module.
• Only pins **3, 5, 6, 9, 10, 11** can make PWM (speed control).
{{/uno}}
{{#nano}}
## 📌 About your Nano
• It is a very small Uno: same chip, same 5V, same pins.
• Has **no Bluetooth**, so we add an HC-05 module.
• Only pins **3, 5, 6, 9, 10, 11** can make PWM (speed control).
{{/nano}}

<!-- id: basics.power | feature: basics | kind: concept | title: Powering the car | keywords: what battery, which battery, battery should i use, battery to use, best battery, battery type, power, battery, supply, voltage, 12v, 5v, usb, volt, powering, charge, how to power, which battery, usb and battery together, usb and battery at the same time, connect usb and battery, both usb and battery | ask: How do I power the car? | next: basics.common_ground, safety.battery | video: motors | boards: all -->
# 🔋 Powering the Car

The motors need much more power than the board. So the **battery goes to the motor driver first**, and the motor driver powers the board.

## 📝 Power Steps
1. Battery **+** → L298N **+12V** terminal.
2. Battery **−** → L298N **GND** terminal.
3. L298N **+5V** → {{#esp32}}ESP32 **VIN** pin{{/esp32}}{{#avr}}{{board_short}} **5V** pin{{/avr}}.
4. L298N **GND** → board **GND** (one more wire to the same ground).

## ⚠️ Critical: Do not power from two places
When the board is plugged into USB (for uploading), **unplug the wire from L298N +5V** to the board. USB and the motor driver should not power the board at the same time.

## 💡 Important Notes
• Use a **7–12V** battery. The L298N loses about 2V, so the motors get a little less.
• Never power the motors from the board's 5V or 3.3V pin. The board cannot give enough current.
• Weak batteries make motors slow and can reset the board.
• If your battery is above 12V, remove the L298N 12V jumper and power the board another way.

<!-- id: basics.common_ground | feature: basics | kind: concept | title: Common ground | keywords: why connect grounds, why connect all grounds together, connect all grounds, grounds together, all grounds, why ground, ground, gnd, common ground, same ground, return, why gnd, connect gnd, negative | ask: Why do I need a common ground? | next: basics.power, motors.wiring | video: basics | boards: all -->
# 🔗 Common Ground (GND)

**All GND pins must be connected together**: battery −, L298N GND, board GND, and every sensor GND.

## 🔍 Why?
Signals are measured *against* ground. Think of ground as the floor everyone stands on. If the board and the motor driver stand on different floors, the signal "HIGH" means nothing to the motor driver, and the car acts strangely or not at all.

## 💡 Important Notes
• This is the most common reason a new car does not work.
• Use the board's GND pins. Any GND pin works.
• If a part acts random, check its GND wire first.

<!-- id: basics.pwm | feature: basics | kind: concept | title: PWM and speed control | keywords: pwm, speed, analogwrite, slow, fast, duty, control speed, motor speed, pulse width | ask: How does speed control (PWM) work? | next: motors.speed, motors.wiring | video: motors | boards: all -->
# 🎚️ PWM — How Speed Control Works

PWM means **Pulse Width Modulation**. The board switches the power ON and OFF very fast. The motor feels the average.

## 🔍 Simple example
• ON all the time = **full speed** (value 255)
• ON half the time = **half speed** (value about 128)
• OFF = **stopped** (value 0)

It is like pressing a car pedal quickly: more pressing = more speed.

## 📌 On your {{board}}
{{#esp32}}
• Almost every output pin can make PWM. Your ENA is {{pin:ENA}} and ENB is {{pin:ENB}}.
• In code we use *LEDC*. Our sketches already include this for you.
{{/esp32}}
{{#avr}}
• Only pins **3, 5, 6, 9, 10, 11** can make PWM. Your ENA is {{pin:ENA}} and ENB is {{pin:ENB}}, so both are correct.
• In code we use `analogWrite(pin, value)` with a value from 0 to 255.
{{/avr}}

## 💡 Important Notes
• Do not use a value below about 90. The motors only hum and do not move.
• To use PWM, **remove the ENA and ENB jumpers** on the L298N.

<!-- id: basics.h_bridge | feature: basics | kind: concept | title: How the L298N works | keywords: h bridge, h-bridge, l298n, how motor driver works, motor driver, driver, direction, why driver, what is l298n, in1, in2 | ask: How does the L298N motor driver work? | next: motors.logic, motors.wiring | video: motors | boards: all -->
# 🌉 How the L298N Motor Driver Works

The board is too weak to run motors directly. The L298N is a **strong switch** that the board controls with small signals.

## 🔍 Simple idea
Each motor has two input pins. The pair of signals decides the direction:

| Input A | Input B | Motor does |
|---------|---------|------------|
| HIGH | LOW | Spins one way |
| LOW | HIGH | Spins the other way |
| LOW | LOW | Stops |

The **EN pin** (ENA or ENB) sets the speed. It is like a volume knob for that motor.

## 💡 Important Notes
• ENA and IN1/IN2 control the **left** motor. ENB and IN3/IN4 control the **right** motor.
• One L298N can run two motors, up to about 2A each.
• If a motor goes the wrong way, swap its two wires. No code change is needed.

<!-- id: basics.logic_levels | feature: basics | kind: concept | title: 3.3V and 5V logic | keywords: 3.3v, 5v, logic level, voltage, level, tolerant, damage, burn, safe voltage, logic voltage, 5 volt, 3.3 volt | ask: What is the difference between 3.3V and 5V? | next: basics.voltage_divider, basics.what_is_board | video: basics | boards: all -->
# ⚡ 3.3V and 5V — Logic Levels

A board has a **logic voltage**. It is the voltage that means "HIGH" on its pins.

{{#esp32}}
## 📌 Your ESP32 works at 3.3V
• Its pins can be **damaged by 5V**.
• The HC-SR04 *Echo* pin sends 5V, so it needs a **voltage divider**.
• We power the IR sensors from the **3.3V** pin, so their output is also 3.3V and safe.
• The L298N inputs accept 3.3V as HIGH, so IN1–IN4 and ENA/ENB can connect directly.
{{/esp32}}
{{#avr}}
## 📌 Your {{board}} works at 5V
• Most car parts also use 5V, so most wires connect directly.
• The HC-05 Bluetooth module's **RXD** pin only accepts 3.3V. Your board sends 5V, so use a **voltage divider** on that wire.
• The HC-SR04 Echo pin can connect directly.
{{/avr}}

## 💡 Important Notes
• Check the voltage before you connect a signal wire to a pin.
• When you are not sure, use a divider. It costs two resistors and saves a board.

<!-- id: basics.voltage_divider | feature: basics | kind: concept | title: Voltage divider | keywords: voltage divider, divider, resistor, 1k, 2k, 1kohm, 2kohm, 1k ohm, 2k ohm, reduce voltage, step down, lower voltage, level shifter, resistors, reduce 5v to 3.3v, 5v to 3.3v, step down 5v, lower the voltage | ask: How do I make a voltage divider? | next: basics.logic_levels, obstacle.wiring | video: basics | boards: all -->
# ➗ Voltage Divider (1kΩ + 2kΩ)

A voltage divider makes a **5V signal safe for a 3.3V pin** using two resistors.

## 📝 How to build it
1. Connect **R1 = 1kΩ** from the signal wire to the board pin.
2. Connect **R2 = 2kΩ** from that same board pin to **GND**.

```
5V signal ──[ 1kΩ ]──┬── board pin
                     │
                  [ 2kΩ ]
                     │
                    GND
```

## 🔍 Why it works
The voltage at the board pin = 5V × 2 ÷ (1 + 2) = **3.3V**.

## 📌 Where you use it on your {{board}}
{{#esp32}}
• On the HC-SR04 **Echo** wire, before {{pin:ECHO}}.
{{/esp32}}
{{#avr}}
• On the HC-05 **RXD** wire, from the board's {{pin:HC05_RX}} pin.
{{/avr}}

## 💡 Important Notes
• Other nearby values also work (for example 2.2kΩ and 3.3kΩ). Keep R2 about twice R1.
• Do not swap the resistors: the larger one goes to GND.

<!-- id: basics.bluetooth_basics | feature: manual_voice | kind: concept | title: Bluetooth basics | keywords: bluetooth, classic, ble, iphone, ios, android, phone, which phone, supported, hc-05, hc05, hc-06, hc06, spp, wireless, iphone not working, ios not working, iphone does not work, apple phone | ask: How does Bluetooth control work? | next: manual.app_setup, manual.wiring | video: manual_voice | boards: all -->
# 📶 Bluetooth Basics

Your phone talks to the car using **Bluetooth Classic**. It works like a wireless USB cable: the phone sends letters, the board reads them.

{{#esp32}}
## 📌 On your ESP32
• Bluetooth is **built in**. The car shows up on your phone as **{{bt_name}}**.
• This needs the **original ESP32**. Newer chips (like ESP32-S3 and C3) have only BLE and will not work with our code.
{{/esp32}}
{{#avr}}
## 📌 On your {{board}}
• You add an **HC-05** (or HC-06) module. It shows up on the phone as **HC-05**.
• It talks to the board using two pins: {{pin:HC05_TX}} and {{pin:HC05_RX}}.
{{/avr}}

## ⚠️ Critical: Phone type
**Android** phones can connect to Classic Bluetooth serial devices. **iPhones cannot.** If a student has an iPhone, use an Android phone for the car.

## 💡 Important Notes
• Pair the phone in the phone's Bluetooth settings first, then open the controller app.
• One phone at a time can connect to the car.
