/**
 * SPARC — Fluid Flux Glass Interaction, Persistent Ambient Stage & Smooth Navigation Engine
 * - Single source of truth theme (html[data-theme] + Reflex localStorage 'theme')
 * - Persistent wall-clock-synced 3D ambient glass stage (never resets on route switches)
 * - Seamless zero-glitch SPA transitions (top hairline progress bar + gentle exit/enter fade, zero double-flash)
 * - Zero-flash sidebar collapse sync via html[data-sidebar]
 * - Zero-debounce chat Enter submit
 * - rAF-throttled interactive 3D cursor tilt + specular sheen on glass cards
 */
(function() {
  var html = document.documentElement;

  function applyTheme(theme) {
    var t = theme === 'light' ? 'light' : 'dark';
    html.setAttribute('data-theme', t);
    html.classList.remove('light', 'dark');
    html.classList.add(t);
    html.style.colorScheme = t;
    try {
      localStorage.setItem('aa_theme_mode', t);
      localStorage.setItem('theme', t);
    } catch (e) {}
  }

  function applySidebarAttr(collapsed) {
    html.setAttribute('data-sidebar', collapsed ? 'collapsed' : 'expanded');
    var sb = document.querySelector('.app-sidebar');
    if (sb && window.innerWidth > 900) {
      sb.classList.toggle('collapsed', collapsed);
    }
  }

  // 0. Sync theme & sidebar immediately on load
  try {
    var savedTheme = localStorage.getItem('aa_theme_mode') || localStorage.getItem('theme') || 'dark';
    applyTheme(savedTheme);
    applySidebarAttr(localStorage.getItem('aa_sidebar_collapsed') === 'true');
  } catch (e) {}

  function restoreSidebarState() {
    try {
      applySidebarAttr(localStorage.getItem('aa_sidebar_collapsed') === 'true');
    } catch (e) {}
  }

  // 0b. Mount ONE persistent 3D ambient orb stage outside React so orbs never jump/teleport on route changes
  function ensurePersistentFluxStage() {
    if (!document.body || document.getElementById('sparc-persistent-flux')) return;
    var stage = document.createElement('div');
    stage.id = 'sparc-persistent-flux';
    stage.className = 'flux-bg-stage';
    stage.setAttribute('aria-hidden', 'true');

    var now = Date.now();
    var specs = [
      { cls: 'flux-orb flux-orb-1', period: 22000 },
      { cls: 'flux-orb flux-orb-2', period: 26000 },
      { cls: 'flux-orb flux-orb-3', period: 24000 },
      { cls: 'flux-orb flux-orb-4', period: 20000 },
      { cls: 'flux-ring-3d', period: 34000 }
    ];
    for (var i = 0; i < specs.length; i++) {
      var node = document.createElement('div');
      node.className = specs[i].cls;
      node.style.animationDelay = '-' + (now % specs[i].period) + 'ms';
      stage.appendChild(node);
    }
    document.body.insertBefore(stage, document.body.firstChild);
    html.classList.add('has-persistent-flux');
  }

  // 0c. Sleek top liquid progress hairline shown only during slow (>70ms) lazy route chunk loads
  function ensureRouteBar() {
    if (!document.body) return null;
    var bar = document.getElementById('sparc-route-bar');
    if (!bar) {
      bar = document.createElement('div');
      bar.id = 'sparc-route-bar';
      bar.setAttribute('aria-hidden', 'true');
      document.body.appendChild(bar);
    }
    return bar;
  }

  function initPersistentChrome() {
    ensurePersistentFluxStage();
    ensureRouteBar();
    restoreSidebarState();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initPersistentChrome);
  } else {
    initPersistentChrome();
  }

  // 1. Atomic Instant Theme Toggle (0ms, zero inversion)
  window.__toggleThemeInstant = function() {
    try {
      var current = html.getAttribute('data-theme') || 'dark';
      var next = current === 'dark' ? 'light' : 'dark';

      html.classList.add('no-transition');
      applyTheme(next);
      requestAnimationFrame(function() {
        requestAnimationFrame(function() {
          html.classList.remove('no-transition');
        });
      });
    } catch (err) {
      console.warn('Theme toggle error:', err);
    }
  };

  // 2. Instant Sidebar Collapse / Mobile Drawer Toggle
  var sbAnimTimer = null;
  window.__toggleSidebarInstant = function() {
    try {
      var sb = document.querySelector('.app-sidebar');
      var scrim = document.querySelector('.sidebar-scrim');
      if (!sb) return;

      if (window.innerWidth <= 900) {
        var opening = !sb.classList.contains('mobile-open');
        sb.classList.toggle('mobile-open', opening);
        if (scrim) scrim.classList.toggle('visible', opening);
      } else {
        var collapsed = html.getAttribute('data-sidebar') !== 'collapsed';
        html.classList.add('sidebar-animating');
        clearTimeout(sbAnimTimer);
        applySidebarAttr(collapsed);
        sbAnimTimer = setTimeout(function() {
          html.classList.remove('sidebar-animating');
        }, 250);
        try {
          localStorage.setItem('aa_sidebar_collapsed', collapsed ? 'true' : 'false');
        } catch (e) {}
      }
    } catch (err) {
      console.warn('Sidebar toggle error:', err);
    }
  };

  window.__closeMobileSidebar = function() {
    var sb = document.querySelector('.app-sidebar');
    var scrim = document.querySelector('.sidebar-scrim');
    if (sb) sb.classList.remove('mobile-open');
    if (scrim) scrim.classList.remove('visible');
  };

  // 3. Enter submits chat form directly (zero debounce race)
  document.addEventListener('keydown', function(e) {
    if (e.target && e.target.id === 'chat-input-textarea') {
      if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) {
        e.preventDefault();
        var form = e.target.closest('form');
        if (form) {
          if (typeof form.requestSubmit === 'function') {
            form.requestSubmit();
          } else {
            var submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn && !submitBtn.disabled) submitBtn.click();
          }
        }
      }
    }
  });

  // 4. Instant Route Feedback, Optimistic Nav Highlight & Auto-Close Mobile Drawer
  var routeBarTimer = null;
  var routeSafetyTimer = null;
  var publicExitTimer = null;

  function isPublicPath(p) {
    return p === '/' || p === '/login';
  }

  function startRouteFeedback(fromPath, toPath) {
    if (isPublicPath(fromPath) && !isPublicPath(toPath)) {
      html.classList.add('from-public-route');
      clearTimeout(publicExitTimer);
      publicExitTimer = setTimeout(function() {
        html.classList.remove('from-public-route');
      }, 1500);
    }
    html.classList.add('is-route-loading');
    clearTimeout(routeBarTimer);
    clearTimeout(routeSafetyTimer);
    routeBarTimer = setTimeout(function() {
      var bar = ensureRouteBar();
      if (bar && html.classList.contains('is-route-loading')) {
        bar.classList.remove('done');
        bar.classList.add('active');
      }
    }, 70);
    routeSafetyTimer = setTimeout(finishRouteFeedback, 4000);
  }

  function finishRouteFeedback() {
    clearTimeout(routeBarTimer);
    clearTimeout(routeSafetyTimer);
    html.classList.remove('is-route-loading');
    var bar = document.getElementById('sparc-route-bar');
    if (bar && bar.classList.contains('active')) {
      bar.classList.remove('active');
      bar.classList.add('done');
      setTimeout(function() {
        if (!html.classList.contains('is-route-loading')) {
          bar.classList.remove('done');
        }
      }, 320);
    }
  }

  document.addEventListener('click', function(e) {
    var item = e.target && e.target.closest ? e.target.closest('.sidebar-nav-item') : null;
    if (item) {
      var activeItems = document.querySelectorAll('.sidebar-nav-item.active');
      for (var i = 0; i < activeItems.length; i++) {
        activeItems[i].classList.remove('active');
        activeItems[i].removeAttribute('aria-current');
      }
      item.classList.add('active');
      item.setAttribute('aria-current', 'page');
      if (window.innerWidth <= 900) {
        window.__closeMobileSidebar();
      }
    }

    // Trigger smooth outgoing feedback for internal route links (no delay, zero hijack)
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var link = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if (!link) return;
    if (link.target === '_blank' || link.hasAttribute('download')) return;
    var href = link.getAttribute('href') || '';
    if (!href || href.charAt(0) === '#') return;
    try {
      var url = new URL(href, window.location.origin);
      if (url.origin !== window.location.origin) return;
      if (url.pathname !== window.location.pathname) {
        startRouteFeedback(window.location.pathname, url.pathname);
      }
    } catch (err) {}
  }, true);

  // 5. Targeted loading spinner only on true async action buttons
  document.addEventListener('click', function(e) {
    var btn = e.target && e.target.closest ? e.target.closest('button, [role="button"]') : null;
    if (!btn || btn.disabled || btn.classList.contains('is-submitting')) return;
    if (btn.id === 'chat-send-btn') return;

    var txt = (btn.textContent || '').trim().toLowerCase();
    var isAsyncAction = btn.getAttribute('data-action') === 'async' ||
                        txt === 'load benchmark' ||
                        txt.indexOf('run analysis') !== -1 ||
                        txt.indexOf('export pdf') !== -1 ||
                        txt.indexOf('export docx') !== -1 ||
                        txt.indexOf('generate & export') !== -1;

    if (isAsyncAction) {
      btn.classList.add('is-submitting');
      setTimeout(function() {
        btn.classList.remove('is-submitting');
      }, 2500);
    }
  }, true);

  // 6. Smooth rAF-throttled 3D Cursor Tilt & Specular Glass Sheen
  var prefersReduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!prefersReduced) {
    var TILT_SELECTOR = '.landing-feature-card, .landing-benchmark-card, [data-tilt-3d="true"]';
    var activeCard = null;
    var rafId = null;
    var pendingEvent = null;

    function resetCard(card) {
      if (!card) return;
      card.classList.remove('is-tilting');
      card.style.setProperty('--rx', '0deg');
      card.style.setProperty('--ry', '0deg');
      card.style.setProperty('--tz', '0px');
      card.style.setProperty('--sheen-o', '0');
    }

    function applyTilt() {
      rafId = null;
      if (!pendingEvent || !activeCard) return;
      var rect = activeCard.getBoundingClientRect();
      if (rect.width === 0 || rect.height === 0) return;

      var x = pendingEvent.clientX - rect.left;
      var y = pendingEvent.clientY - rect.top;
      var px = Math.max(0, Math.min(1, x / rect.width));
      var py = Math.max(0, Math.min(1, y / rect.height));

      var maxDeg = rect.height > 320 ? 3.5 : 6.5;
      var rx = (0.5 - py) * maxDeg * 2;
      var ry = (px - 0.5) * maxDeg * 2;

      activeCard.style.setProperty('--rx', rx.toFixed(2) + 'deg');
      activeCard.style.setProperty('--ry', ry.toFixed(2) + 'deg');
      activeCard.style.setProperty('--tz', '8px');
      activeCard.style.setProperty('--mx', (px * 100).toFixed(1) + '%');
      activeCard.style.setProperty('--my', (py * 100).toFixed(1) + '%');
      activeCard.style.setProperty('--sheen-o', '1');
    }

    document.addEventListener('pointermove', function(e) {
      if (e.pointerType !== 'mouse') return;
      var target = e.target && e.target.closest ? e.target.closest(TILT_SELECTOR) : null;
      if (target !== activeCard) {
        resetCard(activeCard);
        activeCard = target;
        if (activeCard) activeCard.classList.add('is-tilting');
      }
      if (activeCard) {
        pendingEvent = e;
        if (!rafId) rafId = requestAnimationFrame(applyTilt);
      }
    }, { passive: true });

    document.addEventListener('pointerleave', function() {
      resetCard(activeCard);
      activeCard = null;
    });
  }

  // 7. Clean Route Arrival (NO stripping/re-adding .page-transition — zero double-flash!)
  var lastPath = window.location.pathname;
  function notifyRouteChange() {
    var nextPath = window.location.pathname;
    if (nextPath === lastPath) return;
    var prevPath = lastPath;
    lastPath = nextPath;

    if (isPublicPath(prevPath) && !isPublicPath(nextPath)) {
      html.classList.add('from-public-route');
    }
    if (!window.location.hash) {
      window.scrollTo({ top: 0, behavior: 'instant' });
    }
    ensurePersistentFluxStage();
    restoreSidebarState();
    finishRouteFeedback();
    clearTimeout(publicExitTimer);
    publicExitTimer = setTimeout(function() {
      html.classList.remove('from-public-route');
    }, 340);
  }

  window.addEventListener('popstate', notifyRouteChange);
  ['pushState', 'replaceState'].forEach(function(method) {
    var original = history[method];
    if (typeof original === 'function') {
      history[method] = function() {
        var result = original.apply(this, arguments);
        notifyRouteChange();
        return result;
      };
    }
  });
})();
