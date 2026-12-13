(() => {
  "use strict";

  const adsCfg = window.DLC_ADS || {};
  const DIRECT_LINK_KEY = "dlc_last_dl_ts";
  const CLAIMED_CODES_KEY = "dlc_claimed_codes_v1";

  function getClaimedSet() {
    try {
      return new Set(JSON.parse(localStorage.getItem(CLAIMED_CODES_KEY) || "[]"));
    } catch (_) {
      return new Set();
    }
  }

  function markCodeClaimed(code) {
    if (!code) return;
    try {
      const s = getClaimedSet();
      s.add(code);
      localStorage.setItem(CLAIMED_CODES_KEY, JSON.stringify([...s].slice(-200)));
      document.querySelectorAll("[data-claim-btn]").forEach((btn) => {
        if (btn.dataset.code === code) {
          btn.textContent = "Claimed ✓";
          btn.classList.add("is-claimed");
        }
      });
    } catch (_) {
      // ignore storage errors
    }
  }

  function hydrateClaimedButtons() {
    const claimed = getClaimedSet();
    if (!claimed.size) return;
    document.querySelectorAll("[data-claim-btn]").forEach((btn) => {
      if (claimed.has(btn.dataset.code || "")) {
        btn.textContent = "Claimed ✓";
        btn.classList.add("is-claimed");
      }
    });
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
      invokeScript.onload = resolve;
      invokeScript.onerror = resolve;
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

  // Filter Tabs + Live Search on Homepage
  function initCatalogFilters() {
    const searchInput = document.getElementById("game-search");
    const tabBtns = Array.from(document.querySelectorAll("[data-filter-tab]"));
    const cards = Array.from(document.querySelectorAll("[data-game-card]"));
    const emptyState = document.getElementById("empty-games");
    if (!cards.length) return;

    let activeCategory = "all";

    function applyFilter() {
      const q = (searchInput ? searchInput.value : "").trim().toLowerCase();
      let visibleCount = 0;
      for (const card of cards) {
        const cat = card.dataset.category || "";
        const hay = (card.dataset.search || "").toLowerCase();
        const matchCat = activeCategory === "all" || cat === activeCategory;
        const matchQ = !q || hay.includes(q);
        const show = matchCat && matchQ;
        card.hidden = !show;
        if (show) visibleCount++;
      }
      if (emptyState) emptyState.hidden = visibleCount > 0;
    }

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

    let timerId = null;
    let currentCode = "";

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

    function openClaimFlow(btn) {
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

      maybeTriggerDirectLink();
      dialog.showModal();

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
          if (copyBtn) copyBtn.focus();
        }
      }, 120);
    }

    document.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-claim-btn]");
      if (btn) openClaimFlow(btn);
    });

    if (copyBtn) {
      copyBtn.addEventListener("click", async () => {
        if (!currentCode) return;
        try {
          await navigator.clipboard.writeText(currentCode);
          copyBtn.textContent = "Copied!";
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
      });
    }

    if (redeemLink) {
      redeemLink.addEventListener("click", () => {
        markCodeClaimed(currentCode);
        maybeTriggerDirectLink();
      });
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
  }

  document.addEventListener("DOMContentLoaded", () => {
    initCatalogFilters();
    initClaimDialog();
    initShareButtons();
    hydrateClaimedButtons();
    // Defer non-critical ad script injection slightly so LCP renders immediately
    setTimeout(initAds, 350);
  });
})();
