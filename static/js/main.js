(function () {
  const navToggle = document.getElementById("navToggle");
  const mobileNav = document.getElementById("mobileNav");

  if (navToggle && mobileNav) {
    navToggle.addEventListener("click", () => {
      const isOpen = navToggle.getAttribute("aria-expanded") === "true";
      navToggle.setAttribute("aria-expanded", String(!isOpen));
      mobileNav.classList.toggle("hidden", isOpen);
    });
  }

  // Fade-up reveal on scroll
  const revealEls = Array.from(document.querySelectorAll(".fade-up"));
  if ("IntersectionObserver" in window && revealEls.length) {
    const io = new IntersectionObserver(
      (entries) => {
        for (const e of entries) {
          if (e.isIntersecting) e.target.classList.add("is-visible");
        }
      },
      { threshold: 0.12 }
    );
    revealEls.forEach((el) => io.observe(el));
  } else {
    revealEls.forEach((el) => el.classList.add("is-visible"));
  }

  // Animated counters
  const counters = Array.from(document.querySelectorAll("[data-counter]"));
  const animateCounter = (el) => {
    const target = Number(el.getAttribute("data-counter") || "0");
    const duration = 1100;
    const start = performance.now();
    const from = 0;
    const step = (t) => {
      const p = Math.min(1, (t - start) / duration);
      const eased = 1 - Math.pow(1 - p, 3);
      const val = Math.round(from + (target - from) * eased);
      el.textContent = val.toLocaleString();
      if (p < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  };

  if ("IntersectionObserver" in window && counters.length) {
    const io = new IntersectionObserver(
      (entries) => {
        for (const e of entries) {
          if (e.isIntersecting && !e.target.__counted) {
            e.target.__counted = true;
            animateCounter(e.target);
          }
        }
      },
      { threshold: 0.35 }
    );
    counters.forEach((el) => io.observe(el));
  } else {
    counters.forEach((el) => animateCounter(el));
  }

  // Countdown timer (expects data-countdown-iso)
  const countdownEl = document.querySelector("[data-countdown-iso]");
  if (countdownEl) {
    const iso = countdownEl.getAttribute("data-countdown-iso");
    const target = iso ? new Date(iso).getTime() : null;
    const format = (ms) => {
      const s = Math.max(0, Math.floor(ms / 1000));
      const d = Math.floor(s / 86400);
      const h = Math.floor((s % 86400) / 3600);
      const m = Math.floor((s % 3600) / 60);
      const sec = s % 60;
      return { d, h, m, sec };
    };
    const tick = () => {
      if (!target) return;
      const diff = target - Date.now();
      const { d, h, m, sec } = format(diff);
      const parts = countdownEl.querySelectorAll("[data-part]");
      parts.forEach((p) => {
        const key = p.getAttribute("data-part");
        if (key === "d") p.textContent = String(d);
        if (key === "h") p.textContent = String(h).padStart(2, "0");
        if (key === "m") p.textContent = String(m).padStart(2, "0");
        if (key === "s") p.textContent = String(sec).padStart(2, "0");
      });
      if (diff <= 0) countdownEl.classList.add("hidden");
    };
    tick();
    setInterval(tick, 1000);
  }

  // Lightweight gallery lightbox (expects [data-lightbox-src])
  const lbLinks = Array.from(document.querySelectorAll("[data-lightbox-src]"));
  if (lbLinks.length) {
    const overlay = document.createElement("div");
    overlay.className =
      "fixed inset-0 z-[80] hidden items-center justify-center bg-black/80 p-4";
    overlay.innerHTML =
      '<div class="max-w-5xl w-full"><button class="mb-3 inline-flex items-center justify-center rounded-xl border border-white/20 bg-white/10 px-4 py-2 text-sm font-semibold hover:bg-white/15 transition" id="lbClose">Close</button><div class="rounded-2xl border border-white/15 bg-black/30 p-2 shadow-glow"><img id="lbImg" alt="" class="w-full h-auto rounded-xl" loading="eager" /></div></div>';
    document.body.appendChild(overlay);
    const img = overlay.querySelector("#lbImg");
    const closeBtn = overlay.querySelector("#lbClose");
    const close = () => overlay.classList.add("hidden");
    closeBtn && closeBtn.addEventListener("click", close);
    overlay.addEventListener("click", (e) => {
      if (e.target === overlay) close();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") close();
    });

    lbLinks.forEach((a) => {
      a.addEventListener("click", (e) => {
        e.preventDefault();
        const src = a.getAttribute("data-lightbox-src");
        const alt = a.getAttribute("data-lightbox-alt") || "";
        if (img && src) {
          img.src = src;
          img.alt = alt;
          overlay.classList.remove("hidden");
          overlay.classList.add("flex");
        }
      });
    });
  }
})();

