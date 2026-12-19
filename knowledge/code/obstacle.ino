/*
  Roboto RC Car - Obstacle avoidance         Board: {{BOARD}}

  The car drives forward. If something is closer than SAFE_DISTANCE_CM,
  it stops, backs up a little, turns right and goes on.
*/
//@include pins
//@include motors

const int SAFE_DISTANCE_CM = 20;   // make it bigger if the car hits things

// Returns the distance in cm. Returns 400 when nothing is in front.
long readDistanceCm() {
  digitalWrite(TRIG, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG, HIGH);
  delayMicroseconds(10);          // a 10 microsecond pulse starts the measurement
  digitalWrite(TRIG, LOW);

  long duration = pulseIn(ECHO, HIGH, 30000);   // wait up to 30 ms for the echo
  if (duration == 0) return 400;                // no echo = nothing close
  return (long)(duration * 0.034 / 2);          // sound: 0.034 cm per microsecond, there and back
}

void setup() {
  Serial.begin({{SERIAL_BAUD}});
  pinMode(TRIG, OUTPUT);
  pinMode(ECHO, INPUT);
  motorsSetup();
  setSpeed(170);
  delay(2000);                    // time to put the car on the floor
}

void loop() {
  long d = readDistanceCm();
  Serial.print("Distance (cm): ");
  Serial.println(d);

  if (d < SAFE_DISTANCE_CM) {
    stopCar();   delay(150);
    backward();  delay(350);
    stopCar();   delay(100);
    spinRight(); delay(400);
    stopCar();   delay(100);
  } else {
    forward();
  }
  delay(40);
}
