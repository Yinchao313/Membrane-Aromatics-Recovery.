#include "pin_defines.h"

const unsigned long RUN_INTERVAL_MS = 2UL * 60UL * 60UL * 1000UL;
const unsigned long CLEAN_DURATION_MS = 5UL * 60UL * 1000UL;
unsigned long lastClean = 0, cleanStart = 0;
bool cleaning = false;
float beforeFlux = 0;

float readFlux() { return analogRead(FLOW_SENSOR_PIN) * (10.0 / 1023.0); }
float readCurrent() { return analogRead(CURRENT_SENSOR_PIN) * (5.0 / 1023.0); } // 现场按传感器量程标定
void emitEvent(const char* state, float recovery, float energy) {
  Serial.print("CLEAN,ts="); Serial.print(millis()); Serial.print(",state="); Serial.print(state);
  Serial.print(",recovery_pct="); Serial.print(recovery, 1); Serial.print(",energy_wh="); Serial.println(energy, 2);
}
void setup() { pinMode(ULTRASONIC_RELAY_PIN, OUTPUT); digitalWrite(ULTRASONIC_RELAY_PIN, LOW); Serial.begin(115200); lastClean = millis(); }
void loop() {
  unsigned long now = millis(); float current = readCurrent();
  if (!cleaning && now - lastClean >= RUN_INTERVAL_MS) { cleaning=true; cleanStart=now; beforeFlux=readFlux(); digitalWrite(ULTRASONIC_RELAY_PIN,HIGH); emitEvent("START",0,0); }
  if (cleaning) {
    if (current < CURRENT_MIN_A || current > CURRENT_MAX_A) { digitalWrite(ULTRASONIC_RELAY_PIN,LOW); cleaning=false; emitEvent("CURRENT_ALARM",0,0); }
    else if (now - cleanStart >= CLEAN_DURATION_MS) { digitalWrite(ULTRASONIC_RELAY_PIN,LOW); cleaning=false; lastClean=now; float afterFlux=readFlux(); emitEvent("END", beforeFlux > 0 ? afterFlux/beforeFlux*100.0 : 0, current*220.0*(CLEAN_DURATION_MS/3600000.0)); }
  }
  delay(1000);
}
