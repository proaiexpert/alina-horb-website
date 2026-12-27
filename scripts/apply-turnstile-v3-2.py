#!/usr/bin/env python3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "assets/js/site.v2.js"
text = PATH.read_text(encoding="utf-8")


def replace_once(old: str, new: str, label: str) -> None:
    global text
    if new in text:
        return
    if old not in text:
        raise SystemExit(f"Turnstile patch point missing: {label}")
    text = text.replace(old, new, 1)


replace_once(
    '      blocked: "Не вдалося надіслати форму. Зачекайте кілька секунд і спробуйте ще раз.",\n      submit: "Надіслати звернення",',
    '      blocked: "Не вдалося надіслати форму. Зачекайте кілька секунд і спробуйте ще раз.",\n      verification: "Завершіть перевірку безпеки, щоб надіслати звернення.",\n      verificationUnavailable: "Перевірка безпеки недоступна або її строк минув. Спробуйте ще раз чи оберіть інший спосіб зв’язку.",\n      verificationRetry: "Повторити перевірку безпеки",\n      submit: "Надіслати звернення",',
    "Ukrainian verification message",
)
replace_once(
    '      blocked: "Не удалось отправить форму. Подождите несколько секунд и попробуйте ещё раз.",\n      submit: "Отправить обращение",',
    '      blocked: "Не удалось отправить форму. Подождите несколько секунд и попробуйте ещё раз.",\n      verification: "Завершите проверку безопасности, чтобы отправить обращение.",\n      verificationUnavailable: "Проверка безопасности недоступна или её срок истёк. Попробуйте ещё раз либо выберите другой способ связи.",\n      verificationRetry: "Повторить проверку безопасности",\n      submit: "Отправить обращение",',
    "Russian verification message",
)
replace_once(
    '    const endpoint = String(config.formEndpoint || "").trim();\n    let openedAt = Date.now();',
    '    const endpoint = String(config.formEndpoint || "").trim();\n    const turnstileSiteKey = String(config.turnstileSiteKey || "").trim();\n    let turnstileWidgetId = null;\n    let turnstileToken = "";\n    let openedAt = Date.now();',
    "Turnstile state",
)
replace_once(
    '      return provider;\n    };',
    '      return { ...provider, "cf-turnstile-response": turnstileToken };\n    };',
    "Turnstile provider payload",
)
replace_once(
    '    const markInteraction = () => { interacted = true; };',
    '''    const resetTurnstile = () => {
      turnstileToken = "";
      if (window.turnstile && turnstileWidgetId !== null) {
        try { window.turnstile.reset(turnstileWidgetId); }
        catch (_) { /* Keep the submit gate closed until a fresh token is issued. */ }
      }
    };

    const showVerificationIssue = (message) => {
      turnstileToken = "";
      if (!submitting) setState("verification", message);
      showContactAlternatives();
    };

    const initTurnstile = () => {
      if (!turnstileSiteKey || config.formMode !== "formspree") return;
      const actions = form.querySelector(".form-actions");
      if (!actions || form.querySelector("[data-turnstile-container]")) return;
      const container = document.createElement("div");
      container.dataset.turnstileContainer = "";
      container.className = "form-turnstile";
      container.style.cssText = "min-height:65px;margin:4px 0 18px;";
      container.setAttribute("aria-label", locale === "ru" ? "Проверка безопасности" : "Перевірка безпеки");
      const widget = document.createElement("div");
      const retry = document.createElement("button");
      retry.type = "button";
      retry.className = "form-turnstile-retry";
      retry.dataset.turnstileRetry = "";
      retry.textContent = text.verificationRetry;
      retry.hidden = true;
      container.append(widget, retry);
      actions.before(container);

      const issue = () => {
        showVerificationIssue(text.verificationUnavailable);
        retry.hidden = false;
        retry.disabled = false;
      };
      const render = () => {
        if (!window.turnstile || typeof window.turnstile.render !== "function") { issue(); return; }
        if (turnstileWidgetId !== null) return;
        try {
          turnstileWidgetId = window.turnstile.render(widget, {
            sitekey: turnstileSiteKey,
            theme: "light",
            size: "flexible",
            language: locale,
            callback: (token) => {
              turnstileToken = String(token || "");
              retry.hidden = true;
              retry.disabled = false;
              if (!submitting && status?.dataset.state === "verification") setState("idle", "");
            },
            "expired-callback": issue,
            "timeout-callback": issue,
            "error-callback": issue,
            "unsupported-callback": issue
          });
        } catch (_) { issue(); }
      };

      let pendingScript = null;
      const load = () => {
        if (window.turnstile && typeof window.turnstile.render === "function") { render(); return; }
        if (pendingScript) return;
        const script = document.createElement("script");
        pendingScript = script;
        script.src = "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit";
        script.defer = true;
        script.dataset.alinaTurnstile = "";
        retry.disabled = true;
        const complete = (loaded) => {
          if (pendingScript !== script) return;
          window.clearTimeout(timer);
          pendingScript = null;
          retry.disabled = false;
          if (loaded) render();
          else { script.remove(); issue(); }
        };
        const timer = window.setTimeout(() => complete(false), 15000);
        script.addEventListener("load", () => complete(true), { once: true });
        script.addEventListener("error", () => complete(false), { once: true });
        document.head.appendChild(script);
      };
      retry.addEventListener("click", () => {
        if (submitting) return;
        turnstileToken = "";
        if (turnstileWidgetId !== null && window.turnstile) {
          try { window.turnstile.reset(turnstileWidgetId); retry.hidden = true; }
          catch (_) { issue(); }
        } else { load(); }
      });
      load();
    };

    initTurnstile();

    const markInteraction = () => { interacted = true; };''',
    "Turnstile renderer",
)
replace_once(
    '      if (!meaningful) { setState("error", text.invalid); return; }\n      submitting = true;',
    '      if (!meaningful) { setState("error", text.invalid); return; }\n      if (config.formMode === "formspree" && turnstileSiteKey && !turnstileToken) { showVerificationIssue(text.verification); return; }\n      submitting = true;',
    "Turnstile submit gate",
)
replace_once(
    '        if (startedAtField) startedAtField.value = String(openedAt);\n        showSuccessConfirmation();',
    '        if (startedAtField) startedAtField.value = String(openedAt);\n        resetTurnstile();\n        showSuccessConfirmation();',
    "Turnstile reset after success",
)
replace_once(
    '        if (recoverable) showFallback();\n        else { setState("error", text.error); showContactAlternatives(); }',
    '        resetTurnstile();\n        if (recoverable) showFallback();\n        else { setState("error", text.error); showContactAlternatives(); }',
    "Turnstile reset after unconfirmed or rejected provider request",
)

PATH.write_text(text, encoding="utf-8")
print("Cloudflare Turnstile runtime applied")
