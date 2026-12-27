// Include secrets along with the proper libraries
#include "secrets.h"

#include <WiFi.h>
#include <WebServer.h>
#include <ArduinoJson.h>

// Set the charging and read pins, along with the tresholds.
const int charge_pins[5] = {13, 14, 27, 26, 25};
const int read_pins[5] = {33, 32, 35, 34, 36};
const float thresholds[5] = {0.18, 0.15, 0.45, 0.20, 0.02};

// Set the transistor drain pin.
const int drain_pin = 23;

// Set PWM settings, duty cycle will be determined by input
const int pwm_freq = 5000;
const int pwm_res = 8;

// Initialize an array outside the function's scope
float output[5] = {0.0};
float input[4][5] = {0.0};

// Create the web server
WebServer server(80);

void reset_capacitors(){
  // Drain for one second and then turn off
  digitalWrite(drain_pin, HIGH);
  delay(1000);
  digitalWrite(drain_pin, LOW);
}

// Function for GET request, ESP32 TO Python
void handle_get_array(){
  StaticJsonDocument<1024> doc;
  JsonArray array = doc.createNestedArray("data");

  // Add in the data from the global output.
  for (int i = 0; i < 5; i++){
    array.add(output[i]);
  }

  // Send the response out
  String jsonResponse;
  serializeJson(doc, jsonResponse);
  server.send(200, "application/json", jsonResponse);
}

// Function for POST request, Python to ESP32
// This is where the sending will happen, by the way!
void handle_post_array(){
  // Process the JSON text
  if (server.hasArg("plain")){
    String body = server.arg("plain");
    StaticJsonDocument<1024> doc;
    DeserializationError error = deserializeJson(doc, body);

    // If there is no error
    if (!error){
      JsonArray received = doc["data"];
      // Assign the received input to the new input
      for (int i = 0; i < 4; i++){
        for (int j = 0; j < 5; j++){
          input[i][j] = received[i][j];
        }
      }
      // Clear the previous output
      for (int i = 0; i < 5; i++){
        output[i] = 0.0;
      }
      // Process the input here
      for (int i = 0; i < 4; i++){
        // For each signal that corresponds to the brainwave pattern
        for (int j = 0; j < 5; j++){
          // Only send the signal if the input exceeds the treshold
          if (input[i][j] >= thresholds[j]){
            // Charge with PWM
            Serial.print("CHARGING W PWM: PIN ");
            Serial.println(charge_pins[j]);

            int charge_duty = constrain(input[i][j] * 255, 0, 255);
            ledcWrite(charge_pins[j], charge_duty);

            // Let the write chill
            delay(500);

            // Read the voltage and store it in the output
            float voltage = analogReadMilliVolts(read_pins[j]) / 1000.0;
            output[j] = voltage;
          } else {
            Serial.println("NOT CHARGING DUE TO INSUFFICIENT TRESHOLD.");
          }
        }

        // Get PWM to be quiet
        for (int j = 0; j < 5; j++) {
          ledcWrite(charge_pins[j], 0);
        }

        // Clear out the capacitors 
        reset_capacitors();
      }
      // Finally send the thing
      server.send(200, "application/json", "{\"status\": \"success\"}");
    } else {
      server.send(400, "application/json", "{\"status\": \"invalid json\"}");
    }
  }
}

void setup(){
  // Set up the drain pin
  pinMode(drain_pin, OUTPUT);
  digitalWrite(drain_pin, LOW);
  
  // Drain the capacitors
  reset_capacitors();
  Serial.begin(115200);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  WiFi.setSleep(false);

  // Set up PWM on input pins
  for (int i = 0; i < 5; i++){
    ledcAttach(charge_pins[i], pwm_freq, pwm_res);
    ledcWrite(charge_pins[i], 0);
  }

  // Keep the connection waiting
  while (WiFi.status() != WL_CONNECTED){
    delay(3000);
  }

  Serial.print("ESP32 IP: ");
  Serial.println(WiFi.localIP());

  // Handle the get and post with the functions
  server.on("/array", HTTP_GET, handle_get_array);
  server.on("/array", HTTP_POST, handle_post_array);
  server.begin();
}

void loop(){
  // Let it ride
  server.handleClient();
}