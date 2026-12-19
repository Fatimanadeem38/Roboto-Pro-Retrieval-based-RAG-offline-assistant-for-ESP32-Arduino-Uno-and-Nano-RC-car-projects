/*
  Roboto RC Car - Line following             Board: {{BOARD}}

  Three IR sensors look at the floor: left, center, right.
  Rules:
    only center on the line  -> go forward
    left sensor on the line  -> turn left
    right sensor on the line -> turn right
    all three on the line    -> stop (junction or end)
    no sensor on the line    -> turn towards the side where we saw the line last
*/
//@include pins
//@include motors

// Run ir_test first. If your sensor gives HIGH on the black line keep HIGH.
// If the car drives away from the line, change this to LOW.
const int LINE_LEVEL = HIGH;

int lastSide = 0;   // -1 = line was on the left, +1 = on the right

bool onLine(int pin) { return digitalRead(pin) == LINE_LEVEL; }

void setup() {
  Serial.begin({{SERIAL_BAUD}});
  pinMode(IR_LEFT, INPUT);
  pinMode(IR_CENTER, INPUT);
  pinMode(IR_RIGHT, INPUT);
  motorsSetup();
  setSpeed(150);                  // slow is better for line following
  delay(2000);
}

void loop() {
  bool L = onLine(IR_LEFT);
  bool C = onLine(IR_CENTER);
  bool R = onLine(IR_RIGHT);

  if (L && C && R) {
    stopCar();
  } else if (C && !L && !R) {
    forward();
  } else if (L && !R) {
    turnLeft();  lastSide = -1;
  } else if (R && !L) {
    turnRight(); lastSide = 1;
  } else if (!L && !C && !R) {
    if (lastSide < 0) spinLeft(); else spinRight();   // look for the line again
  } else {
    forward();
  }
}
