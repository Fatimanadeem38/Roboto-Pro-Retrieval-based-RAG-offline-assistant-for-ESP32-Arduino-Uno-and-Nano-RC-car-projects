<!-- id: motors.wiring | feature: motors | kind: wiring | title: L298N motor driver wiring | keywords: l298n, motor driver, wiring, wire, connect, connection, pins, ena, enb, in1, in2, in3, in4, driver, motors, how to connect, where to connect | ask: How do I wire the L298N motor driver? | next: motors.test_code, motors.logic | video: motors | boards: all -->
# ⚙️ L298N Motor Driver Wiring Guide

Complete wiring for connecting the L298N motor driver to your {{board}}.

## 🔌 Pin Connection Table
{{table:motor}}

## 📝 Connection Steps
1. **Power connection**:
   - Battery **+** → L298N **+12V**
   - Battery **−** → L298N **GND**
   - L298N **GND** → board **GND** (common ground)
2. **Motor connection**:
   - Left motor wires → **OUT1** and **OUT2**
   - Right motor wires → **OUT3** and **OUT4**
   - If a motor spins the wrong way, swap its two wires.
3. **Control connection**:
   - **IN1–IN4** → the pins in the table (they set the direction).
   - **ENA** and **ENB** → the PWM pins in the table (they set the speed).
4. **Jumpers**: remove the small jumpers on **ENA** and **ENB**, so the board can control the speed.

## ⚠️ Critical: Common ground
The battery, the L298N and the {{board}} must all share **one GND**. Without it the car will not work correctly.

## 💡 Important Notes
• Connect **one motor first**, test it, then connect the second.
• The L298N can handle about **2A per motor**. It gets warm, which is normal.
• Never power the board and the L298N 5V wire from USB and battery at the same time.

<!-- id: motors.logic | feature: motors | kind: logic | title: Motor direction logic table | keywords: logic, table, direction, forward, backward, left, right, turn, stop, high, low, in1, in2, in3, in4, truth table, how to move | ask: What are the motor direction signals? | next: motors.speed, motors.test_code | video: motors | boards: all -->
# 🔧 Motor Control Logic

How to make the car move: set the four direction pins **HIGH** or **LOW**.

## 🧭 Direction Table
| Action | IN1 | IN2 | IN3 | IN4 | What happens |
|--------|-----|-----|-----|-----|--------------|
| Forward | HIGH | LOW | HIGH | LOW | Both wheels forward |
| Backward | LOW | HIGH | LOW | HIGH | Both wheels back |
| Left turn | LOW | LOW | HIGH | LOW | Only right wheel drives |
| Right turn | HIGH | LOW | LOW | LOW | Only left wheel drives |
| Spin left | LOW | HIGH | HIGH | LOW | Wheels go opposite ways |
| Spin right | HIGH | LOW | LOW | HIGH | Wheels go opposite ways |
| Stop | LOW | LOW | LOW | LOW | Car stops |

Your pins: IN1 = {{pin:IN1}}, IN2 = {{pin:IN2}}, IN3 = {{pin:IN3}}, IN4 = {{pin:IN4}}.

## 💡 Important Notes
• If **forward** makes the car go backward, swap the two wires of **both** motors (or swap the HIGH and LOW in the code).
• If only **one** wheel is reversed, swap the wires of that motor only.
• ENA and ENB must be on (or have a PWM value above 90) for the motors to move.

<!-- id: motors.speed | feature: motors | kind: wiring | title: Motor speed control | keywords: speed, control speed, change speed, faster, slower, pwm, enable, ena, enb, jumper, speed control, motor speed, setspeed, increase speed, decrease speed | ask: How do I control the motor speed? | next: basics.pwm, motors.test_code | video: motors | boards: all -->
# 🏎️ Motor Speed Control

You control the speed with the **ENA** and **ENB** pins and PWM.

## 🔌 Speed Pins
| L298N Pin | {{board_short}} Pin | Controls |
|-----------|---------------------|----------|
| ENA | {{pin:ENA}} | Left motor speed |
| ENB | {{pin:ENB}} | Right motor speed |

## 📝 Steps
1. **Remove** the two small jumpers on ENA and ENB.
2. Connect ENA and ENB to the pins in the table.
3. In code, call `setSpeed(value)`. The value goes from **0** (stop) to **255** (full speed).

## 🔍 Example
• `setSpeed(255);` → full speed
• `setSpeed(150);` → medium speed (good for line following)
• `setSpeed(90);` → very slow (lowest useful value)

## 💡 Important Notes
• Values below about 90 only make a humming sound.
• You do not need PWM? Keep the jumpers on and the motors always run at full speed.
{{#avr}}
• ENA and ENB must be PWM pins (3, 5, 6, 9, 10, 11). Yours are {{pin:ENA}} and {{pin:ENB}}, so they are correct.
{{/avr}}

<!-- id: motors.test_code | feature: motors | kind: code | title: Motor test code | keywords: code, sketch, program, test, motor test, test motors, example code, arduino code, upload, motor code, motor control code, check wiring | ask: Show me the motor test code | next: motors.fix_direction, manual.code | video: motors | boards: all -->
# 🧪 Motor Test Code

Upload this **first**. It checks your wiring: the car goes forward, backward, left and right, then stops.

## 📝 Steps
1. Lift the wheels off the table (or hold the car in your hand).
2. Open Arduino IDE and paste the code.
3. Choose board **{{ide_board}}** and your port, then click **Upload**.
4. Connect the battery. The car starts moving after 3 seconds.

## 💻 Code
{{code:motor_test}}

## 💡 Important Notes
• The pins in the code are already the same as your wiring table.
• If a wheel goes the wrong way, swap that motor's two wires.
• Nothing moves? Check the common ground and the battery first.

<!-- id: motors.fix_direction | feature: motors | kind: troubleshoot | title: Motor spins the wrong way | keywords: wrong way, wrong direction, reverse, reversed, opposite, backwards, goes backward, spin wrong, inverted, swap, moves backward, going backward, backwards, reverse, reversed, goes the other way | ask: My motor spins the wrong way | next: motors.logic, motors.fix_not_moving | video: motors | boards: all -->
# 🔄 Fix: Motor Spins the Wrong Way

This is very common and easy to fix. Nothing is broken.

## 📝 Fix Steps
1. **One wheel** is reversed → swap the **two wires of that motor** on the L298N (for example OUT1 and OUT2).
2. **Both wheels** are reversed → swap the wires on both motors.
3. Test again with the motor test code.

## 💡 Important Notes
• You can also swap the HIGH and LOW values in the code, but swapping the wires is easier.
• Do this with the battery disconnected.

<!-- id: motors.fix_not_moving | feature: motors | kind: troubleshoot | title: Motors not moving | keywords: not moving, not working, motor not spinning, no movement, dead, doesnt move, wont move, hums, humming, slow, weak, stuck, not spinning, motor problem, car not moving, wheels not turning, wheel not rotating, not spinning, wheels stuck, car does not move, car not moving, wheels dont move, motors do nothing, motor does nothing, motors dead, motors silent, no motor movement, motors not responding | ask: My motors are not moving | next: basics.common_ground, basics.power | video: motors | boards: all -->
# 🔧 Fix: Motors Are Not Moving

Check these in order. Most problems are found in the first three.

## 📝 Checklist
1. **Battery**: is it charged and connected to **+12V** and **GND** on the L298N? Does the L298N power LED glow?
2. **Common ground**: is the L298N GND connected to the {{board}} GND?
3. **Jumpers**: with PWM, ENA and ENB must go to the pins {{pin:ENA}} and {{pin:ENB}}. If a jumper is on and the pin is also connected, remove the jumper.
4. **Direction pins**: IN1–IN4 on {{pin:IN1}}, {{pin:IN2}}, {{pin:IN3}}, {{pin:IN4}}.
5. **One motor at a time**: connect a single motor and run the motor test.
6. **Humming but not turning**: the speed value is too low, or the battery is weak. Try `setSpeed(255)`.

## 💡 Important Notes
• Use the motor test sketch to find out if the problem is wiring or code.
• Loose jumper wires are a very common cause. Push each wire in again.
