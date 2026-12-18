#include <LiquidCrystal.h>

// LCD connections: RS, E, D4, D5, D6, D7
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);

// Component pins
const int redLED = 6;
const int yellowLED = 7;
const int greenLED = 8;
const int buzzer = 9;

const int buttonPin = 10;

const int trigPin = A0;
const int echoPin = A1;

const int joystickX = A2;
const int joystickY = A3;

int currentMode = 0;
int lastButtonState = HIGH;

unsigned long lastButtonTime = 0;

const char* modes[] = {
  "DELIVERY",
  "DRONE SHOW",
  "SURVEILLANCE"
};

float getDistance() {
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);

  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);

  long duration = pulseIn(echoPin, HIGH, 30000);

  if (duration == 0) {
    return -1;
  }

  return duration * 0.0343 / 2;
}

void setup() {
  pinMode(redLED, OUTPUT);
  pinMode(yellowLED, OUTPUT);
  pinMode(greenLED, OUTPUT);

  pinMode(buzzer, OUTPUT);

  pinMode(buttonPin, INPUT_PULLUP);

  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);

  lcd.begin(16, 2);

  Serial.begin(9600);

  lcd.setCursor(0, 0);
  lcd.print("SKYGUARD NODE");
  lcd.setCursor(0, 1);
  lcd.print("SYSTEM STARTING");

  delay(2000);
  lcd.clear();
}

void loop() {

  // Read joystick
  int xValue = analogRead(joystickX);
  int yValue = analogRead(joystickY);

  // Read ultrasonic sensor
  float distance = getDistance();

  // Read mode button
  int buttonState = digitalRead(buttonPin);

  if (buttonState == LOW &&
      lastButtonState == HIGH &&
      millis() - lastButtonTime > 250) {

    currentMode = (currentMode + 1) % 3;
    lastButtonTime = millis();
  }

  lastButtonState = buttonState;

  // Reset indicators
  digitalWrite(redLED, LOW);
  digitalWrite(yellowLED, LOW);
  digitalWrite(greenLED, LOW);
  noTone(buzzer);

  // Illustrative proximity status
  if (distance >= 0 && distance < 20) {

    digitalWrite(redLED, HIGH);
    tone(buzzer, 1000);

  }
  else if (distance >= 20 && distance < 50) {

    digitalWrite(yellowLED, HIGH);

  }
  else {

    digitalWrite(greenLED, HIGH);

  }

  // LCD display
  lcd.setCursor(0, 0);
  lcd.print("MODE:           ");
  lcd.setCursor(6, 0);
  lcd.print(modes[currentMode]);

  lcd.setCursor(0, 1);

  if (distance < 0) {
    lcd.print("No Sensor Data  ");
  }
  else {
    lcd.print("Dist:");
    lcd.print(distance, 1);
    lcd.print("cm       ");
  }

  // Serial monitor
  Serial.print("Mode: ");
  Serial.print(modes[currentMode]);

  Serial.print(" | X: ");
  Serial.print(xValue);

  Serial.print(" | Y: ");
  Serial.print(yValue);

  Serial.print(" | Distance: ");
  Serial.println(distance);

  delay(100);
}
