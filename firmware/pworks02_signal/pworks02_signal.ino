/*
 * ============================================================================
 *  P / WORKS 02 — Feu de Signalisation IA Plug & Play (ESP32-C3 + 3x WS2812B)
 *  "Crafted to Work."
 * ============================================================================
 *
 *  MODE PLUG & PLAY USB-C (ZÉRO LOGICIEL EN ARRIÈRE-PLAN SUR MAC & WINDOWS) :
 *    L'arbitrage multi-agents (ORANGE > ROUGE > VERT + timeout 10 min) tourne
 *    DIRECTEMENT dans cette puce ESP32-C3 !
 *    Les hooks Claude Code, Codex et Antigravity envoient simplement leur état
 *    sur le port USB-C (ex: "CLAUDE:RED", "AGY:ORANGE", "CODEX:GREEN").
 *
 *  CÂBLAGE MATÉRIEL :
 *    - ESP32-C3 5V    ---> 5V des 3 LEDs WS2812B
 *    - ESP32-C3 GND   ---> GND des 3 LEDs WS2812B
 *    - ESP32-C3 GPIO4 ---> Résistance 330 Ω ---> DIN de la 1re LED (en bas)
 *                          puis DOUT ---> DIN vers milieu ---> haut
 *
 *  RÉGLAGES ARDUINO IDE (INDISPENSABLE POUR ESP32-C3 SUPERMINI) :
 *    1. Bibliothèque à installer : "Adafruit NeoPixel" (version >= 1.12.3)
 *    2. Outils -> Type de carte   : "ESP32C3 Dev Module"
 *    3. Outils -> USB CDC On Boot : "Enabled"  <-- OBLIGATOIRE pour USB-C Plug & Play !
 *    4. Outils -> Partition Scheme: "Huge APP (3MB No OTA/1MB SPIFFS)" <-- OBLIGATOIRE avec BLE !
 *    (Astuce : fermer le Moniteur Série d'Arduino IDE après le test pour libérer le port USB-C)
 *
 *  COMMANDES TEXTE ACCEPTÉES (USB-C Série 115200 bauds ET Bluetooth BLE) :
 *    CLAUDE:RED     -> Agent CLAUDE travaille (Rouge respirant)
 *    AGY:ORANGE     -> Agent Antigravity attend ta réponse (Orange pulsant, PRIORITAIRE !)
 *    CODEX:GREEN    -> Agent Codex disponible
 *    RED / ORANGE / GREEN -> Raccourcis globaux (compatibles mode pont / test manuel)
 *    DEMO           -> Défilement automatique Rouge -> Orange -> Vert (3 s chacun)
 *    OFF            -> Extinction manuelle
 *    BRIGHT:90      -> Luminosité globale entre 5 et 255 (défaut : 90 ≈ 35 %)
 *    PING           -> Répond "PONG PWORKS-02" (détection auto du port USB-C)
 *    STATUS         -> Affiche l'état de chaque agent et la couleur retenue
 * ============================================================================
 */

#include <Arduino.h>
#include <Adafruit_NeoPixel.h>
#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 4
  #include <BLE.h>
#else
  #include <BLEDevice.h>
  #include <BLEServer.h>
  #include <BLEUtils.h>
  #include <BLE2902.h>
#endif
#include <math.h>

// ============================================================================
// 1. CONFIGURATION MATÉRIELLE
// ============================================================================
#define LED_PIN           4    // Broche DATA reliée via la résistance 330 Ω
#define NUM_LEDS          3    // Nombre total de LEDs WS2812B

// Ordre de câblage dans le boîtier (du BAS vers le HAUT : LED 0 = Bas Vert, LED 1 = Milieu Orange, LED 2 = Haut Rouge).
// Si tu soudes un autre boîtier du HAUT vers le BAS, inverse simplement 0 et 2 ci-dessous !
#define LED_INDEX_GREEN   0    // Feu du BAS    (Vert)
#define LED_INDEX_ORANGE  1    // Feu du MILIEU (Orange)
#define LED_INDEX_RED     2    // Feu du HAUT   (Rouge)

// Luminosité par défaut : 90 / 255 ≈ 35 % (confortable à côté d'un écran)
uint8_t globalBrightness = 90;

// Timeout de sécurité (10 minutes) : si un agent plante en RED ou ORANGE,
// l'ESP32 le repasse tout seul en GREEN pour ne pas rester bloqué.
const unsigned long AGENT_TIMEOUT_MS = 10UL * 60UL * 1000UL;

// Identifiants Bluetooth BLE (compatibilité optionnelle avec bridge/pworks_bridge.py)
#define BLE_DEVICE_NAME   "PWORKS-02"
#define SERVICE_UUID      "4fafc201-1fb5-459e-8fcc-c5c9c331914b"
#define CHAR_UUID         "beb5483e-36e1-4688-b7f5-ea07361b26a8"

// ============================================================================
// 2. ARBITRE MULTI-AGENTS EMBARQUÉ (ORANGE > ROUGE > VERT)
// ============================================================================
enum SignalState {
  STATE_GREEN  = 1,  // Priorité 1 : Disponible (fixe permanent)
  STATE_RED    = 2,  // Priorité 2 : Réflexion / travail en cours (respiration lente)
  STATE_ORANGE = 3,  // Priorité 3 : Attente réponse / validation (pulsation douce)
  STATE_DEMO   = 10, // Mode démonstration en boucle
  STATE_OFF    = 11  // Éteint manuellement
};

struct AgentSlot {
  char name[16];            // Ex: "CLAUDE", "CODEX", "AGY"
  SignalState state;        // GREEN, RED ou ORANGE
  unsigned long updatedMs;  // Heure millis() de la dernière mise à jour
  bool active;
};

const int MAX_AGENTS = 6;
AgentSlot agentSlots[MAX_AGENTS];

volatile SignalState resolvedState = STATE_GREEN;
volatile bool manualOverrideActive = false;
volatile SignalState manualOverrideState = STATE_GREEN;
volatile bool bleClientConnected = false;
volatile bool bleNeedsRestartAdv = false;

// File SPSC sans verrou (tâche FreeRTOS BLE -> loop()) pour éviter tout accès concurrent à strip/slots
const uint8_t BLE_QUEUE_SIZE = 4; // puissance de 2
char bleCmdQueue[BLE_QUEUE_SIZE][65];
volatile uint8_t bleQueueHead = 0;
volatile uint8_t bleQueueTail = 0;

Adafruit_NeoPixel strip(NUM_LEDS, LED_PIN, NEO_GRB + NEO_KHZ800);
String serialBuffer = "";

const char* stateToStr(SignalState st) {
  switch (st) {
    case STATE_RED:    return "RED";
    case STATE_ORANGE: return "ORANGE";
    case STATE_GREEN:  return "GREEN";
    case STATE_DEMO:   return "DEMO";
    case STATE_OFF:    return "OFF";
    default:           return "GREEN";
  }
}

// Recalcule la couleur finale du feu selon la règle : ORANGE (3) > RED (2) > GREEN (1)
void recomputeResolvedState() {
  if (manualOverrideActive) {
    resolvedState = manualOverrideState;
    return;
  }

  SignalState best = STATE_GREEN;
  for (int i = 0; i < MAX_AGENTS; i++) {
    if (agentSlots[i].active) {
      if ((int)agentSlots[i].state > (int)best) {
        best = agentSlots[i].state;
      }
    }
  }
  resolvedState = best;
}

// Enregistre ou met à jour l'état d'un agent précis ("CLAUDE", "AGY", "CODEX", ...)
void updateAgentSlot(const String& agentName, SignalState st) {
  String key = agentName;
  key.trim();
  if (key.length() == 0) return;
  const unsigned int maxLen = sizeof(agentSlots[0].name) - 1;
  if (key.length() > maxLen) {
    key = key.substring(0, maxLen);
  }

  manualOverrideActive = false;
  unsigned long now = millis();

  // 1. Cherche si l'agent existe déjà dans le tableau
  for (int i = 0; i < MAX_AGENTS; i++) {
    if (agentSlots[i].active && key.equalsIgnoreCase(agentSlots[i].name)) {
      agentSlots[i].state = st;
      agentSlots[i].updatedMs = now;
      recomputeResolvedState();
      return;
    }
  }

  // 2. Sinon, utilise la première case libre
  for (int i = 0; i < MAX_AGENTS; i++) {
    if (!agentSlots[i].active) {
      key.toCharArray(agentSlots[i].name, sizeof(agentSlots[i].name));
      agentSlots[i].state = st;
      agentSlots[i].updatedMs = now;
      agentSlots[i].active = true;
      recomputeResolvedState();
      return;
    }
  }

  // 3. Tableau plein (rare) : remplace la case la plus ancienne (compatible rollover millis() 49,7 j)
  int oldest = 0;
  for (int i = 1; i < MAX_AGENTS; i++) {
    if ((now - agentSlots[i].updatedMs) > (now - agentSlots[oldest].updatedMs)) {
      oldest = i;
    }
  }
  key.toCharArray(agentSlots[oldest].name, sizeof(agentSlots[oldest].name));
  agentSlots[oldest].state = st;
  agentSlots[oldest].updatedMs = now;
  recomputeResolvedState();
}

// Vérifie toutes les 5 secondes si un agent est resté bloqué en RED/ORANGE > 10 min
void checkAgentTimeouts() {
  static unsigned long lastCheckMs = 0;
  unsigned long now = millis();
  if (now - lastCheckMs < 5000) return;
  lastCheckMs = now;

  bool changed = false;
  for (int i = 0; i < MAX_AGENTS; i++) {
    if (agentSlots[i].active &&
        (agentSlots[i].state == STATE_RED || agentSlots[i].state == STATE_ORANGE) &&
        (now - agentSlots[i].updatedMs > AGENT_TIMEOUT_MS)) {
      agentSlots[i].state = STATE_GREEN;
      agentSlots[i].updatedMs = now;
      changed = true;
    }
  }
  if (changed) recomputeResolvedState();
}

bool parseColorState(const String& s, SignalState& outState) {
  if (s == "RED")    { outState = STATE_RED;    return true; }
  if (s == "ORANGE") { outState = STATE_ORANGE; return true; }
  if (s == "GREEN")  { outState = STATE_GREEN;  return true; }
  return false;
}

// ============================================================================
// 3. DÉCODEUR DE COMMANDES (identique en USB-C Plug & Play et en Bluetooth BLE)
// ============================================================================
void handleCommand(String rawCmd) {
  rawCmd.trim();
  rawCmd.toUpperCase();
  if (rawCmd.length() == 0) return;

  if (rawCmd == "PING") {
    Serial.println("PONG PWORKS-02");
    return;
  }

  if (rawCmd == "STATUS") {
    Serial.print("RESOLVED=");
    Serial.print(stateToStr(resolvedState));
    for (int i = 0; i < MAX_AGENTS; i++) {
      if (agentSlots[i].active) {
        Serial.print(" | ");
        Serial.print(agentSlots[i].name);
        Serial.print("=");
        Serial.print(stateToStr(agentSlots[i].state));
      }
    }
    Serial.println();
    return;
  }

  if (rawCmd == "DEMO") {
    manualOverrideActive = true;
    manualOverrideState = STATE_DEMO;
    recomputeResolvedState();
    Serial.println("OK DEMO");
    return;
  }

  if (rawCmd == "OFF") {
    manualOverrideActive = true;
    manualOverrideState = STATE_OFF;
    recomputeResolvedState();
    Serial.println("OK OFF");
    return;
  }

  if (rawCmd.startsWith("BRIGHT:")) {
    String numStr = rawCmd.substring(7);
    numStr.trim();
    bool validNum = numStr.length() > 0;
    for (unsigned int i = 0; i < numStr.length(); i++) {
      if (numStr[i] < '0' || numStr[i] > '9') { validNum = false; break; }
    }
    if (!validNum) {
      Serial.println("ERR BRIGHT");
      return;
    }
    int val = constrain(numStr.toInt(), 5, 255);
    globalBrightness = (uint8_t)val;
    strip.setBrightness(globalBrightness);
    Serial.printf("OK BRIGHT:%d\n", globalBrightness);
    return;
  }

  // Format multi-agents Plug & Play : "CLAUDE:RED", "AGY:ORANGE", "CODEX:GREEN"
  int colonIdx = rawCmd.indexOf(':');
  if (colonIdx > 0) {
    String agent = rawCmd.substring(0, colonIdx);
    String color = rawCmd.substring(colonIdx + 1);
    agent.trim();
    color.trim();
    SignalState parsed;
    if (agent.length() > 0 && parseColorState(color, parsed)) {
      updateAgentSlot(agent, parsed);
      Serial.printf("OK %s:%s -> %s\n", agent.c_str(), color.c_str(), stateToStr(resolvedState));
      return;
    }
  }

  // Format simple global : "RED", "ORANGE", "GREEN" (réinitialise les autres slots)
  SignalState directState;
  if (parseColorState(rawCmd, directState)) {
    manualOverrideActive = false;
    for (int i = 0; i < MAX_AGENTS; i++) agentSlots[i].active = false;
    updateAgentSlot("GLOBAL", directState);
    Serial.printf("OK %s\n", stateToStr(resolvedState));
    return;
  }

  Serial.print("ERR UNKNOWN:");
  Serial.println(rawCmd);
}

// ============================================================================
// 4. BLUETOOTH LOW ENERGY (compatible ESP32 Core 2.x / 3.x ET Core 4.0+ !)
// ============================================================================
void enqueueBleCommand(const String& value) {
  if (value.length() > 0) {
    uint8_t head = bleQueueHead;
    uint8_t next = (head + 1) & (BLE_QUEUE_SIZE - 1);
    if (next != bleQueueTail) {
      value.toCharArray(bleCmdQueue[head], sizeof(bleCmdQueue[0]));
      bleQueueHead = next;
    }
  }
}

#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 4
static BLEServer pworksBleServer;
static BLECharacteristic pworksBleChar;

void onBleConnect4(BLEServer server, const BLEConnInfo &conn) {
  (void)server;
  (void)conn;
  bleClientConnected = true;
}

void onBleDisconnect4(BLEServer server, const BLEConnInfo &conn, uint8_t reason) {
  (void)server;
  (void)conn;
  (void)reason;
  bleClientConnected = false;
  bleNeedsRestartAdv = true;
}

void initBluetooth() {
  static const BLEUUID svcUuid(SERVICE_UUID);
  static const BLEUUID chrUuid(CHAR_UUID);
  if (!BLE.begin(BLE_DEVICE_NAME)) return;
  pworksBleServer = BLE.createServer();
  if (!pworksBleServer) return;
  pworksBleServer.onConnect(onBleConnect4);
  pworksBleServer.onDisconnect(onBleDisconnect4);

  BLEService svc = pworksBleServer.createService(svcUuid);
  if (!svc) return;
  pworksBleChar = svc.createCharacteristic(
    chrUuid,
    BLEProperty::Read | BLEProperty::Write | BLEProperty::WriteNR,
    BLEPermission::ReadWriteOpen
  );
  if (!pworksBleChar) return;
  pworksBleChar.setValue("GREEN");
  pworksBleChar.onWrite([](BLECharacteristic c, const BLEConnInfo &conn) {
    (void)conn;
    enqueueBleCommand(c.getStringValue());
  });

  if (!pworksBleServer.start()) return;
  BLEAdvertising adv = BLE.getAdvertising();
  adv.addServiceUUID(svcUuid);
  adv.start();
}
#else
class PWorksServerCallbacks : public BLEServerCallbacks {
  void onConnect(BLEServer* pServer) override {
    bleClientConnected = true;
  }
  void onDisconnect(BLEServer* pServer) override {
    bleClientConnected = false;
    bleNeedsRestartAdv = true;
  }
};

class PWorksCharCallbacks : public BLECharacteristicCallbacks {
  void onWrite(BLECharacteristic* pCharacteristic) override {
    String value = pCharacteristic->getValue().c_str();
    enqueueBleCommand(value);
  }
};

void initBluetooth() {
  BLEDevice::init(BLE_DEVICE_NAME);
  BLEServer* pServer = BLEDevice::createServer();
  pServer->setCallbacks(new PWorksServerCallbacks());
  BLEService* pService = pServer->createService(SERVICE_UUID);
  BLECharacteristic* pChar = pService->createCharacteristic(
    CHAR_UUID,
    BLECharacteristic::PROPERTY_READ |
    BLECharacteristic::PROPERTY_WRITE |
    BLECharacteristic::PROPERTY_WRITE_NR
  );
  pChar->setCallbacks(new PWorksCharCallbacks());
  pChar->setValue("GREEN");
  pService->start();

  BLEAdvertising* pAdvertising = BLEDevice::getAdvertising();
  pAdvertising->addServiceUUID(SERVICE_UUID);
  pAdvertising->setScanResponse(true);
  BLEDevice::startAdvertising();
}
#endif

// ============================================================================
// 5. EFFETS LUMINEUX FLUIDES (50 FPS, non-bloquants)
// ============================================================================
void playStartupCascade() {
  strip.clear();
  strip.setPixelColor(LED_INDEX_RED, strip.Color(255, 20, 10));
  strip.show();
  delay(220);

  strip.clear();
  strip.setPixelColor(LED_INDEX_ORANGE, strip.Color(255, 95, 0));
  strip.show();
  delay(220);

  strip.clear();
  strip.setPixelColor(LED_INDEX_GREEN, strip.Color(0, 235, 75));
  strip.show();
  delay(260);
}

void setSingleLight(int ledIndex, uint8_t r, uint8_t g, uint8_t b, float factor) {
  strip.clear();
  strip.setPixelColor(ledIndex, strip.Color((uint8_t)(r * factor), (uint8_t)(g * factor), (uint8_t)(b * factor)));
  strip.show();
}

void updateLEDAnimation() {
  static unsigned long lastFrameMs = 0;
  unsigned long now = millis();
  if (now - lastFrameMs < 20) return;  // ~50 images/seconde
  lastFrameMs = now;

  SignalState st = resolvedState;

  if (st == STATE_DEMO) {
    unsigned long phase = (now / 3000) % 3;
    st = (phase == 0) ? STATE_RED : ((phase == 1) ? STATE_ORANGE : STATE_GREEN);
  }

  switch (st) {
    case STATE_RED: {
      // Respiration lente (~2,4 s par cycle, 28 % -> 100 %) — modulo entier avant float (zéro saccade après >10 j d'uptime)
      float wave = 0.5f * (1.0f + sinf(((now % 2400UL) / 2400.0f) * 2.0f * (float)PI));
      setSingleLight(LED_INDEX_RED, 255, 18, 8, 0.28f + 0.72f * wave);
      break;
    }
    case STATE_ORANGE: {
      // Pulsation ambre douce (~1,3 s par cycle, attire l'œil gentiment)
      float wave = 0.5f * (1.0f + sinf(((now % 1300UL) / 1300.0f) * 2.0f * (float)PI));
      setSingleLight(LED_INDEX_ORANGE, 255, 92, 0, 0.22f + 0.78f * wave);
      break;
    }
    case STATE_GREEN: {
      // Vert émeraude fixe permanent (jamais en veille tant que l'écran alimente le boîtier)
      setSingleLight(LED_INDEX_GREEN, 0, 230, 72, 1.0f);
      break;
    }
    case STATE_OFF:
    default:
      strip.clear();
      strip.show();
      break;
  }
}

// ============================================================================
// 6. SETUP & LOOP
// ============================================================================
void setup() {
  // Extinction immédiate des WS2812B dès la 1re milliseconde sous tension
  strip.begin();
  strip.setBrightness(globalBrightness);
  strip.clear();
  strip.show();

  Serial.begin(115200);
#if ARDUINO_USB_CDC_ON_BOOT
  // Évite que Serial.print() ne bloque loop() 100 ms si aucun terminal ne lit le port USB CDC
  Serial.setTxTimeoutMs(2);
#endif
  delay(250);
  Serial.println("\n=== P / WORKS 02 — Plug & Play Multi-Agents ===");

  for (int i = 0; i < MAX_AGENTS; i++) agentSlots[i].active = false;

  playStartupCascade();
  resolvedState = STATE_GREEN;

  initBluetooth();
  Serial.println("[PRÊT] USB-C Plug & Play + BLE actifs (ex: CLAUDE:RED, AGY:ORANGE)");
}

void loop() {
  // 1. Lecture non-bloquante des ordres reçus par USB-C
  while (Serial.available() > 0) {
    char c = (char)Serial.read();
    if (c == '\n' || c == '\r') {
      if (serialBuffer.length() > 0) {
        handleCommand(serialBuffer);
        serialBuffer = "";
      }
    } else if (serialBuffer.length() < 64) {
      serialBuffer += c;
    }
  }

  // 1b. Exécution dans loop() des ordres reçus par Bluetooth BLE (zéro data race FreeRTOS)
  while (bleQueueTail != bleQueueHead) {
    String cmd = String(bleCmdQueue[bleQueueTail]);
    bleQueueTail = (bleQueueTail + 1) & (BLE_QUEUE_SIZE - 1);
    handleCommand(cmd);
  }

  // 2. Relance BLE après déconnexion éventuelle
  if (bleNeedsRestartAdv) {
    bleNeedsRestartAdv = false;
    delay(200);
#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 4
    if (pworksBleServer) pworksBleServer.startAdvertising();
#else
    BLEDevice::startAdvertising();
#endif
  }

  // 3. Timeout de sécurité multi-agents (10 min)
  checkAgentTimeouts();

  // 4. Mise à jour fluide des LEDs
  updateLEDAnimation();
}
