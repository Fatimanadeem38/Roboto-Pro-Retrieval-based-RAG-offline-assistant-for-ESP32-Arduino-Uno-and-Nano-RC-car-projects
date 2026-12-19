<!-- id: project.overview | feature: project | kind: overview | title: About Roboto | keywords: who are you, what can you do, help, about, roboto, features, what do you do, what is this, hello help, capabilities, how can you help, what is roboto, what can i ask | ask: What can you help me with? | next: basics.parts_list, basics.getting_started | video: basics | boards: all -->
# 🤖 Hi, I'm Roboto!

I help students build an **RC car** with {{board}}. The car has **four features**:

## 🚗 The Four Features
| # | Feature | What it does |
|---|---------|--------------|
| 1 | **Manual control** | Drive the car from your phone |
| 2 | **Voice control** | Drive it with your voice |
| 3 | **Obstacle avoidance** | The car stops and turns before it hits things |
| 4 | **Line following** | The car follows a black line on the floor |

## 💬 You can ask me things like
• *What parts do I need?*
• *How do I wire the motor driver?*
• *Show me the line following code*
• *My car is not moving*

I explain things step by step, in simple words.

<!-- id: mode.all_in_one | feature: all | kind: code | title: All four features in one sketch | keywords: all in one, all features, combine, together, one code, single sketch, switch modes, mode, modes, full code, complete code, final code, whole car, everything, one sketch, full car | ask: Show me one code with all four features | next: manual.app_setup, voice.setup | video: manual_voice | boards: all -->
# 🧩 All Four Features in One Sketch

Use **one sketch** and switch between modes from your phone. This is the complete car.

## 🧭 Mode Letters
| Send | Mode |
|------|------|
| M | Manual (and voice) control. This is the default |
| O | Obstacle avoidance |
| T | Line tracking |
| S | Stop, and go back to manual mode |

In manual mode, **F B L R S** and **0–9** work as usual.

## 💻 Code
{{code:all_in_one}}

## 💡 Important Notes
• Wire **everything** first: motors, ultrasonic sensor, IR sensors and Bluetooth.
• Test each feature alone before you combine them.
• Always keep **S** easy to reach, so you can stop the car fast.

<!-- id: trouble.upload | feature: troubleshooting | kind: troubleshoot | title: Upload problems | keywords: upload, uploading, error, failed, failed to connect, cant upload, port, com port, not detected, avrdude, not in sync, stk500, driver, ch340, cp210x, timed out, connecting, compile, wont upload, no port, avrdude, not in sync, stk500, failed to connect, timed out waiting for packet header | ask: I cannot upload the code | next: basics.getting_started, trouble.reset | video: arduino_setup | boards: all -->
# 🔧 Fix: Upload Problems

Check these in order.

## 📝 Checklist
1. **Cable**: use a **data** USB cable. Charge-only cables do not work.
2. **Port**: choose the correct port in *Tools > Port*. Unplug and plug the cable to see which port appears.
3. **Driver**: if no port appears, install the USB driver (CH340 or CP210x, depending on the chip on your board).
4. **Board**: in *Tools > Board* choose **{{ide_board}}**.
{{#esp32}}
5. **BOOT button**: when the IDE shows *Connecting......*, press and hold the **BOOT** button on the ESP32 until the upload starts.
6. **Power**: unplug the wire from L298N +5V to the ESP32 VIN while you upload.
{{/esp32}}
{{#avr}}
5. **Error `not in sync`**: wrong board, processor or port. Check all three.
6. **Pins 0 and 1**: nothing should be connected to them during upload. (Our wiring does not use them.)
7. **Power**: unplug the wire from L298N +5V to the board while you upload.
{{/avr}}

## 💡 Important Notes
• Read the **first red line** of the error message. It usually tells you the real problem.
• Close the Serial Monitor before uploading.

<!-- id: trouble.reset | feature: troubleshooting | kind: troubleshoot | title: Board restarts when motors start | keywords: restart, reset, resets, rebooting, reboot, brownout, brown out, restarts, shuts off, turns off, power loss, random reset, resets when moving, motors start, loses connection, disconnects, hangs, freezes | ask: My board restarts when the motors start | next: basics.power, safety.battery | video: motors | boards: all -->
# 🔧 Fix: Board Restarts When the Motors Start

Motors pull a lot of current when they start. This can drop the voltage and **reset the board**. {{#esp32}}On the ESP32 you may see *Brownout detector was triggered*.{{/esp32}}

## 📝 Fix Steps
1. **Use a stronger battery**: fully charged, 7–12V, that can give at least 2A.
2. **Do not power the motors from USB.** USB cannot give enough current.
3. **Check the connections**: loose battery or +12V wires cause drops.
4. **Add a capacitor**: a 470µF–1000µF capacitor across the battery wires (long leg to +) helps.
5. **Start slowly**: use `setSpeed(150)` first instead of 255.
6. **Common ground**: check all GND wires again.

## 💡 Important Notes
• Weak or old batteries are the most common cause.
• Keep the motor wires away from the sensor wires.

<!-- id: trouble.nano_bootloader | feature: troubleshooting | kind: troubleshoot | title: Nano upload fails (old bootloader) | keywords: nano, old bootloader, bootloader, processor, atmega328p, clone, nano not uploading, nano upload, nano error, not in sync nano, nano clone, ch340 nano, avrdude, not in sync, stk500, programmer is not responding, old bootloader, bootloader | ask: My Nano will not upload | next: trouble.upload, basics.getting_started | video: arduino_setup | boards: nano -->
# 🔧 Fix: Arduino Nano Will Not Upload

Many Nano boards (especially clones) use the **old bootloader**. This is the number one Nano problem.

## 📝 Fix Steps
1. In Arduino IDE open *Tools > Processor*.
2. Choose **ATmega328P (Old Bootloader)**.
3. Check the **Port** and the board **Arduino Nano**, then upload again.
4. Still failing? Install the **CH340** driver, because many clone Nanos use that USB chip.

## 💡 Important Notes
• Try both processor choices if you are not sure. One of them works.
• Use a USB cable that carries data.

<!-- id: safety.battery | feature: safety | kind: concept | title: Battery and wiring safety | keywords: safety, safe, battery safety, hot, smoke, burn, short circuit, shorted, lipo, li-ion, polarity, reverse, fire, careful, danger, warning, heat, warm, smell, overheating, 18650, lithium, li-ion, lipo dangerous, dangerous, is it dangerous, fire, explode | ask: Is it safe? What safety rules should I follow? | next: basics.power, trouble.reset | video: basics | boards: all -->
# ⚠️ Battery and Wiring Safety

Small cars use real batteries. Follow these rules every time.

## ✅ Safety Rules
1. **Check polarity** (+ and −) before you connect the battery. Wrong polarity can destroy parts.
2. **Disconnect the battery** when you change wires.
3. **Never short** the + and − wires. Cover bare wire ends with tape.
4. **Do not charge unattended.** Charge Li-ion cells only with a proper charger.
5. **Stop and unplug** if something smells hot or smoky, or a part gets too hot to touch.
6. **Keep wires away** from the wheels and moving parts.
7. The **L298N gets warm**, which is normal. If it is too hot to touch, switch off and check the wiring.

## 💡 Important Notes
• Test with the wheels lifted off the table.
• Keep the voltage divider resistors where they belong. They protect your board.
• Ask your teacher if you are not sure.
