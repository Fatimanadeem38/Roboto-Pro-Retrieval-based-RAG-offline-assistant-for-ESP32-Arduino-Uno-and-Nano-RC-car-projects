// ---------- Bluetooth ----------
//@if esp32
#include "BluetoothSerial.h"
#if !defined(CONFIG_BT_ENABLED) || !defined(CONFIG_BLUEDROID_ENABLED)
#error Bluetooth is not enabled. In Tools > Board choose "ESP32 Dev Module".
#endif
BluetoothSerial BT;
void btSetup() { BT.begin("{{BT_NAME}}"); }   // the phone will see this name
//@else
#include <SoftwareSerial.h>
SoftwareSerial BT({{HC05_TX}}, {{HC05_RX}});   // (board RX pin, board TX pin)
void btSetup() { BT.begin(9600); }             // HC-05 / HC-06 default speed
//@end
