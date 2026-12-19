// ---------- Motor control ----------
int speedValue = 200;   // 0 = stopped, 255 = full speed

//@if esp32
// The ESP32 makes PWM with "LEDC". This works on old and new ESP32 cores.
#if ESP_ARDUINO_VERSION_MAJOR >= 3
void pwmSetup() { ledcAttach(ENA, 1000, 8); ledcAttach(ENB, 1000, 8); }
void pwmWrite(int pin, int duty) { ledcWrite(pin, duty); }
#else
void pwmSetup() {
  ledcSetup(0, 1000, 8); ledcAttachPin(ENA, 0);
  ledcSetup(1, 1000, 8); ledcAttachPin(ENB, 1);
}
void pwmWrite(int pin, int duty) { ledcWrite(pin == ENA ? 0 : 1, duty); }
#endif
//@else
// Uno / Nano: analogWrite works on pins 3, 5, 6, 9, 10, 11.
void pwmSetup() {}
void pwmWrite(int pin, int duty) { analogWrite(pin, duty); }
//@end

void setSpeed(int s) { speedValue = constrain(s, 0, 255); }

// a1,a2 = left motor.  b1,b2 = right motor.
void setMotors(int a1, int a2, int b1, int b2) {
  digitalWrite(IN1, a1); digitalWrite(IN2, a2);
  digitalWrite(IN3, b1); digitalWrite(IN4, b2);
  pwmWrite(ENA, speedValue);
  pwmWrite(ENB, speedValue);
}

void forward()   { setMotors(HIGH, LOW,  HIGH, LOW);  }
void backward()  { setMotors(LOW,  HIGH, LOW,  HIGH); }
void turnLeft()  { setMotors(LOW,  LOW,  HIGH, LOW);  }  // only the right wheel drives
void turnRight() { setMotors(HIGH, LOW,  LOW,  LOW);  }  // only the left wheel drives
void spinLeft()  { setMotors(LOW,  HIGH, HIGH, LOW);  }  // wheels go opposite ways
void spinRight() { setMotors(HIGH, LOW,  LOW,  HIGH); }

void stopCar() {
  setMotors(LOW, LOW, LOW, LOW);
  pwmWrite(ENA, 0);
  pwmWrite(ENB, 0);
}

void motorsSetup() {
  pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT); pinMode(IN4, OUTPUT);
  pinMode(ENA, OUTPUT); pinMode(ENB, OUTPUT);
  pwmSetup();
  stopCar();
}
