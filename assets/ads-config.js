/* ==========================================================================
   DailyLootCodes.com — Adsterra Configuration
   Paste your Adsterra publisher tags/URLs below and push to go live.
   Leave empty ("") for any placement you want disabled.
   ========================================================================== */
window.DLC_ADS = {
  // 1. Direct Link (Smartlink) — highest converter on "Reveal / Claim Code" buttons
  directLinkUrl: "",
  // Minimum seconds between automatic Direct Link tab opens per visitor (prevents spam)
  directLinkCooldownSec: 25,

  // 2. Social Bar — paste ONLY the <script src="..."> URL from Adsterra
  socialBarSrc: "",

  // 3. Popunder (Optional) — paste ONLY the <script src="..."> URL
  popunderSrc: "",

  // 4. Native Banner — paste containerId (e.g. "container-xxxxx") and invoke.js src
  nativeBanner: {
    containerId: "",
    scriptSrc: ""
  },

  // 5. Responsive Top / In-Feed Display Banners (Adsterra atOptions)
  desktopBanner: {
    key: "",
    width: 728,
    height: 90
  },
  mobileBanner: {
    key: "",
    width: 320,
    height: 50
  },
  inFeedBanner: {
    key: "",
    width: 300,
    height: 250
  }
};
