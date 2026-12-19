/* Healthcare Pharmacy — site behaviour */

/*
 * Where the online forms send their data.
 * The site is static, so it needs a form service to receive submissions
 * (for example Formspree, Basin or Netlify Forms). Paste that endpoint URL here.
 * While it is empty, forms do not send anything: they ask the visitor to call instead.
 */
const FORM_ENDPOINT = "";

const PHONE_DISPLAY = "778-975-0017";

document.addEventListener("DOMContentLoaded", () => {
  // Mobile menu
  const toggle = document.querySelector(".menu-toggle");
  const nav = document.getElementById("site-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", () => {
      const open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", String(open));
    });
    nav.addEventListener("click", (e) => {
      if (e.target.closest("a")) {
        nav.classList.remove("open");
        toggle.setAttribute("aria-expanded", "false");
      }
    });
  }

  // Highlight today's opening hours (Pacific time)
  const day = new Intl.DateTimeFormat("en-CA", { weekday: "long", timeZone: "America/Vancouver" })
    .format(new Date()).toLowerCase();
  document.querySelectorAll(`[data-day="${day}"]`).forEach((row) => row.classList.add("today"));

  // "Open now" status in the top bar (Pacific time)
  const HOURS = { // [open, close] in minutes after midnight
    monday: [540, 1020], tuesday: [540, 1020], wednesday: [540, 1020], thursday: [540, 1020],
    friday: [540, 1020], saturday: [540, 660], sunday: [540, 780],
  };
  const ORDER = ["sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday"];
  const fmt = (m) => {
    const h = Math.floor(m / 60), mm = m % 60, ap = h >= 12 ? "pm" : "am";
    return `${((h + 11) % 12) + 1}${mm ? ":" + String(mm).padStart(2, "0") : ""} ${ap}`;
  };
  const parts = new Intl.DateTimeFormat("en-CA", { timeZone: "America/Vancouver", hour: "numeric", minute: "numeric", hourCycle: "h23" })
    .formatToParts(new Date());
  const nowMin = Number(parts.find((p) => p.type === "hour").value) * 60 + Number(parts.find((p) => p.type === "minute").value);
  const [open, close] = HOURS[day];
  let statusText, isOpen = false;
  if (nowMin >= open && nowMin < close) { isOpen = true; statusText = `Open now · until ${fmt(close)}`; }
  else if (nowMin < open) { statusText = `Closed · opens ${fmt(open)}`; }
  else {
    const next = ORDER[(ORDER.indexOf(day) + 1) % 7];
    statusText = `Closed · opens ${fmt(HOURS[next][0])} tomorrow`;
  }
  document.querySelectorAll("[data-open-status]").forEach((el) => {
    el.innerHTML = `<span class="status-dot${isOpen ? "" : " closed"}"></span>${statusText}`;
  });

  // Footer year
  document.querySelectorAll("[data-year]").forEach((el) => { el.textContent = new Date().getFullYear(); });

  // Forms
  document.querySelectorAll("form[data-form]").forEach((form) => {
    // Until a form service is connected, say so before anyone starts typing
    if (!FORM_ENDPOINT) {
      const note = document.createElement("p");
      note.className = "form-offline";
      note.innerHTML = `Online requests are coming soon. For now, please call us at <a href="tel:+17789750017">${PHONE_DISPLAY}</a> and we'll take care of it right away.`;
      const heading = form.querySelector("h2");
      if (heading) (heading.nextElementSibling || heading).insertAdjacentElement("afterend", note);
      else form.prepend(note);
    }
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const status = form.querySelector(".form-status");
      const button = form.querySelector("button[type='submit']");
      const show = (cls, msg) => {
        if (!status) return;
        status.className = `form-status show ${cls}`;
        status.textContent = msg;
      };

      if (!form.checkValidity()) { form.reportValidity(); return; }

      if (!FORM_ENDPOINT) {
        show("info", `Online requests aren't switched on yet. Please call us at ${PHONE_DISPLAY} and we'll take care of it right away.`);
        return;
      }

      button.disabled = true;
      const label = button.textContent;
      button.textContent = "Sending…";
      try {
        const data = new FormData(form);
        data.append("_form", form.dataset.form);
        const res = await fetch(FORM_ENDPOINT, { method: "POST", body: data, headers: { Accept: "application/json" } });
        if (!res.ok) throw new Error(String(res.status));
        form.reset();
        show("ok", form.dataset.success || "Thank you! We've received your request and will contact you shortly.");
        status.tabIndex = -1;
        status.focus();
      } catch {
        show("info", `Sorry, something went wrong sending your request. Please call us at ${PHONE_DISPLAY}.`);
      } finally {
        button.disabled = false;
        button.textContent = label;
      }
    });
  });
});

// Hero video: stay on the first frame for visitors who prefer reduced motion
(() => {
  const v = document.querySelector(".hero-media--video video");
  if (!v) return;
  const mq = window.matchMedia("(prefers-reduced-motion: reduce)");
  const apply = () => {
    if (mq.matches) { v.pause(); v.currentTime = 0; }
    else { v.play().catch(() => {}); }
  };
  apply();
  mq.addEventListener("change", apply);
})();

// Page width without the scrollbar, so full-bleed media can line up with the right edge exactly
(() => {
  const set = () => document.documentElement.style.setProperty("--page-w", document.documentElement.clientWidth + "px");
  set();
  window.addEventListener("resize", set);
})();
