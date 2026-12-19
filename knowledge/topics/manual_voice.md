<!-- id: manual.overview | feature: manual_voice | kind: concept | title: How phone and voice control works | keywords: manual, remote, control, control the car, control with phone, control car with phone, phone control, phone, app, voice, how does it work, how works, bluetooth control, rc, remote control, voice control, overview, commands | ask: How does phone and voice control work? | next: manual.wiring, manual.app_setup | video: manual_voice | boards: all -->
# 🎮 Manual and Voice Control — How It Works

You control the car from your **phone**, using buttons or your **voice**.

## 🔍 How it works (simple)
1. Your phone sends **one letter** over Bluetooth, for example **F**.
2. The {{board}} reads the letter.
3. The code decides: "F means forward", and the motors move.

## 🧭 Commands
| Letter | Action |
|--------|--------|
| F | Forward |
| B | Backward |
| L | Turn left |
| R | Turn right |
| S | Stop |
| 0–9 | Speed (0 slow, 9 fast) |

**Voice control** is the same thing. The phone app turns your spoken word ("forward") into the letter **F** and sends it.

## 💡 Important Notes
• Voice control needs an **Android phone** with a microphone.
• You do not need internet for Bluetooth control.

<!-- id: manual.wiring | feature: manual_voice | kind: wiring | title: Bluetooth wiring | keywords: bluetooth wiring, hc-05 wiring, hc05, hc-06, bluetooth connect, bluetooth pins, bluetooth module, txd, rxd, tx, rx, wire bluetooth, connect bluetooth, bluetooth connection | ask: How do I wire Bluetooth? | next: manual.app_setup, manual.code | video: hc05 | boards: all -->
{{#esp32}}
# 📶 Bluetooth Wiring (ESP32)

Good news: **there is nothing to wire.** The ESP32 has Bluetooth built in.

## 📝 Steps
1. Upload the phone control code (see the code guide).
2. Power the car.
3. On your phone, open Bluetooth settings and pair with **{{bt_name}}**.

## 💡 Important Notes
• You need the **original ESP32** (not ESP32-S3 or C3) for this code.
• Do not wire a Bluetooth module to the ESP32. It is not needed.
{{/esp32}}
{{#avr}}
# 📶 HC-05 Bluetooth Wiring

Your {{board}} has no Bluetooth, so you add the HC-05 module.

## 🔌 Pin Connection Table
{{table:bluetooth}}

## 📝 Connection Steps
1. **Power**: HC-05 **VCC** → {{board_short}} **5V**, HC-05 **GND** → board **GND**.
2. **Data from the phone**: HC-05 **TXD** → board pin **{{pin:HC05_TX}}**.
3. **Data to the phone**: board pin **{{pin:HC05_RX}}** → voltage divider → HC-05 **RXD**.

## ⚠️ Critical: Voltage divider on RXD
The HC-05 **RXD** pin accepts only **3.3V**, but your board sends **5V**. Build the divider:
```
{{pin:HC05_RX}} ──[ 1kΩ ]──┬── HC-05 RXD
                      │
                   [ 2kΩ ]
                      │
                     GND
```

## 💡 Important Notes
• We use pins {{pin:HC05_TX}} and {{pin:HC05_RX}} (not 0 and 1), so you can still upload code with the module connected.
• TXD goes to the board's receive pin, and RXD to the board's send pin. They are **crossed** on purpose.
• Fast blinking LED = waiting for the phone. Slow blinking = connected.
{{/avr}}

<!-- id: manual.app_setup | feature: manual_voice | kind: setup | title: Pair the phone and use the app | keywords: app, pair, pairing, connect phone, phone app, android, controller app, serial bluetooth terminal, bluetooth terminal, buttons, send, pin code, password, 1234, 0000, connect | ask: How do I connect my phone to the car? | next: voice.setup, manual.code | video: manual_voice | boards: all -->
# 📱 Connect Your Phone to the Car

Use an **Android** phone. Do these steps in order.

## 📝 Steps
1. Upload the phone control code and power the car.
2. Open the phone's **Bluetooth settings** and scan.
{{#esp32}}
3. Tap **{{bt_name}}** to pair. No PIN is needed.
{{/esp32}}
{{#avr}}
3. Tap **HC-05** to pair. The PIN is **1234** (some modules use **0000**).
{{/avr}}
4. Open a **Bluetooth serial / RC car controller app**. A good one for testing is *Serial Bluetooth Terminal*.
5. In the app, choose the paired device and tap **Connect**.
6. Send the letter **F**. The car should move forward. Send **S** to stop.

## 🧭 Set the buttons
Set each button to send one letter: ▲ = F, ▼ = B, ◀ = L, ▶ = R, ■ = S.

## 💡 Important Notes
• Pair first in the phone settings, **then** open the app.
• Close other apps that use Bluetooth, because only one phone can connect at a time.
• Test with the wheels lifted off the floor first.

<!-- id: manual.code | feature: manual_voice | kind: code | title: Phone and voice control code | keywords: code, sketch, program, manual code, bluetooth code, voice code, arduino code, example code, upload, software, phone control code, manual control code, voice control code | ask: Show me the phone and voice control code | next: voice.setup, manual.fix_no_response | video: manual_voice | boards: all -->
# 💻 Phone and Voice Control Code

This sketch reads letters from the phone and moves the car.

## 📝 Steps
1. Open Arduino IDE and paste the code below.
2. Choose board **{{ide_board}}** and your port.
3. Click **Upload**.
{{#esp32}}
   If it says *Connecting...*, hold the **BOOT** button on the board until the upload starts.
{{/esp32}}
{{#avr}}
   The HC-05 can stay connected, because we use pins {{pin:HC05_TX}} and {{pin:HC05_RX}} (not 0 and 1).
{{/avr}}
4. Pair your phone and send **F**, **B**, **L**, **R**, **S**.

## 💻 Code
{{code:manual_voice}}

## 🔍 How it works
• `BT.read()` reads the letter from the phone.
• `handleCommand()` decides what the letter means and calls `forward()`, `backward()`, and so on.
• The digits **0–9** change the speed.

## 💡 Important Notes
• The pins in the code are the same as in your wiring tables.
• Open the Serial Monitor to see each letter that arrives. This helps when you debug.

<!-- id: voice.setup | feature: manual_voice | kind: setup | title: Voice control setup | keywords: voice, voice command, speak, speech, microphone, say forward, voice app, voice control, words, talk, google voice, recognition, voice setup, voice commands, use voice commands, say commands, voice command app | ask: How do I set up voice control? | next: manual.fix_no_response, mode.all_in_one | video: manual_voice | boards: all -->
# 🎤 Voice Control Setup

Voice control uses the **same letters** as the buttons. The phone app only turns your voice into a letter.

## 🧭 Voice Command Table
| You say | App sends | Car does |
|---------|-----------|----------|
| "forward" | F | Goes forward |
| "back" | B | Goes backward |
| "left" | L | Turns left |
| "right" | R | Turns right |
| "stop" | S | Stops |

## 📝 Steps
1. Pair the phone and connect in your Bluetooth app (see the phone connection guide).
2. Open the **voice mode** of the app and allow the microphone.
3. For each word in the table, set the app to send the matching letter.
4. Say "forward". The car should move. Say "stop" to stop.

## 💡 Important Notes
• Speak clearly and hold the phone close. Noise can confuse the app.
• Always keep **stop** easy to say. Test it first.
• If your app cannot change the letters, change the letters inside `handleCommand()` in the code instead.
• Most phone voice recognition needs the phone's speech service. It may need internet on some phones, but the Bluetooth link to the car does not.

<!-- id: manual.fix_pairing | feature: manual_voice | kind: troubleshoot | title: Phone cannot find or pair with the car | keywords: cannot pair, not pairing, cant find, not showing, not visible, bluetooth not found, pair, pairing problem, doesnt appear, no bluetooth, cant connect, wont pair, not detected, hc-05 not showing, not discoverable | ask: My phone cannot find the car's Bluetooth | next: manual.fix_no_response, manual.app_setup | video: manual_voice | boards: all -->
# 🔧 Fix: Phone Cannot Find or Pair with the Car

Check these in order.

## 📝 Checklist
{{#esp32}}
1. **Code uploaded?** The Bluetooth name **{{bt_name}}** only appears after the phone control code is running. Upload it again.
2. **Right board chip?** Only the original **ESP32** has Bluetooth Classic. ESP32-S3 and C3 will not show up.
3. **Board powered?** Check the power LED. Try powering from USB.
4. **Old pairing?** Remove (forget) the old device in your phone's Bluetooth list, then scan again.
5. **iPhone?** iPhones cannot connect to this kind of Bluetooth. Use an Android phone.
{{/esp32}}
{{#avr}}
1. **HC-05 power?** The module's LED must blink. If it is dark, check VCC (5V) and GND.
2. **Blinking fast?** That is correct: it is waiting. A solid or slow LED means it is already connected to something.
3. **PIN code**: try **1234**, then **0000**.
4. **Old pairing?** Forget the device in your phone's Bluetooth list and scan again.
5. **iPhone?** iPhones cannot connect to an HC-05. Use an Android phone.
{{/avr}}

## 💡 Important Notes
• Stay within a few metres of the car while pairing.
• Only one phone can be connected at a time.

<!-- id: manual.fix_no_response | feature: manual_voice | kind: troubleshoot | title: Paired but the car does not move | keywords: paired but, connected but, no response, not responding, doesnt respond, nothing happens, car not moving, bluetooth connected, commands not working, wrong letters, no reaction, not reacting, phone connected, pressing buttons does nothing, buttons do nothing, nothing happens when i press, buttons not working, paired ok | ask: My phone is connected but the car does not move | next: motors.fix_not_moving, voice.setup | video: manual_voice | boards: all -->
# 🔧 Fix: Phone Is Connected but the Car Does Not Move

The Bluetooth link works, so we now check the letters and the motors.

## 📝 Checklist
1. **Open the Serial Monitor** (speed {{serial_baud}}). Send **F** from the phone. Do you see *Got: F*?
   - **Yes** → Bluetooth is fine. The problem is the motors: use the *Motors not moving* guide.
   - **No** → continue below.
{{#avr}}
2. **TX and RX crossed?** HC-05 **TXD** must go to pin **{{pin:HC05_TX}}**, and the board's pin **{{pin:HC05_RX}}** must go to HC-05 **RXD**.
3. **Speed**: the code uses 9600 for the HC-05. Most modules use 9600 by default.
{{/avr}}
{{#esp32}}
2. **Right device?** In the app, connect to **{{bt_name}}**, not another device.
{{/esp32}}
4. **Letters**: the app must send plain letters (F, B, L, R, S). Some apps add extra text; check the app settings.
5. **Capital letters** work. The code also accepts small letters.

## 💡 Important Notes
• Test the motors alone with the motor test code first.
• Make sure the battery is connected. USB alone cannot run the motors.
