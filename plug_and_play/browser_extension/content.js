// ============================================================================
// P / WORKS 02 — Détecteur temps réel (Microsoft Copilot, M365, Claude, GPT, Gemini)
// Gère le DOM classique ET le Shadow DOM (Fluent UI / Copilot Web Components).
// ============================================================================
(() => {
  const host = location.hostname.toLowerCase();
  const AGENT =
    host.includes("copilot") || host.includes("cloud.microsoft") || host.includes("office.com")
      ? "COPILOT"
      : host.includes("claude.ai")
        ? "CLAUDE"
        : host.includes("chatgpt.com")
          ? "CHATGPT"
          : "GEMINI";

  // Parcours récursif incluant les shadowRoot ouverts (utile pour Microsoft Copilot)
  function collectElements(root, selector, out = []) {
    try {
      const nodes = root.querySelectorAll(selector);
      for (const n of nodes) out.push(n);
      const all = root.querySelectorAll("*");
      for (const el of all) {
        if (el.shadowRoot) collectElements(el.shadowRoot, selector, out);
      }
    } catch (_) {}
    return out;
  }

  function isVisible(el) {
    if (!el) return false;
    const rect = el.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0) return false;
    const st = getComputedStyle(el);
    return st.display !== "none" && st.visibility !== "hidden" && parseFloat(st.opacity || "1") > 0.05;
  }

  // Détecte si l'assistant est en train de générer (bouton Stop / Arrêter visible)
  function detectState() {
    const buttons = collectElements(document, 'button, [role="button"]');
    let hasStop = false;
    let hasApproval = false;

    for (const btn of buttons) {
      if (!isVisible(btn)) continue;
      if (btn.disabled || btn.getAttribute("aria-disabled") === "true") continue;

      const label = [
        btn.getAttribute("aria-label") || "",
        btn.getAttribute("title") || "",
        btn.getAttribute("data-testid") || "",
        (btn.innerText || "").trim()
      ]
        .join(" ")
        .toLowerCase();

      // 1. Bouton d'arrêt de génération (FR + EN : Microsoft Copilot, M365, Claude, ChatGPT, Gemini)
      if (
        /\bstop\b/.test(label) ||
        label.includes("stop responding") ||
        label.includes("stop generating") ||
        label.includes("stop streaming") ||
        label.includes("arrêter de répondre") ||
        label.includes("arrêter la génération") ||
        label.includes("arrêter la réponse") ||
        label.includes("interrompre") ||
        label.includes("stop-button") ||
        label.includes("stop_button")
      ) {
        // Exclure les boutons média/audio/vidéo sans rapport avec la génération
        if (!label.includes("audio") && !label.includes("voice") && !label.includes("micro") && !label.includes("dictat")) {
          hasStop = true;
          break;
        }
      }

      // 2. Bouton de confirmation / autorisation d'outil ou connecteur (ORANGE)
      if (
        label.includes("allow once") ||
        label.includes("allow always") ||
        label.includes("autoriser une fois") ||
        label.includes("toujours autoriser") ||
        label.includes("approve tool") ||
        label.includes("confirm action")
      ) {
        hasApproval = true;
      }
    }

    if (hasApproval) return "ORANGE";
    if (hasStop) return "RED";
    return "GREEN";
  }

  let lastSent = null;
  let pendingGreenTimer = null;
  let lastHeartbeatMs = 0;

  function emit(color, force = false) {
    const now = Date.now();
    if (!force && color === lastSent && now - lastHeartbeatMs < 25000) return;
    lastSent = color;
    lastHeartbeatMs = now;
    try {
      chrome.runtime.sendMessage({
        type: "PWORKS_STATE",
        agent: AGENT,
        color,
        host
      });
    } catch (_) {}
  }

  function poll() {
    const st = detectState();
    if (st === "RED" || st === "ORANGE") {
      if (pendingGreenTimer) {
        clearTimeout(pendingGreenTimer);
        pendingGreenTimer = null;
      }
      emit(st);
    } else {
      // Anti-clignotement 650 ms avant de repasser au VERT
      if (lastSent !== "GREEN" && !pendingGreenTimer) {
        pendingGreenTimer = setTimeout(() => {
          pendingGreenTimer = null;
          if (detectState() === "GREEN") emit("GREEN");
        }, 650);
      } else if (lastSent === null) {
        emit("GREEN");
      }
    }
  }

  const observer = new MutationObserver(() => poll());
  observer.observe(document.documentElement, {
    childList: true,
    subtree: true,
    attributes: true,
    attributeFilter: ["aria-label", "title", "disabled", "aria-disabled", "data-testid", "class"]
  });

  setInterval(poll, 700);
  setTimeout(() => emit(detectState(), true), 1000);
})();
