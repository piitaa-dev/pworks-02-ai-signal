// ============================================================================
// P / WORKS 02 — Side Panel Controller (Web Serial USB-C + Web Bluetooth BLE)
// ============================================================================
const BLE_SERVICE_UUID = "4fafc201-1fb5-459e-8fcc-c5c9c331914b";
const BLE_CHAR_UUID    = "beb5483e-36e1-4688-b7f5-ea07361b26a8";

let serialPort = null;
let serialWriter = null;
let bleDevice = null;
let bleChar = null;
const encoder = new TextEncoder();

const connBadge = document.getElementById("connBadge");
const btnUsb    = document.getElementById("btnUsb");
const btnBle    = document.getElementById("btnBle");
const btnDisc   = document.getElementById("btnDisc");
const logEl     = document.getElementById("log");

function addLog(msg) {
  const ts = new Date().toLocaleTimeString("fr-FR", { hour12: false });
  logEl.textContent = `[${ts}] ${msg}\n` + logEl.textContent.slice(0, 1800);
}

function setLamp(color) {
  document.getElementById("lampRed").classList.toggle("on", color === "RED");
  document.getElementById("lampOrange").classList.toggle("on", color === "ORANGE");
  document.getElementById("lampGreen").classList.toggle("on", color === "GREEN");
}

function updateConnUI(label, connected) {
  connBadge.textContent = label;
  connBadge.classList.toggle("ok", connected);
  btnDisc.style.display = connected ? "block" : "none";
}

async function openSerialPort(port) {
  await port.open({ baudRate: 115200 });
  // Empêcher le reset DTR/RTS de l'ESP32-C3
  try { await port.setSignals({ dataTerminalReady: false, requestToSend: false }); } catch (_) {}
  serialPort = port;
  serialWriter = port.writable.getWriter();
  updateConnUI("USB-C connecté ✓", true);
  addLog("Connecté en USB-C (115200 bauds)");
  await sendCommand("GREEN");
}

async function connectUsb() {
  if (!("serial" in navigator)) {
    addLog("Web Serial non supporté par ce navigateur (utilisez Edge ou Chrome).");
    return;
  }
  try {
    const port = await navigator.serial.requestPort({
      filters: [{ usbVendorId: 0x303a }] // Espressif ESP32-C3
    });
    await openSerialPort(port);
  } catch (err) {
    if (err && err.name !== "NotFoundError") {
      // Fallback sans filtre VID si un clone utilise un autre pont USB
      try {
        const port = await navigator.serial.requestPort();
        await openSerialPort(port);
      } catch (e2) {
        addLog("Connexion USB annulée : " + e2.message);
      }
    }
  }
}

async function connectBle() {
  if (!("bluetooth" in navigator)) {
    addLog("Web Bluetooth non supporté par ce navigateur.");
    return;
  }
  try {
    bleDevice = await navigator.bluetooth.requestDevice({
      filters: [{ namePrefix: "PWORKS" }, { services: [BLE_SERVICE_UUID] }],
      optionalServices: [BLE_SERVICE_UUID]
    });
    const server = await bleDevice.gatt.connect();
    const svc = await server.getPrimaryService(BLE_SERVICE_UUID);
    bleChar = await svc.getCharacteristic(BLE_CHAR_UUID);
    bleDevice.addEventListener("gattserverdisconnected", () => {
      bleChar = null;
      updateConnUI("Déconnecté", false);
      addLog("Bluetooth déconnecté.");
    });
    updateConnUI("BLE connecté ✓", true);
    addLog("Connecté en Bluetooth BLE (PWORKS-02)");
    await sendCommand("GREEN");
  } catch (err) {
    addLog("Bluetooth annulé : " + err.message);
  }
}

async function disconnectAll() {
  try {
    if (serialWriter) { serialWriter.releaseLock(); serialWriter = null; }
    if (serialPort)   { await serialPort.close(); serialPort = null; }
    if (bleDevice && bleDevice.gatt.connected) { bleDevice.gatt.disconnect(); }
    bleChar = null;
  } catch (_) {}
  updateConnUI("Déconnecté", false);
  addLog("Déconnecté.");
}

async function sendCommand(cmd) {
  const clean = cmd.trim().toUpperCase();
  if (clean.endsWith("RED")) setLamp("RED");
  else if (clean.endsWith("ORANGE")) setLamp("ORANGE");
  else if (clean.endsWith("GREEN")) setLamp("GREEN");

  try {
    if (serialWriter) {
      await serialWriter.write(encoder.encode(clean + "\n"));
      addLog(`USB → ${clean}`);
      return;
    }
    if (bleChar) {
      await bleChar.writeValueWithoutResponse(encoder.encode(clean));
      addLog(`BLE → ${clean}`);
      return;
    }
  } catch (err) {
    addLog("Erreur envoi : " + err.message);
  }
}

// Reconnexion automatique si le port USB a déjà été autorisé une fois
(async () => {
  if ("serial" in navigator) {
    try {
      const ports = await navigator.serial.getPorts();
      if (ports.length > 0) {
        addLog("Port USB déjà autorisé détecté, reconnexion auto...");
        await openSerialPort(ports[0]);
      }
    } catch (_) {}
  }
})();

btnUsb.addEventListener("click", connectUsb);
btnBle.addEventListener("click", connectBle);
btnDisc.addEventListener("click", disconnectAll);

document.querySelectorAll(".grid-test button").forEach((b) => {
  b.addEventListener("click", () => sendCommand(b.dataset.cmd));
});

// Réception des changements d'état depuis Microsoft Copilot / Claude / ChatGPT / Gemini
chrome.runtime.onMessage.addListener((msg) => {
  if (msg && msg.type === "PWORKS_STATE") {
    const cmd = `${msg.agent}:${msg.color}`;
    sendCommand(cmd);
  }
});
