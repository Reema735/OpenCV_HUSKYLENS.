// HUSKYLENS Face Recognition via I2C — Reema Alghamdi
#include "HUSKYLENS.h"
#include "Wire.h"

HUSKYLENS huskylens;

void printBlock(const HUSKYLENSResult& r) {
  Serial.print(F("ID=")); Serial.print(r.ID);
  Serial.print(F("  x=")); Serial.print(r.xCenter);
  Serial.print(F("  y=")); Serial.print(r.yCenter);
  Serial.print(F("  w=")); Serial.print(r.width);
  Serial.print(F("  h=")); Serial.println(r.height);
}

void setup() {
  Serial.begin(115200);
  Wire.begin();
  while (!huskylens.begin(Wire)) {
    Serial.println(F("HUSKYLENS begin failed, check wiring (SDA=A4, SCL=A5)!"));
    delay(500);
  }
  Serial.println(F("HUSKYLENS ready. Select Face Recognition and train ID(s) on the device."));
}

void loop() {
  if (!huskylens.request()) {
    Serial.println(F("Request failed")); 
    delay(50);
    return;
  }
  if (!huskylens.isLearned()) {
    Serial.println(F("No learned faces yet."));
    delay(300);
    return;
  }
  if (!huskylens.available()) {
    // nothing in frame
    delay(50);
    return;
  }

  while (huskylens.available()) {
    HUSKYLENSResult r = huskylens.read();
    if (r.command == COMMAND_RETURN_BLOCK) {
      printBlock(r);
    }
  }
  delay(50);
}
