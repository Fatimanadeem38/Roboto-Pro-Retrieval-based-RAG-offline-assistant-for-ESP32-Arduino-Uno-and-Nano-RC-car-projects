<!-- id: obstacle.overview | feature: obstacle | kind: concept | title: How obstacle avoidance works | keywords: obstacle, avoid, avoidance, hurdle, how does it work, how works, ultrasonic, distance, sonar, detect, overview, sensor works, hc-sr04, hcsr04, avoid objects, collision | ask: How does obstacle avoidance work? | next: obstacle.wiring, obstacle.logic | video: obstacle | boards: all -->
# 🚧 Obstacle Avoidance — How It Works

The car uses an **ultrasonic sensor (HC-SR04)** like a bat uses sound. It "sees" things in front of it.

## 🔍 How it works (simple)
1. The sensor sends a **short sound pulse** (too high for people to hear) from the **Trig** pin.
2. The sound hits an object and **bounces back**.
3. The **Echo** pin stays HIGH for as long as the sound took to travel.
4. The code turns that time into distance:

`distance (cm) = time (microseconds) × 0.034 ÷ 2`

We divide by 2 because the sound goes there **and back**.

## 🧭 What the car does
• Nothing close → drive forward.
• Object closer than the safe distance (20 cm in our code) → stop, back up, turn, and go on.

## 💡 Important Notes
• The sensor measures about **2 cm to 400 cm** in a straight line.
• Soft things (cloth, foam) and sharp angles can reflect the sound badly.

<!-- id: obstacle.wiring | feature: obstacle | kind: wiring | title: Ultrasonic sensor wiring | keywords: ultrasonic wiring, hc-sr04 wiring, hcsr04, sonar wiring, trig, echo, trigger, ultrasonic pins, ultrasonic connection, connect ultrasonic, wire ultrasonic, distance sensor wiring, where to connect, sensor connection | ask: How do I wire the ultrasonic sensor? | next: obstacle.code, basics.voltage_divider | video: obstacle | boards: all -->
# 📡 Ultrasonic Sensor (HC-SR04) Wiring Guide

Complete wiring for the HC-SR04 and your {{board}}.

## 🔌 Pin Connection Table
{{table:ultrasonic}}

## 📝 Connection Steps
1. **Power**: HC-SR04 **VCC** → {{#esp32}}ESP32 **VIN (5V)**{{/esp32}}{{#avr}}{{board_short}} **5V**{{/avr}}, and **GND** → board **GND**.
2. **Trig**: HC-SR04 **Trig** → pin **{{pin:TRIG}}**.
{{#esp32}}
3. **Echo**: HC-SR04 **Echo** → voltage divider → pin **{{pin:ECHO}}** (see the warning).
{{/esp32}}
{{#avr}}
3. **Echo**: HC-SR04 **Echo** → pin **{{pin:ECHO}}** (directly, no divider).
{{/avr}}
4. Mount the sensor at the **front** of the car, pointing forward and slightly up from the floor.

{{#esp32}}
## ⚠️ Critical: Voltage divider on Echo
The Echo pin sends **5V**, but the ESP32 only accepts **3.3V**. Without a divider the ESP32 pin can be damaged.
```
Echo ──[ 1kΩ ]──┬── {{pin:ECHO}}
                │
             [ 2kΩ ]
                │
               GND
```
{{/esp32}}
{{#avr}}
## ✅ No divider needed
Your {{board}} works at 5V, the same as the HC-SR04. The Echo wire connects directly.
{{/avr}}

## 💡 Important Notes
• The sensor **needs 5V** to work well. 3.3V power gives poor range.
• Keep the sensor away from the wheels and wires. Nothing should block the two "eyes".
• Trig and Echo can be swapped in the code if you wire them the other way.

<!-- id: obstacle.logic | feature: obstacle | kind: logic | title: Obstacle avoidance logic | keywords: logic, decision, algorithm, what does the car do, steps, turn, stop, back, behaviour, behavior, rules, flow, how car decides, decide, how does it decide, something in front, in front of the car, when it detects, what happens when blocked | ask: What decisions does the car make? | next: obstacle.code, obstacle.tuning | video: obstacle | boards: all -->
# 🧠 Obstacle Avoidance Logic

The car repeats this loop all the time:

## 🔁 Loop
| Step | Car action |
|------|-----------|
| 1. Measure the distance | Read the ultrasonic sensor |
| 2. Is it **less than 20 cm**? | If no → drive **forward** and go back to step 1 |
| 3. Stop | Motors off for a moment |
| 4. Back up | Reverse a little (about 0.35 seconds) |
| 5. Turn | Spin right (about 0.4 seconds) |
| 6. Continue | Go back to step 1 |

## 💡 Important Notes
• The numbers (20 cm, 0.35 s, 0.4 s) can be changed in the code to suit your car.
• Heavier or faster cars need a bigger safe distance.

<!-- id: obstacle.code | feature: obstacle | kind: code | title: Obstacle avoidance code | keywords: code, sketch, program, obstacle code, ultrasonic code, hc-sr04 code, arduino code, example code, upload, distance code, pulsein, avoid code, obstacle avoidance code, ultrasonic sensor code | ask: Show me the obstacle avoidance code | next: obstacle.tuning, obstacle.fix | video: obstacle | boards: all -->
# 💻 Obstacle Avoidance Code

This sketch drives forward and avoids things in front of the car.

## 📝 Steps
1. Wire the ultrasonic sensor (see the wiring guide).
2. Paste the code in Arduino IDE, choose board **{{ide_board}}**, and click **Upload**.
3. Open the Serial Monitor (speed {{serial_baud}}) to see the distance numbers.
4. Put the car on the floor. It starts after 2 seconds.

## 💻 Code
{{code:obstacle}}

## 🔍 How it works
• `readDistanceCm()` sends the 10 µs pulse and measures the echo time.
• If the distance is below `SAFE_DISTANCE_CM`, the car stops, backs up and turns.
• Otherwise it drives forward.

## 💡 Important Notes
• Test with your hand in front of the sensor, with the wheels lifted.
• The pins (Trig {{pin:TRIG}}, Echo {{pin:ECHO}}) match your wiring table.

<!-- id: obstacle.tuning | feature: obstacle | kind: concept | title: Tune obstacle avoidance | keywords: tune, tuning, improve, better, distance, threshold, safe distance, hits, crash, too late, turns too much, turn angle, speed, adjust, change distance, bumps, more accurate, accuracy, accurate, precise, make detection better, improve detection, stop earlier, stops too late, brake earlier, stop before the obstacle, hits the wall | ask: How do I make obstacle avoidance work better? | next: obstacle.fix, motors.speed | video: obstacle | boards: all -->
# 🎛️ Tune Obstacle Avoidance

Small changes in the code make a big difference.

## 📝 What to change
| Problem | Change in code |
|---------|----------------|
| Car hits things | Increase `SAFE_DISTANCE_CM` (try 30) or lower `setSpeed(...)` |
| Car turns too far | Make the `spinRight()` time shorter (for example `delay(300)`) |
| Car does not turn enough | Make the `spinRight()` time longer |
| Car stops for no reason | Decrease `SAFE_DISTANCE_CM` or check the wiring |

## 💡 Important Notes
• Change **one thing at a time** and test.
• A slower car has more time to react. Try `setSpeed(140)` first.
• Mount the sensor firmly. A shaking sensor gives bad readings.

<!-- id: obstacle.fix | feature: obstacle | kind: troubleshoot | title: Ultrasonic sensor problems | keywords: not working, wrong reading, always 0, always 400, random, jumping, no reading, zero, error, problem, fix, sensor not working, wrong distance, ultrasonic problem, stuck, keeps stopping, issue | ask: My ultrasonic sensor gives wrong readings | next: obstacle.wiring, basics.common_ground | video: obstacle | boards: all -->
# 🔧 Fix: Ultrasonic Sensor Problems

Open the Serial Monitor and look at the numbers. They tell you what is wrong.

## 📝 What the numbers mean
| You see | Likely cause | Fix |
|---------|--------------|-----|
| Always **400** | No echo is coming back | Check Echo wire and 5V power. Check Trig and Echo are not swapped |
| Always **0** or tiny | Echo wire shorted, or the sensor is touching something | Check the wiring and the sensor position |
| Numbers jump around | Noise or a bad ground | Connect all GND wires together. Mount the sensor firmly |
| Wrong distance | Object is soft or at an angle | Test with a flat hard object, such as a book |

## ✅ Checklist
1. **VCC** must be **5V**, not 3.3V.
2. **Trig** → {{pin:TRIG}} and **Echo** → {{pin:ECHO}}, exactly as in the table.
{{#esp32}}
3. The **voltage divider** (1kΩ and 2kΩ) must be correct. A wrong divider gives no signal.
{{/esp32}}
{{#avr}}
3. Make sure the pins in the code match your wiring.
{{/avr}}
4. All **GND** wires must be connected together.

## 💡 Important Notes
• Test the sensor alone (without motors) first.
• Motors can make electrical noise. A strong, fully charged battery helps.
