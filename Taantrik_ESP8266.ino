/*
  TAANTRIK - ESP8266 NodeMCU firmware
  Works with the uploaded Python UDPCommunicator in udp.py.

  Python protocol:
    Python -> ESP8266: PING, FORWARD, BACKWARD, LEFT, RIGHT, STOP
    ESP8266 -> Python: PONG

  Hardware:
    ESP8266 NodeMCU, L298N, 2 DC motors, 1.3-inch I2C OLED.

  IMPORTANT:
    - Set your Wi-Fi name/password below.
    - Select the correct OLED controller (SH1106 or SSD1306).
    - Lift the wheels before testing.
*/

#include <ESP8266WiFi.h>
#include <WiFiUdp.h>
#include <Wire.h>
#include <U8g2lib.h>

// -------------------- WIFI --------------------
const char* WIFI_SSID = "YOUR_WIFI_NAME";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";

// -------------------- UDP ---------------------
const unsigned int ROBOT_UDP_PORT = 1234;
WiFiUDP udp;
IPAddress pythonIP;
uint16_t pythonPort = 1235;
bool pythonClientKnown = false;

// -------------------- OLED --------------------
// Your uploaded README specifies an SSD1306 OLED.
// If the actual 1.3-inch module is SH1106, use the alternate constructor below.
U8G2_SSD1306_128X64_NONAME_F_HW_I2C oled(U8G2_R0, U8X8_PIN_NONE);
// U8G2_SH1106_128X64_NONAME_F_HW_I2C oled(U8G2_R0, U8X8_PIN_NONE);

// NodeMCU hardware I2C: SDA = D2, SCL = D1

// -------------------- L298N -------------------
// Keep ENA and ENB jumpers installed for full-speed operation.
// Motor A: IN1/IN2. Motor B: IN3/IN4.
const uint8_t MOTOR_A_IN1 = D5;  // GPIO14
const uint8_t MOTOR_A_IN2 = D6;  // GPIO12
const uint8_t MOTOR_B_IN1 = D7;  // GPIO13
const uint8_t MOTOR_B_IN2 = D0;  // GPIO16

// -------------------- TIMING ------------------
const unsigned long WIFI_RETRY_INTERVAL = 10000;
const unsigned long COMMAND_TIMEOUT = 6000; // Python sends PING every 2 seconds
unsigned long lastWiFiAttempt = 0;
unsigned long lastPacketTime = 0;

String currentCommand = "STOP";

void stopMotors() {
  digitalWrite(MOTOR_A_IN1, LOW);
  digitalWrite(MOTOR_A_IN2, LOW);
  digitalWrite(MOTOR_B_IN1, LOW);
  digitalWrite(MOTOR_B_IN2, LOW);
  currentCommand = "STOP";
}

void moveForward() {
  digitalWrite(MOTOR_A_IN1, HIGH);
  digitalWrite(MOTOR_A_IN2, LOW);
  digitalWrite(MOTOR_B_IN1, HIGH);
  digitalWrite(MOTOR_B_IN2, LOW);
  currentCommand = "FORWARD";
}

void moveBackward() {
  digitalWrite(MOTOR_A_IN1, LOW);
  digitalWrite(MOTOR_A_IN2, HIGH);
  digitalWrite(MOTOR_B_IN1, LOW);
  digitalWrite(MOTOR_B_IN2, HIGH);
  currentCommand = "BACKWARD";
}

void turnLeft() {
  // Pivot turn: left motor backward, right motor forward.
  digitalWrite(MOTOR_A_IN1, LOW);
  digitalWrite(MOTOR_A_IN2, HIGH);
  digitalWrite(MOTOR_B_IN1, HIGH);
  digitalWrite(MOTOR_B_IN2, LOW);
  currentCommand = "LEFT";
}

void turnRight() {
  // Pivot turn: left motor forward, right motor backward.
  digitalWrite(MOTOR_A_IN1, HIGH);
  digitalWrite(MOTOR_A_IN2, LOW);
  digitalWrite(MOTOR_B_IN1, LOW);
  digitalWrite(MOTOR_B_IN2, HIGH);
  currentCommand = "RIGHT";
}

void updateOLED() {
  oled.clearBuffer();
  oled.setFont(u8g2_font_6x12_tf);
  oled.drawStr(0, 12, "TAANTRIK ROBOT");
  oled.drawHLine(0, 17, 128);

  if (WiFi.status() == WL_CONNECTED) {
    oled.drawStr(0, 31, "WiFi: CONNECTED");
  } else {
    oled.drawStr(0, 31, "WiFi: OFFLINE");
  }

  oled.drawStr(0, 46, "COMMAND:");
  oled.setFont(u8g2_font_7x14B_tf);
  oled.drawStr(0, 63, currentCommand.c_str());
  oled.sendBuffer();
}

void sendToPython(const String& message) {
  if (!pythonClientKnown || WiFi.status() != WL_CONNECTED) return;

  udp.beginPacket(pythonIP, pythonPort);
  udp.print(message);
  udp.endPacket();
}

void handleCommand(String command) {
  command.trim();
  command.toUpperCase();

  if (command == "PING") {
    // This exact response is required by udp.py to mark the robot connected.
    sendToPython("PONG");
  } else if (command == "FORWARD") {
    moveForward();
  } else if (command == "BACKWARD") {
    moveBackward();
  } else if (command == "LEFT") {
    turnLeft();
  } else if (command == "RIGHT") {
    turnRight();
  } else if (command == "STOP") {
    stopMotors();
  } else if (command == "ROTATE_LEFT") {
    turnLeft();
  } else if (command == "ROTATE_RIGHT") {
    turnRight();
  } else {
    // Unknown commands must never leave the motors running.
    stopMotors();
  }

  updateOLED();
}

void receivePythonPackets() {
  int packetSize = udp.parsePacket();
  if (packetSize <= 0) return;

  // Remember the Python computer's address and source port so PONG goes back
  // to the same UDP socket that sent PING (LOCAL_PORT = 1235 in config.py).
  pythonIP = udp.remoteIP();
  pythonPort = udp.remotePort();
  pythonClientKnown = true;
  lastPacketTime = millis();

  char packet[80];
  int bytesRead = udp.read(packet, sizeof(packet) - 1);
  if (bytesRead <= 0) return;

  packet[bytesRead] = '\0';
  handleCommand(String(packet));
}

void connectToWiFi() {
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  lastWiFiAttempt = millis();

  Serial.print("Connecting to WiFi");
  unsigned long startTime = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - startTime < 20000) {
    delay(250);
    Serial.print('.');
  }
  Serial.println();

  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("WiFi connected");
    Serial.print("ESP8266 IP: ");
    Serial.println(WiFi.localIP());
    udp.begin(ROBOT_UDP_PORT);
  } else {
    Serial.println("WiFi connection timed out. Will retry.");
  }
  updateOLED();
}

void setup() {
  Serial.begin(115200);

  pinMode(MOTOR_A_IN1, OUTPUT);
  pinMode(MOTOR_A_IN2, OUTPUT);
  pinMode(MOTOR_B_IN1, OUTPUT);
  pinMode(MOTOR_B_IN2, OUTPUT);
  stopMotors();

  Wire.begin(D2, D1); // SDA, SCL
  oled.begin();
  updateOLED();

  connectToWiFi();
  lastPacketTime = millis();
  Serial.println("TAANTRIK ESP8266 firmware ready");
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) {
    stopMotors();
    updateOLED();

    if (millis() - lastWiFiAttempt >= WIFI_RETRY_INTERVAL) {
      connectToWiFi();
    }
    delay(10);
    return;
  }

  receivePythonPackets();

  // Stop if Python/dashboard disappears. PING packets refresh this timer.
  if (millis() - lastPacketTime > COMMAND_TIMEOUT && currentCommand != "STOP") {
    stopMotors();
    updateOLED();
  }

  delay(2);
}
