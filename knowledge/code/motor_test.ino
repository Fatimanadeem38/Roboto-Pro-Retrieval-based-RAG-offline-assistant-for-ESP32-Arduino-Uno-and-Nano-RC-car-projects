/*
  Roboto RC Car - Motor test                 Board: {{BOARD}}
  Use this FIRST. It checks your wiring: the car will go
  forward, backward, left, right, then stop. Lift the wheels off
  the table for the first test.
*/
//@include pins
//@include motors

void setup() {
  Serial.begin({{SERIAL_BAUD}});
  motorsSetup();
  setSpeed(200);
  Serial.println("Motor test starts in 3 seconds...");
  delay(3000);
}

void loop() {
  Serial.println("Forward");  forward();   delay(1500);
  stopCar();                               delay(800);
  Serial.println("Backward"); backward();  delay(1500);
  stopCar();                               delay(800);
  Serial.println("Left");     spinLeft();  delay(1000);
  stopCar();                               delay(800);
  Serial.println("Right");    spinRight(); delay(1000);
  stopCar();                               delay(3000);
}
