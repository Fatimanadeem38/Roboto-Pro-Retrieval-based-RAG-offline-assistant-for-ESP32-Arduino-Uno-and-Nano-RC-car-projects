<!-- id: line.overview | feature: line | kind: concept | title: How line following works | keywords: line, follow, following, line follower, line following, track, how does it work, how works, ir, infrared, black line, white, overview, path, line tracking | ask: How does line following work? | next: line.wiring, line.logic | video: line | boards: all -->
# 🛣️ Line Following — How It Works

The car follows a **black line** on a **white floor** using **IR (infrared) sensors**.

## 🔍 How it works (simple)
1. Each sensor has an **IR light** and an **IR eye** that point at the floor.
2. A **white** floor reflects a lot of light back to the eye.
3. A **black** line absorbs the light, so very little comes back.
4. The sensor sends a **HIGH or LOW** signal to the board, so the board knows where the line is.

We use **three sensors**: left, center and right. Together they tell the car whether to go straight or turn.

## 💡 Important Notes
• Some sensor modules give **HIGH on the line** and others give **LOW**. Our code has one setting to flip this.
• Use a black line (electrical tape) on a light floor. Shiny floors can confuse the sensors.
• Bright sunlight also contains IR light and can disturb the sensors.

<!-- id: line.wiring | feature: line | kind: wiring | title: IR sensor wiring | keywords: ir wiring, ir sensor wiring, line sensor wiring, ir pins, infrared wiring, connect ir, wire ir, ir connection, line sensor pins, out pin, sensor pins, ir sensor connection, where to connect ir, connect line sensor | ask: How do I wire the IR line sensors? | next: line.calibration, line.code | video: line | boards: all -->
# 🟢 IR Line Sensor Wiring Guide

Complete wiring for three IR line sensors and your {{board}}.

## 🔌 Pin Connection Table
{{table:ir}}

## 📝 Connection Steps
1. **Power**: connect **VCC** of all three sensors to the {{board_short}} **{{sensor_power_pin}}** pin.
2. **Ground**: connect **GND** of all three sensors to the board **GND**.
3. **Signal**: connect each sensor **OUT** pin to its board pin from the table.
4. **Mount** the sensors at the **front**, close to the floor, in a row: left, center, right. Place them about as wide apart as the line is wide.

## ⚠️ Critical: Power the sensors correctly
{{#esp32}}
Use the **3.3V** pin for the IR sensors. Then their signal is 3.3V, which is safe for the ESP32. Do **not** power them with 5V.
{{/esp32}}
{{#avr}}
Use the **5V** pin for the IR sensors. Your {{board}} works at 5V, so this is safe.
{{/avr}}

## 💡 Important Notes
{{#esp32}}
• Pins 34, 35 and 39 are **input-only** pins. This is perfect for sensors, because sensors only send signals in.
{{/esp32}}
• The distance between the sensor and the floor matters. See the calibration guide.
• Use the same type of sensor module for all three.

<!-- id: line.logic | feature: line | kind: logic | title: Line following logic | keywords: logic, decision, algorithm, turn, left, right, center, what does the car do, rules, table, sensor values, behaviour, behavior, how car decides, lost line | ask: What decisions does the line following car make? | next: line.code, line.calibration | video: line | boards: all -->
# 🧠 Line Following Logic

The car reads the three sensors again and again and follows this table. **On** means the sensor sees the black line.

## 🧭 Decision Table
| Left | Center | Right | Meaning | Car does |
|------|--------|-------|---------|----------|
| off | **on** | off | Line is in the middle | Forward |
| **on** | any | off | Line is on the left | Turn left |
| off | any | **on** | Line is on the right | Turn right |
| **on** | **on** | **on** | Junction or end | Stop |
| off | off | off | Line is lost | Turn towards the side where the line was seen last |

## 💡 Important Notes
• Slow speed (about `setSpeed(150)`) makes line following much easier.
• If the car lost the line at a sharp corner, lower the speed.

<!-- id: line.code | feature: line | kind: code | title: Line following code | keywords: code, sketch, program, line code, line follower code, ir code, arduino code, example code, upload, line following code, line follow code, ir sensor code | ask: Show me the line following code | next: line.calibration, line.fix | video: line | boards: all -->
# 💻 Line Following Code

This sketch makes the car follow a black line.

## 📝 Steps
1. Wire the three IR sensors (see the wiring guide).
2. **Run the IR test first** (see the calibration guide) so you know if your sensor gives HIGH or LOW on the line.
3. Paste this code in Arduino IDE, choose board **{{ide_board}}**, and **Upload**.
4. Put the car on the line. It starts after 2 seconds.

## 💻 Code
{{code:line_follow}}

## 🔍 How it works
• `onLine()` checks if a sensor sees the line.
• The `if` rules follow the decision table: centre = forward, left = turn left, right = turn right.
• `LINE_LEVEL` is the one setting to change if the car drives **away** from the line.

## 💡 Important Notes
• The pins in the code match your wiring table.
• Start with a wide, simple track (a big oval) before trying sharp corners.

<!-- id: line.calibration | feature: line | kind: setup | title: Test and calibrate IR sensors | keywords: calibrate, calibration, test, test sensor, sensitivity, potentiometer, adjust, trim, threshold, height, distance from floor, led, serial monitor, check sensor, ir test, tune | ask: How do I test and calibrate the IR sensors? | next: line.code, line.fix | video: line | boards: all -->
# 🎯 Test and Calibrate the IR Sensors

Do this before the line following code. It takes five minutes and saves a lot of trouble.

## 📝 Steps
1. Upload the **IR test** code below and open the Serial Monitor (speed {{serial_baud}}).
2. Hold the car so a sensor is over the **white floor**. Write down the number (0 or 1).
3. Move the sensor over the **black line**. The number should change.
4. Note: does the sensor give **1 on the black line** or **0**?
   - 1 on the line → keep `LINE_LEVEL = HIGH` in the line code.
   - 0 on the line → change it to `LINE_LEVEL = LOW`.
5. If the number does not change, turn the small **potentiometer** (blue box with a screw) on the sensor with a small screwdriver until it does. The module LED usually changes too.
6. Check all three sensors the same way.

## 💻 IR Test Code
{{code:ir_test}}

## 💡 Important Notes
• Hold the sensors about **5–10 mm** above the floor. Too high and they do not work.
• Test in the place where the car will run. Light changes the result.
• All three sensors should give the same result over the same surface.

<!-- id: line.fix | feature: line | kind: troubleshoot | title: Line following problems | keywords: not working, problem, fix, goes away, wrong way, loses line, lost line, spins, circles, zigzag, wobbles, shaking, doesnt follow, wont follow, ir not working, sensor not working, always on, never detects, runs off, off the line, leaves line | ask: My line following car does not follow the line | next: line.calibration, motors.speed | video: line | boards: all -->
# 🔧 Fix: Line Following Problems

Find your problem in the table.

## 📝 Problem Table
| What you see | Likely cause | Fix |
|--------------|--------------|-----|
| Car drives **away** from the line | Sensor level is reversed | Change `LINE_LEVEL` from HIGH to LOW (or LOW to HIGH) |
| Car spins in circles | Left and right sensors swapped, or a motor reversed | Swap the left and right sensor wires. Check the motor directions |
| Car shakes left and right | Too fast, or sensors too close together | Lower the speed to about 130. Move the sensors a little apart |
| Car loses the line on corners | Too fast | Lower the speed. Use a wider line |
| A sensor is always "on" | Sensitivity too high, or the sensor is too close to the floor | Turn the potentiometer, and lift the sensor a little |
| A sensor never "sees" the line | Sensor too high, or the line is not dark enough | Lower the sensor to 5–10 mm. Use black electrical tape |

## 💡 Important Notes
• Run the **IR test** first to know what each sensor sees.
• Keep sunlight off the sensors. Test indoors.
• Check the sensor power again. {{#esp32}}ESP32 sensors use the **3.3V** pin.{{/esp32}}{{#avr}}Sensors use the **5V** pin.{{/avr}}
