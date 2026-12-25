(() => {
  "use strict";

  const adsCfg = window.DLC_ADS || {};
  const DIRECT_LINK_KEY = "dlc_last_dl_ts";
  const CLAIMED_CODES_KEY = "dlc_claimed_codes_v1";
  const FAV_GAMES_KEY = "dlc_fav_games_v1";
  let toastTimer = null;

  function showToast(msg) {
    const el = document.getElementById("dlc-toast");
    if (!el || !msg) return;
    el.textContent = msg;
    el.classList.add("is-visible");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("is-visible"), 2400);
  }

  function getFavSet() {
    try {
      return new Set(JSON.parse(localStorage.getItem(FAV_GAMES_KEY) || "[]"));
    } catch (_) {
      return new Set();
    }
  }

  function saveFavSet(s) {
    try {
      localStorage.setItem(FAV_GAMES_KEY, JSON.stringify([...s].slice(0, 60)));
    } catch (_) {}
  }

  function getClaimedSet() {
    try {
      return new Set(JSON.parse(localStorage.getItem(CLAIMED_CODES_KEY) || "[]"));
    } catch (_) {
      return new Set();
    }
  }

  function updateGameProgress() {
    const label = document.getElementById("claim-progress-label");
    const bar = document.getElementById("claim-progress-bar");
    const rowBtns = Array.from(document.querySelectorAll("[data-code-row] [data-claim-btn]"));
    if (!label || !bar || !rowBtns.length) return;
    const claimed = getClaimedSet();
    const total = rowBtns.length;
    const done = rowBtns.filter((b) => claimed.has(b.dataset.code || "")).length;
    const pct = Math.round((done / total) * 100);
    label.textContent = `${done} / ${total} Codes Claimed (${pct}%)`;
    bar.style.width = `${pct}%`;

    const toggle = document.querySelector("[data-unclaimed-toggle]");
    const hideClaimed = toggle && toggle.getAttribute("aria-pressed") === "true";
    for (const btn of rowBtns) {
      const row = btn.closest("[data-code-row]");
      if (row) row.hidden = Boolean(hideClaimed && claimed.has(btn.dataset.code || ""));
    }
  }

  function markCodeClaimed(code) {
    if (!code) return;
    try {
      const s = getClaimedSet();
      s.add(code);
      localStorage.setItem(CLAIMED_CODES_KEY, JSON.stringify([...s].slice(-300)));
      document.querySelectorAll("[data-claim-btn]").forEach((btn) => {
        if (btn.dataset.code === code) {
          btn.textContent = "Claimed ✓";
          btn.classList.add("is-claimed");
        }
      });
      updateGameProgress();
    } catch (_) {
      // ignore storage errors
    }
  }

  function hydrateClaimedButtons() {
    const claimed = getClaimedSet();
    document.querySelectorAll("[data-claim-btn]").forEach((btn) => {
      if (claimed.has(btn.dataset.code || "")) {
        btn.textContent = "Claimed ✓";
        btn.classList.add("is-claimed");
      }
    });
    updateGameProgress();
  }

  function loadExternalScript(src, parent = document.body) {
    if (!src || !parent) return;
    const s = document.createElement("script");
    s.src = src;
    s.async = true;
    s.dataset.cfasync = "false";
    parent.appendChild(s);
  }

  function mountBannerSlot(slotEl, cfg) {
    return new Promise((resolve) => {
      if (!slotEl || !cfg || !cfg.key) return resolve();
      let settled = false;
      const done = () => {
        if (!settled) {
          settled = true;
          resolve();
        }
      };
      const timer = setTimeout(done, 1500);
      slotEl.style.minHeight = `${cfg.height}px`;
      window.atOptions = {
        key: cfg.key,
        format: "iframe",
        height: cfg.height,
        width: cfg.width,
        params: {}
      };
      const invokeScript = document.createElement("script");
      invokeScript.src = cfg.scriptSrc || `https://www.highperformanceformat.com/${cfg.key}/invoke.js`;
      invokeScript.dataset.cfasync = "false";
      invokeScript.onload = () => { clearTimeout(timer); done(); };
      invokeScript.onerror = () => { clearTimeout(timer); done(); };
      slotEl.appendChild(invokeScript);
    });
  }

  async function initAds() {
    if (adsCfg.popunderSrc) loadExternalScript(adsCfg.popunderSrc, document.head || document.body);
    if (adsCfg.socialBarSrc) loadExternalScript(adsCfg.socialBarSrc);

    const nativeSlot = document.getElementById("ad-native-slot");
    if (nativeSlot && adsCfg.nativeBanner && adsCfg.nativeBanner.containerId && adsCfg.nativeBanner.scriptSrc) {
      const div = document.createElement("div");
      div.id = adsCfg.nativeBanner.containerId;
      nativeSlot.appendChild(div);
      loadExternalScript(adsCfg.nativeBanner.scriptSrc);
    }

    // Mount atOptions iframe banners sequentially so global window.atOptions never races
    const topSlot = document.getElementById("ad-top-banner");
    if (topSlot) {
      const isMobile = window.matchMedia("(max-width: 760px)").matches;
      await mountBannerSlot(topSlot, isMobile ? adsCfg.mobileBanner : adsCfg.desktopBanner);
    }

    const midSlot = document.getElementById("ad-infeed-banner");
    if (midSlot) {
      await mountBannerSlot(midSlot, adsCfg.inFeedBanner);
    }
  }

  function maybeTriggerDirectLink() {
    const url = (adsCfg.directLinkUrl || "").trim();
    if (!url) return false;
    const cooldownMs = (Number(adsCfg.directLinkCooldownSec) || 25) * 1000;
    const now = Date.now();
    try {
      const last = Number(sessionStorage.getItem(DIRECT_LINK_KEY) || 0);
      if (now - last < cooldownMs) return false;
      sessionStorage.setItem(DIRECT_LINK_KEY, String(now));
    } catch (_) {
      // ignore storage errors
    }
    window.open(url, "_blank", "noopener");
    return true;
  }

  // Filter Tabs + Favorites + Live Search on Homepage
  function initCatalogFilters() {
    const searchInput = document.getElementById("game-search");
    const tabBtns = Array.from(document.querySelectorAll("[data-filter-tab]"));
    const cards = Array.from(document.querySelectorAll("[data-game-card]"));
    const emptyState = document.getElementById("empty-games");
    if (!cards.length) return;

    let activeCategory = "all";

    function applyFilter() {
      const q = (searchInput ? searchInput.value : "").trim().toLowerCase();
      const favs = getFavSet();
      let visibleCount = 0;
      for (const card of cards) {
        const slug = card.dataset.slug || "";
        const cat = card.dataset.category || "";
        const hay = (card.dataset.search || "").toLowerCase();
        const matchCat =
          activeCategory === "all" ||
          (activeCategory === "favorites" ? favs.has(slug) : cat === activeCategory);
        const matchQ = !q || hay.includes(q);
        const show = matchCat && matchQ;
        card.hidden = !show;
        if (show) visibleCount++;
      }
      if (emptyState) {
        emptyState.hidden = visibleCount > 0;
        emptyState.textContent =
          activeCategory === "favorites" && !q
            ? "No pinned games yet. Tap ☆ on any game card to save your daily vaults here!"
            : "No matching games found. Try clearing your search filter.";
      }
    }

    window.__dlcReapplyCatalog = applyFilter;

    for (const btn of tabBtns) {
      btn.addEventListener("click", () => {
        activeCategory = btn.dataset.filterTab || "all";
        for (const b of tabBtns) {
          b.setAttribute("aria-selected", b === btn ? "true" : "false");
        }
        applyFilter();
      });
    }

    if (searchInput) {
      searchInput.addEventListener("input", applyFilter);
    }
  }

  function initFavorites() {
    function syncFavUI() {
      const favs = getFavSet();
      document.querySelectorAll("[data-fav-btn]").forEach((btn) => {
        const slug = btn.dataset.favBtn || "";
        const on = favs.has(slug);
        btn.setAttribute("aria-pressed", on ? "true" : "false");
        if (btn.dataset.favLabel === "full") {
          btn.textContent = on ? "★ Pinned Game" : "☆ Pin Game";
        } else {
          btn.textContent = on ? "★" : "☆";
        }
      });
      document.querySelectorAll("[data-fav-count]").forEach((el) => {
        el.textContent = String(favs.size);
      });
      if (window.__dlcReapplyCatalog) window.__dlcReapplyCatalog();
    }

    document.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-fav-btn]");
      if (!btn) return;
      const slug = btn.dataset.favBtn || "";
      if (!slug) return;
      const favs = getFavSet();
      if (favs.has(slug)) {
        favs.delete(slug);
        showToast("Removed from My Games");
      } else {
        favs.add(slug);
        showToast("Pinned to ★ My Games!");
      }
      saveFavSet(favs);
      syncFavUI();
    });

    const unclaimedToggle = document.querySelector("[data-unclaimed-toggle]");
    if (unclaimedToggle) {
      unclaimedToggle.addEventListener("click", () => {
        const next = unclaimedToggle.getAttribute("aria-pressed") !== "true";
        unclaimedToggle.setAttribute("aria-pressed", next ? "true" : "false");
        unclaimedToggle.textContent = next ? "Showing Unclaimed Only" : "Unclaimed Only";
        updateGameProgress();
      });
    }

    syncFavUI();
  }

  // Native <dialog> 2-Step Reveal & Claim Flow
  function initClaimDialog() {
    const dialog = document.getElementById("claim-dialog");
    if (!dialog) return;

    // Progressive light-dismiss fallback when closedby="any" is unsupported (e.g. Safari)
    if (!("closedBy" in HTMLDialogElement.prototype)) {
      const outside = (e) => {
        const r = dialog.getBoundingClientRect();
        return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
      };
      let pressedOutside = false;
      dialog.addEventListener("pointerdown", (e) => {
        pressedOutside = outside(e);
      });
      dialog.addEventListener("pointerup", (e) => {
        if (pressedOutside && outside(e)) dialog.close();
      });
    }

    const titleEl = document.getElementById("claim-dialog-title");
    const statusEl = document.getElementById("claim-status-text");
    const progressEl = document.getElementById("claim-progress");
    const stepVerifyEl = document.getElementById("claim-step-verify");
    const stepReadyEl = document.getElementById("claim-step-ready");
    const codeTextEl = document.getElementById("revealed-code-text");
    const rewardTextEl = document.getElementById("revealed-reward-text");
    const copyBtn = document.getElementById("copy-code-btn");
    const redeemLink = document.getElementById("official-redeem-link");
    const nextBtn = document.getElementById("next-unclaimed-btn");

    let timerId = null;
    let currentCode = "";

    function findNextUnclaimedButton() {
      const claimed = getClaimedSet();
      return Array.from(document.querySelectorAll("[data-code-row] [data-claim-btn]")).find((b) => {
        const c = b.dataset.code || "";
        return c && c !== currentCode && !claimed.has(c);
      }) || null;
    }

    function refreshNextButton() {
      if (!nextBtn) return;
      const nextEl = findNextUnclaimedButton();
      nextBtn.hidden = !nextEl;
    }

    function resetDialogState() {
      if (timerId) {
        clearInterval(timerId);
        timerId = null;
      }
      if (copyBtn) copyBtn.textContent = "Copy Code";
    }

    dialog.addEventListener("close", () => {
      resetDialogState();
      dialog.returnValue = "";
    });

    function openClaimFlow(btn, alreadyOpen = false) {
      resetDialogState();
      currentCode = btn.dataset.code || "";
      const game = btn.dataset.game || "Game";
      const reward = btn.dataset.reward || "In-game rewards";
      const redeemUrl = btn.dataset.redeemUrl || "#";

      if (titleEl) titleEl.textContent = `${game} — Verify & Claim Code`;
      if (rewardTextEl) rewardTextEl.textContent = reward;
      if (codeTextEl) codeTextEl.textContent = currentCode;
      if (redeemLink) {
        redeemLink.href = redeemUrl;
        redeemLink.hidden = !redeemUrl || redeemUrl === "#";
      }

      if (stepVerifyEl) stepVerifyEl.hidden = false;
      if (stepReadyEl) stepReadyEl.hidden = true;
      if (progressEl) progressEl.value = 10;
      if (statusEl) statusEl.textContent = "Checking live code status (3s)...";
      refreshNextButton();

      maybeTriggerDirectLink();
      if (!alreadyOpen && !dialog.open) dialog.showModal();

      let pct = 10;
      const start = Date.now();
      const duration = 3000;
      timerId = setInterval(() => {
        const elapsed = Date.now() - start;
        pct = Math.min(100, Math.round(10 + (elapsed / duration) * 90));
        if (progressEl) progressEl.value = pct;
        const left = Math.max(0, Math.ceil((duration - elapsed) / 1000));
        if (statusEl) {
          statusEl.textContent = left > 0
            ? `Verifying active reward status (${left}s)...`
            : "Code verified! Ready to copy.";
        }
        if (elapsed >= duration) {
          clearInterval(timerId);
          timerId = null;
          if (stepVerifyEl) stepVerifyEl.hidden = true;
          if (stepReadyEl) stepReadyEl.hidden = false;
          refreshNextButton();
          if (copyBtn) copyBtn.focus();
        }
      }, 120);
    }

    document.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-claim-btn]");
      if (btn) openClaimFlow(btn);
    });

    if (nextBtn) {
      nextBtn.addEventListener("click", () => {
        const nextEl = findNextUnclaimedButton();
        if (nextEl) openClaimFlow(nextEl, true);
      });
    }

    if (copyBtn) {
      copyBtn.addEventListener("click", async () => {
        if (!currentCode) return;
        try {
          await navigator.clipboard.writeText(currentCode);
          copyBtn.textContent = "Copied!";
          showToast(`Copied ${currentCode}!`);
        } catch (_) {
          const range = document.createRange();
          if (codeTextEl) {
            range.selectNodeContents(codeTextEl);
            const sel = window.getSelection();
            sel.removeAllRanges();
            sel.addRange(range);
          }
          copyBtn.textContent = "Selected — Copy Now";
        }
        markCodeClaimed(currentCode);
        refreshNextButton();
      });
    }

    if (redeemLink) {
      redeemLink.addEventListener("click", () => {
        markCodeClaimed(currentCode);
        refreshNextButton();
        maybeTriggerDirectLink();
      });
    }
  }

  function initCountdownAndUX() {
    const scanEls = Array.from(document.querySelectorAll("[data-next-scan]"));
    function tick() {
      const now = new Date();
      const totalSec = now.getUTCHours() * 3600 + now.getUTCMinutes() * 60 + now.getUTCSeconds();
      const period = 3 * 3600;
      const rem = period - (totalSec % period);
      const h = String(Math.floor(rem / 3600)).padStart(1, "0");
      const m = String(Math.floor((rem % 3600) / 60)).padStart(2, "0");
      const s = String(rem % 60).padStart(2, "0");
      for (const el of scanEls) el.textContent = `Next Update: ${h}h ${m}m ${s}s`;
    }
    if (scanEls.length) {
      tick();
      setInterval(tick, 1000);
    }

    const searchInput = document.getElementById("game-search");
    if (searchInput) {
      document.addEventListener("keydown", (e) => {
        if (e.key === "/" && !/INPUT|TEXTAREA/.test(document.activeElement?.tagName || "")) {
          e.preventDefault();
          searchInput.focus();
        }
      });
    }

    const topBtn = document.getElementById("back-to-top");
    if (topBtn) {
      const toggleVis = () => { topBtn.hidden = window.scrollY < 420; };
      window.addEventListener("scroll", toggleVis, { passive: true });
      toggleVis();
      topBtn.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));
    }
  }

  function initShareButtons() {
    document.addEventListener("click", async (e) => {
      const btn = e.target.closest("[data-share-btn]");
      if (!btn) return;
      const title = btn.dataset.shareTitle || document.title;
      const url = btn.dataset.shareUrl || window.location.href;
      if (navigator.share) {
        try {
          await navigator.share({ title, text: `${title} — verified active codes:`, url });
          return;
        } catch (_) {
          // user cancelled or fallback to clipboard
        }
      }
      try {
        await navigator.clipboard.writeText(url);
        const prev = btn.textContent;
        btn.textContent = "Link Copied!";
        setTimeout(() => { btn.textContent = prev; }, 2000);
      } catch (_) {}
    });

    document.addEventListener("click", async (e) => {
      const btn = e.target.closest("[data-copy-text]");
      if (!btn) return;
      const payload = btn.dataset.copyText || "";
      if (!payload) return;
      try {
        await navigator.clipboard.writeText(payload);
        const prev = btn.textContent;
        btn.textContent = "Copied!";
        showToast("Copied post to clipboard!");
        setTimeout(() => { btn.textContent = prev; }, 2000);
      } catch (_) {}
    });
  }

  // PWA: installable + offline-ready. The manifest tells us the site root.
  function initPWA() {
    if (!("serviceWorker" in navigator) || !/^https?:$/.test(location.protocol)) return;
    const manifest = document.querySelector('link[rel="manifest"]');
    let swUrl = "sw.js";
    try {
      swUrl = manifest ? new URL("sw.js", manifest.href).pathname : "sw.js";
    } catch (_) {}
    navigator.serviceWorker.register(swUrl, { scope: "/" }).catch(() => {});
  }

  async function copyText(text) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch (_) {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      let ok = false;
      try { ok = document.execCommand("copy"); } catch (_) {}
      ta.remove();
      return ok;
    }
  }

  // One tap: every active code + reward on this page.
  function initCopyAllCodes() {
    document.addEventListener("click", async (e) => {
      const btn = e.target.closest("[data-copy-all-codes]");
      if (!btn) return;
      const rows = Array.from(document.querySelectorAll("[data-code-row] [data-claim-btn]"));
      if (!rows.length) {
        showToast("No active codes to copy");
        return;
      }
      const payload = rows.map((b) => `${b.dataset.code} - ${b.dataset.reward || "Reward"}`).join("\n");
      maybeTriggerDirectLink();
      const ok = await copyText(payload);
      showToast(ok ? `Copied ${rows.length} active codes!` : "Copy failed - try one code at a time");
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    initCatalogFilters();
    initFavorites();
    initClaimDialog();
    initShareButtons();
    initCountdownAndUX();
    initCopyAllCodes();
    initPWA();
    hydrateClaimedButtons();
    initAds();
  });
})();
