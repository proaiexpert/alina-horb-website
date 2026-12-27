(() => {
  "use strict";

  const config = window.ALINA_SITE_CONFIG || {};
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const copy = {
    uk: {
      subject: "Звернення через сайт Аліни Горб",
      loading: "Надсилаємо звернення…",
      fallbackContact: "Можна повторити спробу або самостійно написати через інший канал. Вміст форми не передається до пошти чи месенджера.",
      emailAction: "Написати на email",
      telegramAction: "Написати в Telegram",
      sent: "Звернення прийнято формою.",
      fallback: "Не вдалося підтвердити отримання звернення. Ваші дані залишилися у формі. Якщо відповіді не буде, спробуйте ще раз або інший спосіб зв’язку.",
      error: "Не вдалося надіслати звернення. Перевірте дані, повторіть перевірку безпеки або скористайтеся іншим способом зв’язку.",
      invalid: "Перевірте, будь ласка, обов’язкові поля.",
      blocked: "Не вдалося надіслати форму. Зачекайте кілька секунд і спробуйте ще раз.",
      submit: "Надіслати звернення",
      fields: { name: "Ім’я", reply: "Контакт", channel: "Як відповісти", service: "Формат консультації", timezone: "Країна або часовий пояс", availability: "Зручний час", message: "Повідомлення" }
    },
    ru: {
      subject: "Обращение через сайт Алины Горб",
      loading: "Отправляем обращение…",
      fallbackContact: "Можно повторить попытку или самостоятельно написать через другой канал. Содержимое формы не передаётся в почту или мессенджер.",
      emailAction: "Написать на email",
      telegramAction: "Написать в Telegram",
      sent: "Форма приняла обращение.",
      fallback: "Не удалось подтвердить получение обращения. Ваши данные остались в форме. Если ответа не будет, попробуйте ещё раз или другой способ связи.",
      error: "Не удалось отправить обращение. Проверьте данные, повторите проверку безопасности или воспользуйтесь другим способом связи.",
      invalid: "Проверьте, пожалуйста, обязательные поля.",
      blocked: "Не удалось отправить форму. Подождите несколько секунд и попробуйте ещё раз.",
      submit: "Отправить обращение",
      fields: { name: "Имя", reply: "Контакт", channel: "Как ответить", service: "Формат консультации", timezone: "Страна или часовой пояс", availability: "Удобное время", message: "Сообщение" }
    }
  };

  const initReveals = () => {
    const portrait = document.querySelector(".hero-portrait");
    const elements = document.querySelectorAll("[data-reveal], .process-timeline");
    if (portrait) window.requestAnimationFrame(() => portrait.classList.add("is-visible"));
    if (reducedMotion || !("IntersectionObserver" in window)) { elements.forEach((element) => element.classList.add("is-visible")); return; }
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => { if (!entry.isIntersecting) return; entry.target.classList.add("is-visible"); observer.unobserve(entry.target); });
    }, { threshold: .14, rootMargin: "0px 0px -6%" });
    elements.forEach((element) => observer.observe(element));
  };

  const initFaq = () => {
    document.querySelectorAll(".faq-list details").forEach((detail) => detail.addEventListener("toggle", () => detail.querySelector("summary")?.setAttribute("aria-expanded", String(detail.open))));
  };

  const initTelegram = () => {
    const username = String(config.telegramUsername || "").trim().replace(/^@/, "");
    const links = document.querySelectorAll("[data-telegram-link]");
    const placeholders = document.querySelectorAll("[data-telegram-placeholder]");
    if (!username) { links.forEach((link) => { link.hidden = true; }); placeholders.forEach((placeholder) => { placeholder.hidden = false; }); return; }
    links.forEach((link) => { link.href = `https://t.me/${username}`; link.hidden = false; });
    placeholders.forEach((placeholder) => { placeholder.hidden = true; });
  };

  const initContactForm = () => {
    const form = document.querySelector("[data-contact-form]");
    if (!form) return;
    const locale = form.dataset.locale === "ru" ? "ru" : "uk";
    const text = copy[locale];
    const status = form.querySelector("[data-form-status]");
    const successPanel = form.parentElement?.querySelector("[data-form-success]");
    const button = form.querySelector("button[type='submit']");
    const honeypot = form.querySelector("[name='website']");
    const startedAtField = form.querySelector("[name='startedAt']");
    const endpoint = String(config.formEndpoint || "").trim();
    let openedAt = Date.now();
    let interacted = false;
    let submitting = false;
    if (startedAtField) startedAtField.value = String(openedAt);

    const setState = (state, message) => {
      if (status) { status.dataset.state = state; status.textContent = message; }
      if (button) { button.disabled = state === "loading"; button.textContent = state === "loading" ? text.loading : text.submit; }
      form.setAttribute("aria-busy", String(state === "loading"));
    };

    const payloadFromForm = () => {
      const data = new FormData(form);
      return {
        name: String(data.get("name") || "").trim(),
        reply: String(data.get("reply") || "").trim(),
        channel: String(data.get("channel") || "").trim(),
        service: String(data.get("service") || "").trim(),
        timezone: String(data.get("timezone") || "").trim(),
        availability: String(data.get("availability") || "").trim(),
        message: String(data.get("message") || "").trim(),
        consent: data.get("consent") === "on"
      };
    };

    const providerPayloadFrom = (payload) => {
      const fields = text.fields;
      const provider = {
        subject: text.subject,
        [fields.name]: payload.name,
        [fields.reply]: payload.reply,
        [fields.message]: payload.message
      };
      if (payload.channel) provider[fields.channel] = payload.channel;
      if (payload.service) provider[fields.service] = payload.service;
      if (payload.timezone) provider[fields.timezone] = payload.timezone;
      if (payload.availability) provider[fields.availability] = payload.availability;
      return provider;
    };

    const showContactAlternatives = () => {
      let alternatives = form.querySelector("[data-form-alternatives]");
      if (!alternatives) {
        alternatives = document.createElement("div");
        alternatives.dataset.formAlternatives = "";
        alternatives.className = "form-alternatives";
        const copy = document.createElement("p");
        copy.textContent = text.fallbackContact;
        alternatives.appendChild(copy);
        const email = document.createElement("a");
        email.href = `mailto:${String(config.email || "hello@alinahorb.com").trim()}`;
        email.textContent = text.emailAction;
        alternatives.appendChild(email);
        const username = String(config.telegramUsername || "").trim().replace(/^@/, "");
        if (username) {
          const telegram = document.createElement("a");
          telegram.href = `https://t.me/${username}`;
          telegram.target = "_blank";
          telegram.rel = "noopener noreferrer";
          telegram.textContent = text.telegramAction;
          alternatives.appendChild(telegram);
        }
        form.appendChild(alternatives);
      }
      alternatives.hidden = false;
    };
    const showFallback = () => {
      setState("fallback", text.fallback);
      showContactAlternatives();
    };

    const showSuccessConfirmation = () => {
      setState("success", text.sent);
      form.hidden = true;
      if (!successPanel) return;
      successPanel.hidden = false;
      window.requestAnimationFrame(() => {
        successPanel.focus({ preventScroll: true });
        successPanel.scrollIntoView({ behavior: reducedMotion ? "auto" : "smooth", block: "center" });
      });
    };

    const markInteraction = () => { interacted = true; };
    form.addEventListener("pointerdown", markInteraction, { passive: true });
    form.addEventListener("keydown", markInteraction);
    form.addEventListener("input", () => { interacted = true; if (status?.dataset.state === "error") setState("idle", ""); });

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      if (submitting) return;
      if (!form.reportValidity()) { setState("error", text.invalid); return; }
      const payload = payloadFromForm();
      const elapsed = Date.now() - openedAt;
      const trapped = Boolean(String(honeypot?.value || "").trim());
      const meaningful = payload.name.length > 0 && payload.reply.length > 2 && payload.message.length > 2 && payload.consent;
      if (trapped || elapsed < 1500 || !interacted) { setState("error", text.blocked); return; }
      if (!meaningful) { setState("error", text.invalid); return; }
      submitting = true;
      setState("loading", text.loading);
      if (!endpoint || config.formMode === "mailto") {
        submitting = false; showFallback();
        return;
      }
      const controller = new AbortController();
      const timeoutId = window.setTimeout(() => controller.abort(), 10000);
      try {
        const response = await fetch(endpoint, {
          method: "POST",
          headers: { "Content-Type": "application/json", "Accept": "application/json" },
          body: JSON.stringify(providerPayloadFrom(payload)), signal: controller.signal
        });
        if (!response.ok) { const requestError = new Error(`HTTP ${response.status}`); requestError.status = response.status; throw requestError; }
        form.reset(); openedAt = Date.now(); interacted = false;
        if (startedAtField) startedAtField.value = String(openedAt);
        showSuccessConfirmation();
      } catch (error) {
        console.error("Contact form submission failed", error);
        const statusCode = Number(error?.status || 0);
        const recoverable = error?.name === "AbortError" || statusCode === 0 || statusCode >= 500;
        if (recoverable) showFallback();
        else { setState("error", text.error); showContactAlternatives(); }
      } finally { window.clearTimeout(timeoutId); submitting = false; }
    });
    form.hidden = false;
    const unavailable = form.parentElement?.querySelector("[data-form-unavailable]");
    if (unavailable) unavailable.hidden = true;
  };

  const initMobileBookingCta = () => {
    const cta = document.querySelector("[data-mobile-booking-cta]");
    const heroCta = document.querySelector(".hero-actions .button");
    const about = document.querySelector("#about");
    const contact = document.querySelector("#contact");
    const footer = document.querySelector(".site-footer");
    if (!cta || !heroCta || !contact) return;

    const mobile = window.matchMedia("(max-width: 800px)");
    let frame = 0;
    let hideTimer = 0;
    let idleTimer = 0;
    let autoHideTimer = 0;
    let visible = false;
    let lastScrollY = Math.max(window.scrollY, 0);

    Object.assign(cta.style, {
      left: "50%",
      right: "auto",
      bottom: "calc(18px + env(safe-area-inset-bottom))",
      width: "min(280px, calc(100% - 32px))",
      minHeight: "50px",
      borderRadius: "999px",
      transform: "translate(-50%, calc(100% + 40px))"
    });

    const clearBehaviorTimers = () => {
      window.clearTimeout(idleTimer);
      window.clearTimeout(autoHideTimer);
    };

    const setVisible = (nextVisible) => {
      window.clearTimeout(hideTimer);
      if (visible === nextVisible && (nextVisible || cta.hidden)) return;
      visible = nextVisible;
      if (nextVisible) {
        cta.hidden = false;
        window.requestAnimationFrame(() => {
          cta.classList.add("is-visible");
          cta.style.transform = "translate(-50%, 0)";
        });
        cta.setAttribute("aria-hidden", "false");
        return;
      }
      cta.classList.remove("is-visible");
      cta.style.transform = "translate(-50%, calc(100% + 40px))";
      cta.setAttribute("aria-hidden", "true");
      hideTimer = window.setTimeout(() => { cta.hidden = true; }, reducedMotion ? 0 : 280);
    };

    const inViewport = (element) => {
      if (!element) return false;
      const rect = element.getBoundingClientRect();
      return rect.top < window.innerHeight && rect.bottom > 0;
    };

    const canShow = () => mobile.matches
      && heroCta.getBoundingClientRect().bottom < 0
      && !inViewport(about)
      && !inViewport(contact)
      && !inViewport(footer);

    const showTemporarily = () => {
      window.clearTimeout(autoHideTimer);
      if (!canShow()) { setVisible(false); return; }
      setVisible(true);
      autoHideTimer = window.setTimeout(() => setVisible(false), 4200);
    };

    const update = () => {
      frame = 0;
      const currentScrollY = Math.max(window.scrollY, 0);
      const delta = currentScrollY - lastScrollY;
      lastScrollY = currentScrollY;

      window.clearTimeout(idleTimer);
      if (!canShow()) {
        clearBehaviorTimers();
        setVisible(false);
        return;
      }

      if (delta > 3) setVisible(false);
      else if (delta < -3) showTemporarily();

      idleTimer = window.setTimeout(() => showTemporarily(), 650);
    };

    const requestUpdate = () => {
      if (frame) return;
      frame = window.requestAnimationFrame(update);
    };

    window.addEventListener("scroll", requestUpdate, { passive: true });
    window.addEventListener("resize", requestUpdate);
    window.visualViewport?.addEventListener("resize", requestUpdate);
    mobile.addEventListener?.("change", requestUpdate);
    cta.addEventListener("click", () => {
      clearBehaviorTimers();
      setVisible(false);
    });
    update();
  };

  const init = () => {
    initReveals();
    initFaq();
    initTelegram();
    initContactForm();
    initMobileBookingCta();
  };

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init, { once: true });
  else init();

})();
