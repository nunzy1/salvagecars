/* SalvageCars.com — consent pilot. Analytics loads only after opt-in. */
(() => {
  'use strict';
  const KEY = 'salvagecars.analytics-consent.v1';
  const MEASUREMENT_ID = 'G-5GHWGKFBGP';
  const DISABLE_KEY = 'ga-disable-' + MEASUREMENT_ID;
  const GA_URL = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(MEASUREMENT_ID);
  let analyticsLoaded = false;
  let declinedForPage = false;
  let withdrawalWarning = '';

  function readChoice() {
    if (declinedForPage) return 'declined';
    try {
      const value = localStorage.getItem(KEY);
      if (value === 'accepted' || value === 'declined') return value;
      if (!value) return null;
      let record;
      try { record = JSON.parse(value); } catch (_) { return null; }
      if (!record || typeof record.analytics !== 'boolean' || typeof record.updatedAt !== 'string' || !Number.isFinite(Date.parse(record.updatedAt))) return null;
      return record.analytics ? 'accepted' : 'declined';
    } catch (_) { return null; }
  }

  function storeChoice(value) {
    try {
      const record = JSON.stringify({ analytics: value === 'accepted', updatedAt: new Date().toISOString() });
      localStorage.setItem(KEY, record);
      return localStorage.getItem(KEY) === record;
    } catch (_) { return false; }
  }

  // If a decline cannot be saved, try to invalidate any old opt-in instead.
  function discardStoredChoice() {
    try {
      localStorage.removeItem(KEY);
      return localStorage.getItem(KEY) === null;
    } catch (_) { return false; }
  }

  function clearAnalyticsCookies() {
    const hostname = location.hostname;
    const domains = ['', '; domain=' + hostname, '; domain=.' + hostname];
    const parts = hostname.split('.');
    for (let i = 0; i < parts.length - 1; i++) {
      domains.push('; domain=' + parts.slice(i).join('.'));
      domains.push('; domain=.' + parts.slice(i).join('.'));
    }
    let extraNames = [];
    try {
      extraNames = document.cookie.split(';').map(c => c.split('=')[0].trim()).filter(n => /^_ga_/.test(n));
    } catch (_) { /* Cookie access may be blocked by browser settings. */ }
    for (const name of ['_ga', '_ga_' + MEASUREMENT_ID.replace(/^G-/, ''), ...extraNames]) {
      for (const domain of domains) {
        try {
          document.cookie = name + '=; Max-Age=0; Expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/' + domain + '; SameSite=Lax';
        } catch (_) { /* Continue honoring withdrawal even if cookie deletion is blocked. */ }
      }
    }
  }

  function loadAnalytics() {
    window[DISABLE_KEY] = false;
    if (analyticsLoaded) return;
    analyticsLoaded = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date());
    window.gtag('config', MEASUREMENT_ID);
    const script = document.createElement('script');
    script.async = true;
    script.src = GA_URL;
    document.head.appendChild(script);
  }

  function makeButton(label, primary, callback) {
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = label;
    button.style.cssText = primary
      ? 'background:#1d4ed8;color:#fff;border:1px solid #1d4ed8;padding:10px 16px;border-radius:8px;font-weight:600;cursor:pointer'
      : 'background:#fff;color:#0f172a;border:1px solid #94a3b8;padding:10px 16px;border-radius:8px;font-weight:600;cursor:pointer';
    button.addEventListener('click', callback);
    return button;
  }

  function showBanner(reopened = false) {
    if (document.getElementById('sc-consent-banner')) return;
    const panel = document.createElement('section');
    panel.id = 'sc-consent-banner';
    panel.setAttribute('role', 'region');
    panel.setAttribute('aria-label', 'Analytics privacy choices');
    panel.style.cssText = 'position:fixed;bottom:12px;left:12px;right:12px;z-index:2147483000;max-width:800px;margin:auto;background:#fff;color:#0f172a;border:1px solid #cbd5e1;border-radius:12px;box-shadow:0 8px 30px #0f172a33;padding:18px;font:16px/1.5 system-ui,sans-serif';
    const title = document.createElement('strong');
    title.textContent = 'Your privacy choices';
    const description = document.createElement('p');
    description.style.cssText = 'margin:8px 0 14px;font-size:14px';
    description.append('We use optional analytics cookies to understand visits and improve our educational content. You can decline without losing access. See our ');
    const link = document.createElement('a');
    link.href = '/privacy/';
    link.textContent = 'Privacy Policy';
    link.style.cssText = 'color:#1d4ed8;text-decoration:underline';
    description.append(link, '.');
    const current = readChoice();
    const status = document.createElement('p');
    status.id = 'sc-consent-status';
    status.style.cssText = 'margin:0 0 12px;font-size:14px;font-weight:600';
    status.textContent = current === 'accepted' ? 'Current preference: Analytics accepted' : current === 'declined' ? 'Current preference: Analytics declined' : 'No preference selected — analytics disabled';
    if (withdrawalWarning) {
      status.textContent = withdrawalWarning;
      status.setAttribute('role', 'alert');
    }
    panel.setAttribute('aria-describedby', 'sc-consent-status');
    const actions = document.createElement('div');
    actions.style.cssText = 'display:flex;justify-content:flex-end;flex-wrap:wrap;gap:10px';
    function choose(value) {
      const previous = readChoice();
      if (value === 'declined') {
        // Honor withdrawal immediately, even if browser storage fails.
        declinedForPage = true;
        window[DISABLE_KEY] = true;
        clearAnalyticsCookies();
        if (!storeChoice(value)) {
          const cleared = discardStoredChoice();
          withdrawalWarning = cleared
            ? 'Analytics are disabled on this page. We could not save your preference, but your previous choice was cleared. You may be asked again on your next page.'
            : 'Analytics are disabled on this page. We could not save your preference or confirm removal of your previous choice. Analytics may resume on another page. Please try Decline again or clear this site’s data in your browser before continuing.';
          status.textContent = withdrawalWarning;
          status.setAttribute('role', 'alert');
          // Do not reload: a stale saved acceptance could enable the tag again.
          return;
        }
        withdrawalWarning = '';
        panel.remove();
        if (previous === 'accepted' || analyticsLoaded) {
          // Reload removes the previously loaded Google tag from the page.
          location.reload();
        }
        return;
      }

      if (!storeChoice(value)) {
        status.textContent = withdrawalWarning || (window[DISABLE_KEY] === true
          ? 'Unable to save your preference. Please check your browser settings and try again. Analytics will not be enabled.'
          : 'Unable to save your preference. Your current analytics preference has not changed.');
        status.setAttribute('role', 'alert');
        return;
      }
      const resumeAfterWithdrawal = declinedForPage && analyticsLoaded;
      declinedForPage = false;
      withdrawalWarning = '';
      panel.remove();
      if (resumeAfterWithdrawal) location.reload();
      else loadAnalytics();
    }
    if (reopened) {
      const cancel = makeButton('Cancel', false, () => {
        panel.remove();
        const trigger = document.querySelector('[data-privacy-choices]');
        if (trigger) trigger.focus();
      });
      actions.append(cancel);
    }
    actions.append(makeButton('Decline', false, () => choose('declined')));
    actions.append(makeButton('Accept analytics', true, () => choose('accepted')));
    panel.append(title, description, status, actions);
    const style = document.createElement('style');
    style.textContent = '#sc-consent-banner button:focus-visible,#sc-consent-banner a:focus-visible{outline:3px solid #2563eb;outline-offset:3px}@media(max-width:480px){#sc-consent-banner{bottom:8px!important;left:8px!important;right:8px!important;padding:14px!important;font-size:14px!important}#sc-consent-banner button{flex:1 1 auto;padding:10px!important}}';
    panel.appendChild(style);
    document.body.appendChild(panel);
  }

  function init() {
    document.querySelectorAll('[data-privacy-choices]').forEach(link => {
      link.addEventListener('click', event => {
        event.preventDefault();
        showBanner(true);
        const button = document.querySelector('#sc-consent-banner button');
        if (button) button.focus();
      });
    });
    const choice = readChoice();
    if (choice === 'accepted') loadAnalytics();
    else {
      window[DISABLE_KEY] = true;
      clearAnalyticsCookies();
      if (choice === null) showBanner();
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
