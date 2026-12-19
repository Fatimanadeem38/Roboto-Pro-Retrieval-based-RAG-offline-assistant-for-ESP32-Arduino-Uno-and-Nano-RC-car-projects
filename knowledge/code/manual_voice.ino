/*
  Roboto RC Car - Manual + Voice control     Board: {{BOARD}}

  The phone sends ONE letter, the car moves:
    F = forward   B = backward   L = left   R = right   S = stop
    0..9 = speed (0 slow, 9 fast)

  Voice control uses the same letters: set your voice app so that
  "forward" sends F, "back" sends B, "left" sends L, "right" sends R,
  "stop" sends S.
*/
//@include pins
//@include motors
//@include bt

void handleCommand(char c) {
  c = toupper(c);
  switch (c) {
    case 'F': forward();   break;
    case 'B': backward();  break;
    case 'L': turnLeft();  break;
    case 'R': turnRight(); break;
    case 'S': stopCar();   break;
    default:
      if (c >= '0' && c <= '9') {
        setSpeed(map(c - '0', 0, 9, 90, 255));   // never below 90, motors need power
      }
      break;   // ignore anything else (like new-line characters)
  }
}

void setup() {
  Serial.begin({{SERIAL_BAUD}});
  motorsSetup();
  btSetup();
  Serial.println("Car ready. Pair your phone and send F, B, L, R or S.");
}

void loop() {
  if (BT.available()) {
    char c = BT.read();
    Serial.print("Got: ");
    Serial.println(c);
    handleCommand(c);
  }
}
