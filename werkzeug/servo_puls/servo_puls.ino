// Servo-Pulse für die Strommessung bei 7,4 V und 8,4 V (der ReadyToSky-Tester verträgt nur 6 V).
// Arduino Uno R4 WiFi (oder Uno R3). Servo-Signal an Pin 9.
// Verdrahtung: Servo rot/braun ans Labornetzteil, orange an Pin 9, Arduino-GND an die schwarze Klemme (gemeinsame Masse!).
// Der Arduino bekommt seinen Strom über USB vom Mac, NIE vom Servo-Netzteil.
//
// Befehle über den seriellen Monitor (115200 Baud, Zeilenende "Neue Zeile"):
//   1500     Pulsbreite in µs setzen (500 bis 2500), 1500 = Mitte
//   m        Mitte (1500)
//   s        Schwenken 1000 <-> 2000 µs, bis ein anderer Befehl kommt
//   x        Pulse aus (Servo hält nicht mehr, zieht kaum Strom)
// Nach dem Einschalten sendet der Sketch KEINE Pulse, damit der Servo nicht unerwartet losfährt.

#include <Servo.h>

const int SERVO_PIN = 9;
Servo servo;
bool schwenken = false;
int ziel = 1500;
unsigned long letzter = 0;
int richtung = 1;

void setzen(int us) {
  us = constrain(us, 500, 2500);
  if (!servo.attached()) servo.attach(SERVO_PIN, 500, 2500);
  servo.writeMicroseconds(us);
  ziel = us;
  Serial.print("Puls ");
  Serial.print(us);
  Serial.println(" us");
}

void setup() {
  Serial.begin(115200);
  while (!Serial && millis() < 3000) {}
  Serial.println("Servo-Puls bereit. Pulse sind AUS. Befehle: 1500 | m | s | x");
}

void loop() {
  if (Serial.available()) {
    String z = Serial.readStringUntil('\n');
    z.trim();
    if (z == "m") { schwenken = false; setzen(1500); }
    else if (z == "s") { schwenken = true; Serial.println("Schwenken 1000 <-> 2000 us"); if (!servo.attached()) setzen(1500); }
    else if (z == "x") { schwenken = false; servo.detach(); Serial.println("Pulse AUS"); }
    else if (z.length() > 0 && isDigit(z[0])) { schwenken = false; setzen(z.toInt()); }
    else if (z.length() > 0) { Serial.println("Unbekannt. Befehle: 1500 | m | s | x"); }
  }
  if (schwenken && millis() - letzter > 15) {        // ca. 1 s für den ganzen Weg
    letzter = millis();
    int us = ziel + richtung * 15;
    if (us >= 2000 || us <= 1000) richtung = -richtung;
    servo.writeMicroseconds(constrain(us, 1000, 2000));
    ziel = constrain(us, 1000, 2000);
  }
}
