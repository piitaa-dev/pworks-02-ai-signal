/*
 * ============================================================================
 *  P / WORKS 02 — Feu de Signalisation IA (ESP32-C3 SuperMini + 3x WS2812B)
 *  "Crafted to Work."
 * ============================================================================
 *
 *  CÂBLAGE MATÉRIEL :
 *    - ESP32-C3 5V    ---> 5V des 3 LEDs WS2812B
 *    - ESP32-C3 GND   ---> GND des 3 LEDs WS2812B
 *    - ESP32-C3 GPIO4 ---> Résistance 330 Ω ---> DIN de la 1re LED (en bas)
 *                          puis DOUT ---> DIN vers la LED du milieu ---> haut
 *
 *  RÉGLAGES ARDUINO IDE (INDISPENSABLE POUR ESP32-C3 SUPERMINI) :
 *    1. Bibliothèque à installer : "Adafruit NeoPixel" (par Adafruit)
 *       (Bluetooth BLE est déjà inclus dans le pack officiel "esp32" d'Espressif)
 *    2. Outils -> Type de carte  : "ESP32C3 Dev Module"
 *    3. Outils -> USB CDC On Boot: "Enabled"  <-- IMPORTANT pour l'USB-C Série !
 *
 *  COMMANDES TEXTE ACCEPTÉES (identiques en USB-C Série 115200 ET en Bluetooth BLE) :
 *    RED         -> Feu Rouge respirant lent (agent réfléchit / travaille)
 *    ORANGE      -> Feu Orange pulsant doux  (agent attend votre réponse)
 *    GREEN       -> Feu Vert fixe permanent  (agent disponible)
 *    DEMO        -> Défilement automatique Rouge -> Orange -> Vert (3 s chacun)
 *    OFF         -> Extinction manuelle
 *    BRIGHT:90   -> Règle la luminosité globale entre 5 et 255 (défaut : 90 ≈ 35 %)
 *    PING        -> Répond "PONG PWORKS-02" (détection auto du port USB-C)
 * ============================================================================
 */

#include <Arduino.h>
#include <Adafruit_NeoPixel.h>
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include <BLE2902.h>
#include <math.h>

// ============================================================================
// 1. CONFIGURATION MATÉRIELLE (modifie ici si tu changes de broche ou d'ordre)
// ============================================================================
#define LED_PIN           4    // Broche DATA reliée via la résistance 330 Ω
#define NUM_LEDS          3    // Nombre total de LEDs WS2812B

// Ordre de câblage dans le boîtier (du bas vers le haut, le plus court depuis l'ESP32) :
// Si tu as soudé du HAUT vers le BAS, inverse simplement 0 et 2 ci-dessous !
#define LED_INDEX_GREEN   0    // Feu du BAS    (Vert)
#define LED_INDEX_ORANGE  1    // Feu du MILIEU (Orange)
#define LED_INDEX_RED     2    // Feu du HAUT   (Rouge)

// Luminosité par défaut : 90 / 255 ≈ 35 % (confortable à côté d'un écran)
uint8_t globalBrightness = 90;

// Identifiants uniques Bluetooth BLE (doivent correspondre à bridge/pworks_bridge.py)
#define BLE_DEVICE_NAME   "PWORKS-02"
#define SERVICE_UUID      "4fafc201-1fb5-459e-8fcc-c5c9c331914b"
#define CHAR_UUID         "beb5483e-36e1-4688-b7f5-ea07361b26a8"

// ============================================================================
// 2. VARIABLES D'ÉTAT DU FEU
// ============================================================================
enum SignalState {
  STATE_GREEN,   // Disponible (fixe permanent)
  STATE_RED,     // Réflexion / travail en cours (respiration lente)
  STATE_ORANGE,  // Attente d'une réponse / validation (pulsation douce)
  STATE_DEMO,    // Mode démonstration en boucle (pour filmer ou montrer)
  STATE_OFF      // Éteint manuellement
};

// "volatile" indique au compilateur que ces variables peuvent être modifiées
// par les interruptions Bluetooth pendant que loop() tourne.
volatile SignalState currentState = STATE_GREEN;
volatile bool bleClientConnected = false;
volatile bool bleNeedsRestartAdv = false;

// Objet pilote pour nos 3 LEDs WS2812B (ordre couleur GRB standard sur WS2812B)
Adafruit_NeoPixel strip(NUM_LEDS, LED_PIN, NEO_GRB + NEO_KHZ800);

// Tampon pour lire les commandes qui arrivent caractère par caractère sur l'USB-C
String serialBuffer = "";

// ============================================================================
// 3. TRAITEMENT DES COMMANDES (appelé à la fois par USB-C Série et Bluetooth BLE)
// ============================================================================
void handleCommand(String rawCmd) {
  rawCmd.trim();         // Enlève les espaces et retours à la ligne (\r, \n)
  rawCmd.toUpperCase();  // Accepte "red", "Red" ou "RED"

  if (rawCmd.length() == 0) return;

  if (rawCmd == "RED") {
    currentState = STATE_RED;
    Serial.println("OK RED");
  } else if (rawCmd == "ORANGE") {
    currentState = STATE_ORANGE;
    Serial.println("OK ORANGE");
  } else if (rawCmd == "GREEN") {
    currentState = STATE_GREEN;
    Serial.println("OK GREEN");
  } else if (rawCmd == "DEMO") {
    currentState = STATE_DEMO;
    Serial.println("OK DEMO");
  } else if (rawCmd == "OFF") {
    currentState = STATE_OFF;
    Serial.println("OK OFF");
  } else if (rawCmd == "PING") {
    // Permet au pont Python d'identifier automatiquement le port USB-C de P / WORKS 02
    Serial.println("PONG PWORKS-02");
  } else if (rawCmd.startsWith("BRIGHT:")) {
    int val = rawCmd.substring(7).toInt();
    val = constrain(val, 5, 255);
    globalBrightness = (uint8_t)val;
    strip.setBrightness(globalBrightness);
    Serial.printf("OK BRIGHT:%d\n", globalBrightness);
  } else {
    Serial.print("ERR UNKNOWN:");
    Serial.println(rawCmd);
  }
}

// ============================================================================
// 4. GESTION BLUETOOTH LOW ENERGY (BLE GATT)
// ============================================================================
class PWorksServerCallbacks : public BLEServerCallbacks {
  void onConnect(BLEServer* pServer) override {
    bleClientConnected = true;
    Serial.println("[BLE] Ordinateur connecté.");
  }

  void onDisconnect(BLEServer* pServer) override {
    bleClientConnected = false;
    bleNeedsRestartAdv = true;  // Relance la visibilité BLE dans loop()
    Serial.println("[BLE] Déconnecté — relance de la découverte...");
  }
};

class PWorksCharCallbacks : public BLECharacteristicCallbacks {
  void onWrite(BLECharacteristic* pCharacteristic) override {
    // Récupère le texte écrit par l'ordinateur dans la caractéristique BLE
    String value = pCharacteristic->getValue().c_str();
    if (value.length() > 0) {
      handleCommand(value);
    }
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

  // Rend le boîtier visible sous le nom "PWORKS-02"
  BLEAdvertising* pAdvertising = BLEDevice::getAdvertising();
  pAdvertising->addServiceUUID(SERVICE_UUID);
  pAdvertising->setScanResponse(true);
  BLEDevice::startAdvertising();
  Serial.println("[BLE] Actif et visible sous le nom PWORKS-02");
}

// ============================================================================
// 5. EFFETS LUMINEUX FLUIDES (sans bloquer la boucle avec delay())
// ============================================================================

// Petit chenillard d'allumage (POST) au branchement USB-C : Rouge -> Orange -> Vert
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

// Applique une couleur avec un facteur d'intensité fluide (0.0 à 1.0)
void setSingleLight(int ledIndex, uint8_t r, uint8_t g, uint8_t b, float factor) {
  strip.clear();
  uint8_t rf = (uint8_t)(r * factor);
  uint8_t gf = (uint8_t)(g * factor);
  uint8_t bf = (uint8_t)(b * factor);
  strip.setPixelColor(ledIndex, strip.Color(rf, gf, bf));
  strip.show();
}

void updateLEDAnimation() {
  static unsigned long lastFrameMs = 0;
  unsigned long now = millis();

  // Rafraîchissement fluide à ~50 images/seconde (toutes les 20 ms)
  if (now - lastFrameMs < 20) return;
  lastFrameMs = now;

  SignalState st = currentState;

  // En mode DEMO, on alterne automatiquement Rouge -> Orange -> Vert toutes les 3 secondes
  if (st == STATE_DEMO) {
    unsigned long phase = (now / 3000) % 3;
    if (phase == 0) st = STATE_RED;
    else if (phase == 1) st = STATE_ORANGE;
    else st = STATE_GREEN;
  }

  switch (st) {
    case STATE_RED: {
      // Respiration lente sinusoïdale (~2,4 s par cycle, varie de 28 % à 100 %)
      float wave = 0.5f * (1.0f + sinf((now / 2400.0f) * 2.0f * PI));
      float factor = 0.28f + 0.72f * wave;
      setSingleLight(LED_INDEX_RED, 255, 18, 8, factor);
      break;
    }

    case STATE_ORANGE: {
      // Pulsation ambre douce un peu plus vive (~1,3 s par cycle, attire l'œil gentiment)
      float wave = 0.5f * (1.0f + sinf((now / 1300.0f) * 2.0f * PI));
      float factor = 0.22f + 0.78f * wave;
      setSingleLight(LED_INDEX_ORANGE, 255, 92, 0, factor);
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
// 6. SETUP (1 fois à l'allumage) & LOOP (en boucle infinie)
// ============================================================================
void setup() {
  Serial.begin(115200);
  delay(250);  // Laisse le temps au port USB-C CDC de s'initialiser
  Serial.println("\n=== P / WORKS 02 — Crafted to Work. ===");

  // Initialisation des 3 LEDs WS2812B
  strip.begin();
  strip.setBrightness(globalBrightness);
  strip.clear();
  strip.show();

  // Chenillard de démarrage puis passage au Vert disponible
  playStartupCascade();
  currentState = STATE_GREEN;

  // Démarrage du Bluetooth BLE
  initBluetooth();
  Serial.println("[PRÊT] En attente d'ordres via USB-C ou Bluetooth BLE.");
}

void loop() {
  // 1. Lecture non-bloquante des commandes reçues par câble USB-C Série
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

  // 2. Relance automatique de la publicité BLE après une déconnexion
  if (bleNeedsRestartAdv) {
    bleNeedsRestartAdv = false;
    delay(200);
    BLEDevice::startAdvertising();
    Serial.println("[BLE] Redécouverte active.");
  }

  // 3. Mise à jour fluide des animations LEDs
  updateLEDAnimation();
}
