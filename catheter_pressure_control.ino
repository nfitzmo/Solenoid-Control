const int SOLENOID_PIN = 3;

void setup() {
  pinMode(SOLENOID_PIN, OUTPUT);
  digitalWrite(SOLENOID_PIN, LOW); 
  
  Serial.begin(9600);
  Serial.setTimeout(50); // Speeds up the serial reading process
}

void loop() {
  if (Serial.available() > 0) {
    // Look for the first number (Time ON)
    int timeOn = Serial.parseInt(); 
    
    // Look for the second number (Time OFF)
    int timeOff = Serial.parseInt(); 
    
    // Clear any leftover characters like 'Enter' from the buffer
    while(Serial.available() > 0 && Serial.read() != '\n');

    if (timeOn > 0) {
      // 1. Fire the cylinder (Valve OPEN)
      digitalWrite(SOLENOID_PIN, HIGH);
      delay(timeOn);
      
      // 2. Retract the cylinder (Valve CLOSED)
      digitalWrite(SOLENOID_PIN, LOW);
      
      // 3. Wait for the off-time before allowing the next cycle
      if (timeOff > 0) {
        delay(timeOff);
      }
      
      // 4. Confirm completion back to Python
      Serial.println("Cycle Complete");
    }
  }
}