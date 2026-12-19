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

  // Footer year
  document.querySelectorAll("[data-year]").forEach((el) => { el.textContent = new Date().getFullYear(); });

  // Forms
  document.querySelectorAll("form[data-form]").forEach((form) => {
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
      } catch {
        show("info", `Sorry, something went wrong sending your request. Please call us at ${PHONE_DISPLAY}.`);
      } finally {
        button.disabled = false;
        button.textContent = label;
      }
    });
  });
});
