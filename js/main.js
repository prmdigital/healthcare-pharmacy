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
    // Keep the open menu inside the screen, so its last link can always be reached
    const fit = () => {
      if (!nav.classList.contains("open")) return nav.style.removeProperty("max-height");
      nav.style.maxHeight = `${Math.max(200, window.innerHeight - nav.getBoundingClientRect().top - 12)}px`;
    };
    toggle.addEventListener("click", fit);
    window.addEventListener("resize", fit);
    window.addEventListener("scroll", fit, { passive: true });
    // Escape or a tap outside closes it
    const close = () => { nav.classList.remove("open"); toggle.setAttribute("aria-expanded", "false"); };
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && nav.classList.contains("open")) { close(); toggle.focus(); }
    });
    document.addEventListener("click", (e) => {
      if (nav.classList.contains("open") && !e.target.closest(".site-header")) close();
    });
  }

  // Highlight today's opening hours (Pacific time)
  const day = new Intl.DateTimeFormat("en-CA", { weekday: "long", timeZone: "America/Vancouver" })
    .format(new Date()).toLowerCase();
  document.querySelectorAll(`[data-day="${day}"]`).forEach((row) => row.classList.add("today"));

  // "Open now" status in the top bar (Pacific time)
  const statusEl = document.querySelector("[data-open-status]");
  const HOURS = {}; // [open, close] in minutes after midnight, from src/locations.json
  const mins = (t) => { const [h, m] = t.split(":").map(Number); return h * 60 + m; };
  Object.entries(JSON.parse(statusEl?.dataset.hours || "{}")).forEach(([d, s]) => { HOURS[d] = s.map(mins); });
  const ORDER = ["sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday"];
  const fmt = (m) => {
    const h = Math.floor(m / 60), mm = m % 60, ap = h >= 12 ? "pm" : "am";
    return `${((h + 11) % 12) + 1}${mm ? ":" + String(mm).padStart(2, "0") : ""} ${ap}`;
  };
  const parts = new Intl.DateTimeFormat("en-CA", { timeZone: "America/Vancouver", hour: "numeric", minute: "numeric", hourCycle: "h23" })
    .formatToParts(new Date());
  const nowMin = Number(parts.find((p) => p.type === "hour").value) * 60 + Number(parts.find((p) => p.type === "minute").value);
  const today = HOURS[day];
  const isOpen = Boolean(today && nowMin >= today[0] && nowMin < today[1]);
  let statusText = "closed";
  if (isOpen) statusText = `open until ${fmt(today[1])}`;
  else if (today && nowMin < today[0]) statusText = `closed · opens ${fmt(today[0])}`;
  else {
    for (let i = 1; i <= 7; i++) {
      const next = ORDER[(ORDER.indexOf(day) + i) % 7];
      if (!HOURS[next]) continue;
      const when = i === 1 ? "tomorrow" : next[0].toUpperCase() + next.slice(1);
      statusText = `closed · opens ${fmt(HOURS[next][0])} ${when}`;
      break;
    }
  }
  document.querySelectorAll("[data-open-status]").forEach((el) => {
    el.innerHTML = `<span class="status-dot${isOpen ? "" : " closed"}"></span>${el.dataset.city} ${statusText}`;
  });

  // Footer year
  document.querySelectorAll("[data-year]").forEach((el) => { el.textContent = new Date().getFullYear(); });

  // Small screens: each menu section opens with its own button
  document.querySelectorAll(".nav .has-sub").forEach((item) => {
    const name = item.querySelector("a").textContent.trim();
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "sub-toggle";
    btn.setAttribute("aria-expanded", "false");
    btn.setAttribute("aria-label", `Show ${name} menu`);
    btn.innerHTML = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>';
    btn.addEventListener("click", () => {
      const open = item.classList.toggle("is-open");
      btn.setAttribute("aria-expanded", String(open));
    });
    item.querySelector("a").after(btn);
  });

  // Links from a location page choose that pharmacy in the form
  const picked = new URLSearchParams(location.search).get("location");
  const picker = document.getElementById("pharmacy-location");
  if (picked && picker && [...picker.options].some((o) => o.value === picked)) picker.value = picked;

  // Forms
  document.querySelectorAll("form[data-form]").forEach((form) => {
    // Until a form service is connected, say so before anyone starts typing
    if (!FORM_ENDPOINT) {
      const note = document.createElement("p");
      note.className = "form-offline";
      note.innerHTML = `Online requests are coming soon. For now, please call us at <a href="tel:+17789750017">${PHONE_DISPLAY}</a> and we'll take care of it right away.`;
      const heading = form.querySelector("h2");
      const intro = heading && heading.nextElementSibling;
      if (heading) (intro && intro.tagName === "P" ? intro : heading).insertAdjacentElement("afterend", note);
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

// Floating quick-actions button
(() => {
  const fab = document.querySelector("[data-fab]");
  if (!fab) return;
  const btn = fab.querySelector(".fab-btn");
  const menu = fab.querySelector(".fab-menu");
  const set = (open) => { menu.hidden = !open; btn.setAttribute("aria-expanded", String(open)); };
  btn.addEventListener("click", () => set(menu.hidden));
  document.addEventListener("click", (e) => { if (!fab.contains(e.target)) set(false); });
  fab.addEventListener("focusout", (e) => { if (e.relatedTarget && !fab.contains(e.relatedTarget)) set(false); });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !menu.hidden) { set(false); btn.focus(); }
  });
})();
