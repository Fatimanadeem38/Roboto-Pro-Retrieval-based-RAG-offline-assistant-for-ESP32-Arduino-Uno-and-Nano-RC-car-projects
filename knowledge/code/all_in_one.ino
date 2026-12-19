/*
  Roboto RC Car - All four features in ONE sketch     Board: {{BOARD}}

  Send these letters from your phone (or voice app):
    M = manual mode (default)
    O = obstacle avoidance mode
    T = line tracking mode
  In manual mode:  F B L R S  and  0..9 for speed.
  In any mode, S stops the car and goes back to manual mode.
*/
//@include pins
//@include motors
//@include bt

const int SAFE_DISTANCE_CM = 20;
const int LINE_LEVEL = HIGH;      // change to LOW if the car runs away from the line

enum Mode { MANUAL, OBSTACLE, LINE };
Mode mode = MANUAL;
int lastSide = 0;

long readDistanceCm() {
  digitalWrite(TRIG, LOW);  delayMicroseconds(2);
  digitalWrite(TRIG, HIGH); delayMicroseconds(10);
  digitalWrite(TRIG, LOW);
  long duration = pulseIn(ECHO, HIGH, 30000);
  if (duration == 0) return 400;
  return (long)(duration * 0.034 / 2);
}

bool onLine(int pin) { return digitalRead(pin) == LINE_LEVEL; }

void obstacleStep() {
  long d = readDistanceCm();
  if (d < SAFE_DISTANCE_CM) {
    stopCar();   delay(150);
    backward();  delay(350);
    stopCar();   delay(100);
    spinRight(); delay(400);
    stopCar();   delay(100);
  } else {
    forward();
  }
}

void lineStep() {
  bool L = onLine(IR_LEFT), C = onLine(IR_CENTER), R = onLine(IR_RIGHT);
  if (L && C && R)            stopCar();
  else if (C && !L && !R)     forward();
  else if (L && !R)         { turnLeft();  lastSide = -1; }
  else if (R && !L)         { turnRight(); lastSide = 1;  }
  else if (!L && !C && !R)  { if (lastSide < 0) spinLeft(); else spinRight(); }
  else                        forward();
}

void handleCommand(char c) {
  c = toupper(c);
  if (c == 'M') { mode = MANUAL;   stopCar(); setSpeed(200); return; }
  if (c == 'O') { mode = OBSTACLE; setSpeed(170); return; }
  if (c == 'T') { mode = LINE;     setSpeed(150); return; }
  if (c == 'S') { mode = MANUAL;   stopCar();     return; }

  if (mode != MANUAL) return;      // other letters only work in manual mode
  switch (c) {
    case 'F': forward();   break;
    case 'B': backward();  break;
    case 'L': turnLeft();  break;
    case 'R': turnRight(); break;
    default:
      if (c >= '0' && c <= '9') setSpeed(map(c - '0', 0, 9, 90, 255));
      break;
  }
}

void setup() {
  Serial.begin({{SERIAL_BAUD}});
  pinMode(TRIG, OUTPUT);
  pinMode(ECHO, INPUT);
  pinMode(IR_LEFT, INPUT);
  pinMode(IR_CENTER, INPUT);
  pinMode(IR_RIGHT, INPUT);
  motorsSetup();
  btSetup();
  Serial.println("Car ready. M = manual, O = obstacle, T = line tracking.");
}

void loop() {
  if (BT.available()) handleCommand(BT.read());
  if (mode == OBSTACLE) obstacleStep();
  if (mode == LINE)     lineStep();
  delay(20);
}
