<!-- id: wiring.all | feature: wiring | kind: wiring | title: Full wiring guide | keywords: all wiring, complete wiring, full wiring, whole wiring, all connections, every connection, wiring details, all wiring details, wiring guidance, wiring guide, wiring help, how to wire the car, wiring of the car | ask: Show me all wiring details | next: wiring.circuit, wiring.pinout, basics.common_ground | boards: all -->
# 🔌 Full Wiring Guide for the {{board}}

All the wires for the whole car, one part at a time. Do them in this order.

## 🔌 1. Motor driver (L298N)
{{table:motor}}

## 🔌 2. Ultrasonic sensor (HC-SR04)
{{table:ultrasonic}}

## 🔌 3. Line sensors (3 × IR)
{{table:ir}}

## 🔌 4. Bluetooth
{{#esp32}}
The ESP32 has Bluetooth **inside**. No wires needed.
{{/esp32}}
{{#avr}}
{{table:bluetooth}}
{{/avr}}

## 📝 Connection Steps
1. Wire the **motor driver** first and test it with the motor test code.
2. Add the **ultrasonic sensor** and test obstacle avoidance.
3. Add the **IR sensors** and test line following.
4. Add **Bluetooth** last.
5. Join **all GND wires** together (battery −, L298N, board, every sensor).

## ⚠️ Critical
• Remove the **ENA and ENB jumpers** on the L298N, or the speed control will not work.
{{#esp32}}
• The ultrasonic **Echo** pin sends 5V. Use the **1k + 2k voltage divider** before the ESP32 pin.
{{/esp32}}
{{#avr}}
• The HC-05 **RXD** pin needs a **1k + 2k voltage divider**, because the {{board}} sends 5V and the HC-05 wants 3.3V.
{{/avr}}

## 💡 Important Notes
• Tap the **map icon** at the top to see all these wires as a picture.
• Wire one part at a time. It is much easier to find mistakes.

<!-- id: wiring.pinout | feature: wiring | kind: wiring | title: All pins at a glance | keywords: pinout, pin out, pin map, pin list, all pins, show all pins, pin numbers, pin configuration, pin config, pin assignment, pins used, which pins, list of pins, pin diagram, pins table | ask: Show me all pins | next: wiring.all, wiring.circuit | boards: all -->
# 📍 All Pins at a Glance ({{board}})

Every pin the car uses.

## 🔌 Pin Connection Table
| Part | Signal | Pin |
|------|--------|-----|
| Motor driver | ENA (left speed) | {{pin:ENA}} |
| Motor driver | IN1 | {{pin:IN1}} |
| Motor driver | IN2 | {{pin:IN2}} |
| Motor driver | ENB (right speed) | {{pin:ENB}} |
| Motor driver | IN3 | {{pin:IN3}} |
| Motor driver | IN4 | {{pin:IN4}} |
| Ultrasonic | Trig | {{pin:TRIG}} |
| Ultrasonic | Echo | {{pin:ECHO}} |
| IR sensor | Left | {{pin:IR_LEFT}} |
| IR sensor | Center | {{pin:IR_CENTER}} |
| IR sensor | Right | {{pin:IR_RIGHT}} |
{{#avr}}
| HC-05 | TXD → board | {{pin:HC05_TX}} |
| HC-05 | RXD ← board | {{pin:HC05_RX}} |
{{/avr}}

## 💡 Important Notes
{{#esp32}}
• The IR sensors use **input-only** pins. That is fine, because sensors only send data in.
• Bluetooth is built in, so it uses no pin.
{{/esp32}}
{{#avr}}
• ENA and ENB must stay on **PWM pins** (marked ~ on the board).
{{/avr}}
• Want to change a pin? Change it in the code **and** in the wiring.

<!-- id: wiring.circuit | feature: wiring | kind: wiring | title: Circuit diagram | keywords: circuit, circuit diagram, circuit image, circuit picture, circuit design, show circuit, show me circuit, schematic, wiring diagram, wiring picture, wiring image, diagram, picture of wiring, cricuit, circiut, circut, ciruit, cirkit, fritzing, how it looks, connection diagram | ask: Show me the circuit diagram | next: wiring.all, wiring.pinout | boards: all -->
# 🗺️ Circuit Diagram for the {{board}}

The picture of all signal wires is one tap away.

## 📝 How to Open It
1. Tap the **map icon** at the top right of the page.
2. Or tap **Open full wiring map** in the side panel.
3. Each colour is one part: blue = motors, orange = ultrasonic, green = line sensors, purple = Bluetooth.

## 💡 Important Notes
• The picture is drawn from the same pin list as the code, so it always matches.
• It shows signal wires. For power wires (battery, +5V, GND) read the full wiring guide.

<!-- id: safety.battery_life | feature: safety | kind: concept | title: Make the battery last longer | keywords: battery life, battery last, battery drain, battery drains, battery dies, drains fast, battery runs out, battery low, save battery, improve battery, increase battery, longer battery, run longer, runtime, run time, how long battery | ask: How to improve battery life? | next: basics.power, safety.battery | boards: all -->
# 🔋 Make the Battery Last Longer

Motors use almost all the power. These tips help.

## 📝 Tips
1. **Use lower speed**: `setSpeed(150)` uses much less power than 255.
2. **Fully charge** the battery before you drive.
3. **Use good cells**: two or three fresh 18650 cells last much longer than a cheap 9V battery.
4. **Stop the motors** when you are not driving. Do not leave them humming.
5. **Switch off** the car after use.
6. **Use strong connections**: loose wires waste power as heat.

## ⚠️ Critical
• A **9V battery** is too weak for motors. It dies in minutes and can reset the board.

## 💡 Important Notes
• A battery that drains very fast may be old. Try a new one.
• Never short the battery wires.

<!-- id: trouble.overheat | feature: troubleshooting | kind: troubleshoot | title: Motor driver or motors get hot | keywords: overheat, overheating, over heating, overheated, hot, getting hot, too hot, heats up, heating, warm, burning smell, smoke, l298n hot, motor hot, driver hot, heat, heatsink | ask: My motor driver gets hot | next: basics.power, safety.battery | boards: all -->
# 🔧 Fix: Things Get Hot

The L298N always gets **warm**, because it wastes some power as heat. **Very hot** is not normal.

## ⚠️ Critical
• If you smell **burning** or see **smoke**: **disconnect the battery now**.

## 📝 Fix Steps
1. **Stalled motor**: if a wheel is blocked, the motor pulls too much current. Free the wheel.
2. **Too high speed for too long**: lower the speed with `setSpeed(180)`.
3. **Short circuit**: check that no bare wires touch each other.
4. **Battery too strong**: use **7–12V**. Higher voltage makes more heat.
5. **Heatsink**: keep the L298N heatsink on. A small fan helps.
6. **Wiring**: check IN1–IN4 again. Two wrong pins can push both sides of the driver at once.

## 💡 Important Notes
• Warm to touch is fine. If you cannot keep your finger on it, stop and check.
• Let it cool before you try again.

<!-- id: err.package | feature: errors | kind: troubleshoot | title: ESP32 package will not download | keywords: esp32 package, board manager, boards manager, install esp32, esp32 not installing, download failed, download error, failed to install, could not install, esp32 board package, additional boards manager urls, esp32 core, tool download, timeout downloading, cannot download, fetching, fetch error, error fetching, error downloading, internet error | ask: ESP32 board package will not download | next: basics.getting_started, trouble.upload | boards: all -->
# 🔧 Fix: Board Package Will Not Download

The Arduino IDE needs the internet **one time** to download the {{board}} files. After that, it works offline.

## 📝 Fix Steps
1. Check that your **internet works**. The download is big (a few hundred MB for ESP32).
2. In *File > Preferences*, check the **Additional Boards Manager URLs** box. Paste only **one** correct link. A broken link makes the whole download fail.
3. Open *Tools > Board > Boards Manager*, search **esp32**, and press **Install** again. It continues where it stopped.
4. Still failing? Try a different network, or a phone hotspot. Some school and office networks block the download.
5. Turn off VPN or proxy while installing.
6. Close and open the IDE, then try again.

## 💡 Important Notes
• Install the package made by **Espressif Systems**.
• Slow internet is the most common reason. Be patient and do not close the window.
• Only the **ESP32** needs this. Uno and Nano boards are built into the IDE.

<!-- id: err.header | feature: errors | kind: troubleshoot | title: "No such file" or header not found | keywords: no such file, no such file or directory, fatal error, header, h file, bluetoothserial.h, softwareserial.h, bluetooth serial, include, library not found, library missing, library not installed, cannot find, not found, compilation terminated, exit status 1, compilation error for board, error compiling | ask: Error: BluetoothSerial.h no such file or directory | next: trouble.upload, basics.getting_started | boards: all -->
# 🔧 Fix: "No such file or directory"

This error means the IDE cannot find a file the code needs. The usual reason is the **wrong board is selected**.

## 📝 Fix Steps
1. Open *Tools > Board* and choose **{{ide_board}}**.
{{#esp32}}
2. `BluetoothSerial.h` is part of the **ESP32 package**. If the board is set to Arduino Uno, the IDE cannot find it.
3. Not installed yet? Install **esp32 by Espressif Systems** in the Boards Manager.
4. Check that you downloaded the **ESP32** version of the code, not the Uno or Nano one.
{{/esp32}}
{{#avr}}
2. `SoftwareSerial.h` is built into the Arduino IDE. If it is missing, you may have the **ESP32** board selected, or you downloaded the ESP32 code.
3. Download the **{{board}}** version of the code from this page.
{{/avr}}
5. Do not rename the library file or move it.

## 💡 Important Notes
• Our code needs **no extra library**. If the IDE asks for one, the board or the file is wrong.
• Always read the **first red line** of the error.

<!-- id: err.no_port | feature: errors | kind: troubleshoot | title: No port in the list | keywords: no port, port not showing, port missing, port greyed, port grayed out, port is grey, no com port, com port missing, board not detected, board not found, not recognized, not recognised, usb not detected, computer does not see board, driver, usb driver, ch340, cp210x, ftdi, unknown device, device not recognized | ask: No port shows in the Arduino IDE | next: trouble.upload, trouble.nano_bootloader | boards: all -->
# 🔧 Fix: No Port Shows Up

The computer cannot see the board. Check these in order.

## 📝 Fix Steps
1. **Cable**: use a **data** USB cable. Many cables only charge.
2. **Another USB port**: plug into a different port, not a hub.
3. **Plug and unplug** the board while you watch *Tools > Port*. A new port should appear.
4. **Driver**: install the USB driver for the chip on your board:
   - **CH340** (many Nano and clone boards)
   - **CP210x** (many ESP32 boards)
5. Restart the computer after installing a driver.
6. Try the board on another computer, to know whether the board or the computer has the problem.

## 💡 Important Notes
• Look at the small chip near the USB socket. It says CH340 or CP210x.
• A board that never lights up may have no power. Check the cable again.

<!-- id: err.sync | feature: errors | kind: troubleshoot | title: Upload error: not in sync or timed out | keywords: not in sync, resp 0x00, stk500, stk500_getsync, avrdude, programmer is not responding, timed out, timed out waiting for packet header, failed to connect to esp32, failed to connect, connecting......, wrong boot mode, invalid head of packet, serial exception, upload failed, uploading error, a fatal error occurred | ask: Error: avrdude not in sync | next: trouble.upload, err.no_port | boards: esp32, uno -->
# 🔧 Fix: Upload Fails (Not in Sync / Timed Out)

The IDE reaches the port, but the board does not answer.

## 📝 Fix Steps
1. *Tools > Board*: choose **{{ide_board}}**.
2. *Tools > Port*: choose the port of your board. Unplug and plug again if unsure.
{{#esp32}}
3. When you see **Connecting......** in the black box, **press and hold the BOOT button** until the upload starts.
4. Unplug the wire from L298N **+5V** to the ESP32 **VIN** while you upload.
5. Lower the upload speed: *Tools > Upload Speed > 115200*.
{{/esp32}}
{{#avr}}
3. Unplug anything connected to pins **0 and 1**. (Our wiring does not use them.)
4. Unplug the wire from L298N **+5V** to the board while you upload.
{{/avr}}
6. Try another USB cable and another USB port.

## 💡 Important Notes
• Close the Serial Monitor before you upload.
• Fixed it? Plug the power wires back in after the upload is done.

<!-- id: err.port_busy | feature: errors | kind: troubleshoot | title: Port busy or access denied | keywords: port busy, port is busy, access denied, access is denied, permission denied, could not open port, cannot open port, port already in use, resource busy, serial port, port in use, cannot open com, can't open port, denied | ask: Error: could not open port, access denied | next: err.no_port, trouble.upload | boards: all -->
# 🔧 Fix: Port Busy or Access Denied

Another program is using the port, or your computer does not allow it.

## 📝 Fix Steps
1. **Close the Serial Monitor** and any other serial program (PuTTY, another IDE window).
2. **Close the second Arduino IDE** window if you opened two.
3. **Unplug and plug** the USB cable, then choose the port again.
4. On Linux: add yourself to the `dialout` group (`sudo usermod -a -G dialout $USER`), then log out and in.
5. Restart the IDE or the computer.

## 💡 Important Notes
• Phone apps and Bluetooth do not block the USB port.
• Only one program can use the USB port at a time.

<!-- id: err.too_big | feature: errors | kind: troubleshoot | title: Sketch too big | keywords: sketch too big, too big, not enough memory, program too big, text section exceeds, section exceeds, exceeds available space, low memory, out of memory, flash full, overflow, region overflowed, data section exceeds, memory full, global variables use | ask: Sketch too big | next: trouble.upload, mode.all_in_one | boards: all -->
# 🔧 Fix: Sketch Too Big

The code does not fit in the board memory.

## 📝 Fix Steps
1. **Use the right board** in *Tools > Board*: **{{ide_board}}**.
{{#esp32}}
2. Choose *Tools > Partition Scheme > Huge APP (3MB No OTA)* for more room.
{{/esp32}}
{{#avr}}
2. Use the **smaller** code file. The *All four features* sketch is the biggest. Try the single-feature file first.
3. Remove `Serial.print` lines you do not need.
{{/avr}}
4. Do not copy the same code twice into one sketch.

## 💡 Important Notes
• Our single-feature files always fit. The problem usually comes after code is merged or edited.
• A "low memory" warning can be ignored, but a "too big" error cannot.

<!-- id: err.guru | feature: errors | kind: troubleshoot | title: ESP32 crash (Guru Meditation) | keywords: guru meditation, guru meditation error, core 1 panic, core 0 panic, panicked, backtrace, loadprohibited, storeprohibited, stack canary, exception, abort called, rst:0xc, boot loop, boot looping, keeps restarting, restart loop, brownout detector, brownout detector was triggered, ets jun, rebooting | ask: Guru Meditation Error on my ESP32 | next: trouble.reset, basics.power | boards: esp32 -->
# 🔧 Fix: ESP32 Crash or Restart Loop

*Guru Meditation Error* means the ESP32 crashed and restarted. For this car there are two common reasons.

## 📝 Fix Steps
1. **Power first**: if the monitor also says *Brownout detector was triggered*, the battery is too weak. Use a fully charged 7–12V battery and check the wires.
2. **Right code for the board**: use the ESP32 version of the code and the board **ESP32 Dev Module**.
3. **Did you edit the code?** Undo your last change. A wrong pin number or an array that is too small can crash the board.
4. **Unplug the motors** and the sensors, upload again, and add them back one by one. The part that brings the crash back is the problem.
5. Upload the **motor test** first, to check the basics.

## 💡 Important Notes
• Copy the **first line** of the crash text when you ask for help. It tells the reason, for example *LoadProhibited*.
• Do not power the motors from USB.
