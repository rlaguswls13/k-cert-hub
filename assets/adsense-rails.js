(function () {
  'use strict';

  var currentScript = document.currentScript;
  var rawRoot = (currentScript && currentScript.getAttribute('data-root')) || './';
  var rootPrefix = rawRoot.endsWith('/') ? rawRoot : rawRoot + '/';
  var previewMode = false;

  try {
    previewMode = new URLSearchParams(window.location.search).get('ad_preview') === '1';
  } catch (e) {
    previewMode = false;
  }

  var state = {
    config: null,
    scriptLoaded: false,
    rails: {
      left: null,
      right: null
    },
    pushed: {
      left: false,
      right: false
    },
    resizeTimer: null
  };

  function setStatus(status) {
    document.documentElement.dataset.kcertAdsStatus = status;
  }

  function isValidClient(val) {
    return typeof val === 'string' && /^ca-pub-\d+$/.test(val.trim());
  }

  function isValidSlot(val) {
    return typeof val === 'string' && /^\d+$/.test(val.trim());
  }

  function isExcludedPath(excludePaths) {
    if (!Array.isArray(excludePaths) || excludePaths.length === 0) return false;
    var path = window.location.pathname || '/';
    return excludePaths.some(function (pattern) {
      if (typeof pattern !== 'string' || !pattern.trim()) return false;
      var trimmed = pattern.trim();
      if (trimmed.endsWith('*')) {
        return path.indexOf(trimmed.slice(0, -1)) !== -1;
      }
      return path === trimmed || path.indexOf(trimmed) !== -1;
    });
  }

  function findMainElement() {
    var clientWidth = document.documentElement.clientWidth || window.innerWidth;
    var candidates = [];
    var mains = document.querySelectorAll('main');
    var i;
    for (i = 0; i < mains.length; i++) candidates.push(mains[i]);
    var fallbacks = document.querySelectorAll('.container, .max-w-7xl, .max-w-6xl');
    for (i = 0; i < fallbacks.length; i++) candidates.push(fallbacks[i]);

    for (i = 0; i < candidates.length; i++) {
      var el = candidates[i];
      var rect = el.getBoundingClientRect();
      if (rect.width >= 320 && rect.width <= clientWidth - 100) {
        return el;
      }
    }
    return null;
  }

  function measureTopOffset(configTopOffset) {
    var base = Number(configTopOffset) || 96;
    var els = document.querySelectorAll('header, .topbar, .hub-topbar');
    var maxVisibleBottom = 0;
    var topbarHeight = 0;
    var maxHeaderHeight = 0;
    for (var i = 0; i < els.length; i++) {
      var el = els[i];
      var rect = el.getBoundingClientRect();
      if (rect.height <= 0) continue;
      if (rect.top >= -1 && rect.top < 240) {
        maxVisibleBottom = Math.max(maxVisibleBottom, Math.ceil(rect.bottom));
      }
      if (el.tagName === 'HEADER') {
        if (rect.height < 220) {
          maxHeaderHeight = Math.max(maxHeaderHeight, rect.height);
        }
      } else if (!el.closest('header') && rect.height < 120) {
        topbarHeight += rect.height;
      }
    }
    var headerClearance = Math.max(maxVisibleBottom, Math.ceil(topbarHeight + maxHeaderHeight));
    return Math.min(240, Math.max(base, headerClearance + 16));
  }

  function ensureAdSenseScript(client) {
    if (state.scriptLoaded) return;
    var existing = document.querySelector(
      'script[src*="pagead2.googlesyndication.com/pagead/js/adsbygoogle.js"]'
    );
    if (existing) {
      state.scriptLoaded = true;
      return;
    }
    var script = document.createElement('script');
    script.async = true;
    script.crossOrigin = 'anonymous';
    script.fetchPriority = 'low';
    script.src =
      'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=' +
      encodeURIComponent(client);
    document.head.appendChild(script);
    state.scriptLoaded = true;
  }

  function createRail(side, client, slotId, railWidth, railHeight) {
    var aside = document.createElement('aside');
    aside.className = 'kcert-ad-rail kcert-ad-rail--' + side;
    aside.setAttribute('aria-label', side === 'left' ? '좌측 사이드 광고' : '우측 사이드 광고');
    aside.dataset.side = side;

    var label = document.createElement('div');
    label.className = 'kcert-ad-rail__label';
    label.textContent = previewMode ? 'AD PREVIEW' : 'AD';
    aside.appendChild(label);

    if (previewMode) {
      var preview = document.createElement('div');
      preview.className = 'kcert-ad-rail__preview';
      var title = document.createElement('strong');
      title.textContent = (side === 'left' ? '좌측' : '우측') + ' 사이드 레일';
      var size = document.createElement('span');
      size.textContent = railWidth + '×' + railHeight + ' px';
      var hint = document.createElement('span');
      hint.textContent = slotId ? '슬롯 연결됨' : '슬롯 ID 미설정 (미리보기)';
      preview.appendChild(title);
      preview.appendChild(size);
      preview.appendChild(hint);
      aside.appendChild(preview);
    } else {
      var slotWrap = document.createElement('div');
      slotWrap.className = 'kcert-ad-rail__slot';
      var ins = document.createElement('ins');
      ins.className = 'adsbygoogle';
      ins.style.display = 'inline-block';
      ins.style.width = railWidth + 'px';
      ins.style.height = railHeight + 'px';
      ins.setAttribute('data-ad-client', client);
      ins.setAttribute('data-ad-slot', slotId);
      slotWrap.appendChild(ins);
      aside.appendChild(slotWrap);
    }

    document.body.appendChild(aside);
    return aside;
  }

  function hideRail(side) {
    if (state.rails[side]) {
      state.rails[side].hidden = true;
    }
  }

  function layoutRails() {
    var config = state.config;
    if (!config) return;

    var railWidth = Number(config.railWidth) || 160;
    var railHeight = Number(config.railHeight) || 600;
    var minViewportWidth = Math.max(1560, Number(config.minViewportWidth) || 1680);
    var clientWidth = document.documentElement.clientWidth || window.innerWidth;
    var clientHeight = document.documentElement.clientHeight || window.innerHeight;
    var topPx = measureTopOffset(config.topOffset);
    var minViewportHeight = topPx + railHeight + 90;
    var requiredSideSpace = railWidth + 24;

    var client = typeof config.client === 'string' ? config.client.trim() : '';
    var slots = config.slots || {};
    var leftSlot = typeof slots.left === 'string' ? slots.left.trim() : '';
    var rightSlot = typeof slots.right === 'string' ? slots.right.trim() : '';
    var hasLeftSlot = isValidSlot(leftSlot);
    var hasRightSlot = isValidSlot(rightSlot);

    if (clientWidth < minViewportWidth || clientHeight < minViewportHeight) {
      hideRail('left');
      hideRail('right');
      setStatus('viewport-hidden');
      return;
    }

    var mainEl = findMainElement();
    if (!mainEl) {
      hideRail('left');
      hideRail('right');
      setStatus('viewport-hidden');
      return;
    }

    var mainRect = mainEl.getBoundingClientRect();
    var leftSpace = Math.floor(mainRect.left);
    var rightSpace = Math.floor(clientWidth - mainRect.right);

    var showLeft = leftSpace >= requiredSideSpace && (previewMode || hasLeftSlot);
    var showRight = rightSpace >= requiredSideSpace && (previewMode || hasRightSlot);

    if (!showLeft && !showRight) {
      hideRail('left');
      hideRail('right');
      setStatus('viewport-hidden');
      return;
    }

    if (!previewMode) {
      ensureAdSenseScript(client);
    }

    var sides = [
      { key: 'left', show: showLeft, space: leftSpace, slot: hasLeftSlot ? leftSlot : '' },
      { key: 'right', show: showRight, space: rightSpace, slot: hasRightSlot ? rightSlot : '' }
    ];

    for (var i = 0; i < sides.length; i++) {
      var info = sides[i];
      if (!info.show) {
        hideRail(info.key);
        continue;
      }
      if (!state.rails[info.key]) {
        state.rails[info.key] = createRail(info.key, client, info.slot, railWidth, railHeight);
      }
      var el = state.rails[info.key];
      var offset = Math.max(12, Math.floor((info.space - railWidth) / 2));
      el.style.top = topPx + 'px';
      el.style.width = railWidth + 'px';
      if (info.key === 'left') {
        el.style.left = offset + 'px';
        el.style.right = 'auto';
      } else {
        el.style.right = offset + 'px';
        el.style.left = 'auto';
      }
      el.hidden = false;

      if (!previewMode && !state.pushed[info.key]) {
        try {
          (window.adsbygoogle = window.adsbygoogle || []).push({});
          state.pushed[info.key] = true;
        } catch (err) {
          state.pushed[info.key] = true;
        }
      }
    }

    setStatus(previewMode ? 'preview' : 'active');
  }

  function scheduleLayout() {
    if (state.resizeTimer) {
      clearTimeout(state.resizeTimer);
    }
    state.resizeTimer = setTimeout(layoutRails, 150);
  }

  function initWithConfig(config) {
    if (!config || config.enabled !== true) {
      setStatus('disabled');
      return;
    }
    if (isExcludedPath(config.excludePaths)) {
      setStatus('disabled');
      return;
    }

    var client = typeof config.client === 'string' ? config.client.trim() : '';
    var slots = config.slots || {};
    var hasLeftSlot = isValidSlot(slots.left);
    var hasRightSlot = isValidSlot(slots.right);

    // Critical safety guard: never load adsbygoogle.js without valid manual slot IDs
    if (!previewMode && (!isValidClient(client) || (!hasLeftSlot && !hasRightSlot))) {
      setStatus('awaiting-slots');
      return;
    }

    state.config = config;
    layoutRails();
    window.addEventListener('resize', scheduleLayout, { passive: true });
  }

  function start() {
    fetch(rootPrefix + 'data/adsense_config.json', { credentials: 'same-origin' })
      .then(function (res) {
        if (!res.ok) throw new Error('HTTP ' + res.status);
        return res.json();
      })
      .then(function (config) {
        initWithConfig(config);
      })
      .catch(function () {
        setStatus('disabled');
      });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start, { once: true });
  } else {
    start();
  }
})();
