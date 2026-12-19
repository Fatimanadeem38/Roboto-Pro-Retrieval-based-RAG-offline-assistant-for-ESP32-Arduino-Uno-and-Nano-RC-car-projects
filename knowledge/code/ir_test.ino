/*
  Roboto RC Car - IR sensor test             Board: {{BOARD}}
  Open the Serial Monitor (speed {{SERIAL_BAUD}}). Move each sensor over
  the black line and over the white floor and watch the numbers.
  You will learn if your sensor gives HIGH (1) or LOW (0) on the line.
*/
const int IR_LEFT = {{IR_LEFT}};
const int IR_CENTER = {{IR_CENTER}};
const int IR_RIGHT = {{IR_RIGHT}};

void setup() {
  Serial.begin({{SERIAL_BAUD}});
  pinMode(IR_LEFT, INPUT);
  pinMode(IR_CENTER, INPUT);
  pinMode(IR_RIGHT, INPUT);
}

void loop() {
  Serial.print("Left: ");   Serial.print(digitalRead(IR_LEFT));
  Serial.print("   Center: "); Serial.print(digitalRead(IR_CENTER));
  Serial.print("   Right: ");  Serial.println(digitalRead(IR_RIGHT));
  delay(200);
}
