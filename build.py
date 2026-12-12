#!/usr/bin/env python3
"""Turn the canvas design pages (design-source/*.dc.html) into the real website (site/).

Each site page holds the phone layout and the desktop layout; CSS shows one or the
other at 760px. Run:  python3 build.py
"""
import re, pathlib

ROOT = pathlib.Path(__file__).parent
SRC, OUT = ROOT / 'design-source', ROOT / 'site'
SITE_URL = 'https://deppes365.github.io/othman-cafe/'

BLOBS = {
    '6f9849e014749b0fe6a6bb7bf7477547': 'img/coffee-roaster.webp',
    'ce51f82e4941be9a287f24aa1e72fb02': 'img/storefront.webp',
    'e1bea0afd1e4766ab8813ad613c69f57': 'img/latte-art.webp',
    '0b50802f37dc7b0cbe1e757431b9e8de': 'img/tea-bar.webp',
    '0549df0c34c1bc10aa10e8999c6d0dd4': 'img/gelato-bar.webp',
    'af22cf86e667b2180b6becbc265daf3a': 'img/grill-plate.webp',
    'd4defa6d7637bb759dfd15ecccc45b02': 'img/craft-coffee.webp',
    '5dd3e31868ead44ebfaffeef8e88927d': 'img/tea-and-juice.webp',
    '860a23f4dc5b8ccb0af14c1c3b8792ec': 'img/dining-room.webp',
    '4d6d902942f2c6b7ad13127fcbd5f67b': 'img/pastry-case.webp',
    'f92592112067a4cb68df9b38d617b93c': 'img/dessert.webp',
    '78cce20dcb279d4a12bdee56506081c1': 'img/fresh-juice.webp',
    'edd5600fadab7b73c9af532153cb61d1': 'img/turkish-coffee.webp',
    '17a06d0d08f34f748499f19e7d5b8bbe': 'img/humidor.webp',
    'b8c81981ad4882bd439b935f72a416bd': 'img/cigar-coffee-pairing.webp',
    'cb69b3e1cacd332df88c12ab747cc3ba': 'img/leather-seating.webp',
    'd7d162a3a250249fe07515be9ff0bffa': 'img/cigar-cutting.webp',
    '40fe6c51b3ad6bc1166a88628a70b643': 'img/evening-lounge.webp',
    '2a78e279b3db5aa7038e7b1d976042ff': 'video/omni-hero.mp4',
    'cf9966086d0f608b69c9f1524244a2b7': 'video/omni-hero-poster.jpg',
}
LINKS = {'Main.dc.html': 'index.html', 'MobileOthman.dc.html': 'index.html',
         'Omni.dc.html': 'omni.html', 'MobileOmni.dc.html': 'omni.html'}

PAGES = [
    dict(out='index.html', mobile='MobileOthman.dc.html', desktop='Main.dc.html',
         var='accent', val='#4f6b2c', bg='#f6f0e3',
         title='Othman Cafe & Grill | Coffee, Grill & Gelato in Richmond, VA',
         desc='Fresh-roasted coffee, Turkish tea, off-the-grill plates, gelato and sweets at 8004 Midlothian Turnpike, Richmond, VA. Opening soon.',
         image='assets/img/storefront.webp'),
    dict(out='omni.html', mobile='MobileOmni.dc.html', desktop='Omni.dc.html',
         var='brass', val='#c29a5b', bg='#0e0d0b',
         title='Omni Cigar Lounge | Inside Othman Cafe & Grill, Richmond, VA',
         desc='A calm cigar lounge with a walk-in humidor, leather seating and coffee pairings, inside Othman Cafe & Grill on Midlothian Turnpike. 21+.',
         image='assets/img/leather-seating.webp'),
]

SHARED_CSS = '''
.v-m{display:none}
@media (max-width:759px){.v-d{display:none}.v-m{display:block}}
html{scroll-behavior:smooth}
.v-m [id]{scroll-margin-top:120px}
'''

SCRIPT = r'''
(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var visible = function (el) { return !!(el && el.getClientRects().length); };

  // Phone menu
  // Phone menu: floats under the header wherever you are, over a dark blurred backdrop,
  // and the page can't scroll while it's open.
  document.querySelectorAll('[data-menu-toggle]').forEach(function (btn) {
    var root = btn.closest('.v-m'), menu = root.querySelector('[data-menu]');
    var header = btn.closest('header'), panel = menu.querySelector('[data-menu-panel]');
    var backdrop = menu.querySelector('[data-menu-backdrop]'), H = document.documentElement;
    var set = function (open) {
      if (open) {
        var top = Math.max(0, Math.round(header.getBoundingClientRect().bottom));
        panel.style.top = top + 'px';
        panel.style.maxHeight = 'calc(100vh - ' + top + 'px)';
      }
      menu.hidden = !open;
      btn.setAttribute('aria-expanded', String(open));
      btn.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
      H.style.overflow = open ? 'hidden' : '';
    };
    btn.addEventListener('click', function () { set(menu.hidden); });
    backdrop.addEventListener('click', function () { set(false); });
    backdrop.addEventListener('touchmove', function (e) { e.preventDefault(); }, { passive: false });
    panel.querySelectorAll('a').forEach(function (a) { a.addEventListener('click', function () { set(false); }); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !menu.hidden) { set(false); btn.focus(); } });
    window.addEventListener('resize', function () { if (!menu.hidden && !root.getClientRects().length) set(false); });
  });

  // Load the hero video only in the layout that is showing
  var loadVideo = function () {
    document.querySelectorAll('video[data-src]').forEach(function (v) {
      if (visible(v) && !v.src) { v.src = v.getAttribute('data-src'); if (!reduce) v.play && v.play().catch(function () {}); }
    });
  };
  loadVideo();
  window.addEventListener('resize', loadVideo);

  // Keep the hero video playing whenever it is on screen; pause it once scrolled away
  if ('IntersectionObserver' in window) {
    var vio = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        var v = e.target.querySelector('video');
        if (!v || !v.src || reduce) return;
        if (e.isIntersecting) v.play().catch(function () {}); else v.pause();
      });
    });
    document.querySelectorAll('[data-px="hero"]').forEach(function (h) { vio.observe(h); });
  }

  // Hero parallax
  var cssPx = window.CSS && CSS.supports && CSS.supports('animation-timeline: scroll()');
  if (!reduce && !cssPx) {
    var raf = 0;
    var tick = function () {
      raf = 0;
      document.querySelectorAll('[data-px="hero"]').forEach(function (hero) {
        if (!visible(hero)) return;
        var s = Math.max(0, -hero.getBoundingClientRect().top), h = hero.offsetHeight || 1;
        var v = hero.querySelector('[data-px="video"]'), c = hero.querySelector('[data-px="copy"]');
        if (v) v.style.transform = 'translate3d(0,' + (s * 0.45).toFixed(1) + 'px,0) scale(1.06)';
        if (c) { c.style.transform = 'translate3d(0,' + (s * -0.12).toFixed(1) + 'px,0)'; c.style.opacity = String(Math.max(0, 1 - s / (h * 0.85))); }
      });
    };
    var onScroll = function () { if (!raf) raf = requestAnimationFrame(tick); };
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll, { passive: true });
    tick();
  }

  // Opening-date signup: send to FormSubmit, which emails each signup to the cafe
  document.querySelectorAll('form[data-signup]').forEach(function (form) {
    var status = form.querySelector('[data-signup-status]');
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var btn = form.querySelector('button[type="submit"]');
      var data = {}; new FormData(form).forEach(function (v, k) { data[k] = v; });
      if (data._honey) return;
      btn.disabled = true; status.textContent = 'Sending…';
      fetch(form.action.replace('formsubmit.co/', 'formsubmit.co/ajax/'), {
        method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' }, body: JSON.stringify(data)
      }).then(function (r) { return r.json().then(function (j) { if (!r.ok || String(j.success) !== 'true') throw new Error(j.message || 'failed'); }); })
        .then(function () { form.reset(); status.textContent = "Thanks! We'll email you the opening date."; })
        .catch(function () { status.textContent = 'Something went wrong. Please try again, or email othmancaferva@gmail.com.'; })
        .then(function () { btn.disabled = false; });
    });
  });

  // Calm reveal on scroll
  if (!('IntersectionObserver' in window)) return;
  var marks = [];
  var add = function (el, d) { if (el && !el.classList.contains('rv')) { el.classList.add('rv'); el.style.transitionDelay = (d || 0) + 'ms'; marks.push(el); } };
  document.querySelectorAll('h1').forEach(function (h) {
    add(h.previousElementSibling, 0); add(h, 90);
    var el = h.nextElementSibling, i = 2;
    while (el) { add(el, i * 90); el = el.nextElementSibling; i++; }
  });
  document.querySelectorAll('section h2').forEach(function (h) { add(h.previousElementSibling, 0); add(h, 90); add(h.nextElementSibling, 180); });
  document.querySelectorAll('article, figure, ol > li, section img, section dl, section form, section a[href*="maps/place"]').forEach(function (el) {
    var box = el.parentNode.closest && el.parentNode.closest('article, figure');
    if (box) return;
    add(el, Math.min(Array.prototype.indexOf.call(el.parentNode.children, el), 5) * 110);
  });
  document.documentElement.classList.add('anim-on');
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.12 });
  marks.forEach(function (el) { io.observe(el); });
})();
'''


def parts(name):
    s = (SRC / name).read_text()
    helmet = re.search(r'<helmet>(.*?)</helmet>', s, re.S).group(1)
    body = re.search(r'</helmet>\s*(.*?)</x-dc>', s, re.S).group(1)
    css = re.search(r'<style>(.*?)</style>', helmet, re.S).group(1)
    fonts = re.findall(r'<link href="https://fonts[^>]*>', helmet)
    return body, css, fonts


def convert(body, var, val, mobile):
    b = body.replace('{{%s}}' % var, val)
    for attr in ('autoPlay', 'muted', 'loop', 'playsInline'):
        b = b.replace('%s="{{ true }}"' % attr, attr.lower())
    for ref in ('hero', 'video', 'copy'):
        b = b.replace('ref="{{ %sRef }}" ' % ref, '')
    b = re.sub(r'/_blob/([a-f0-9]{32})', lambda m: 'assets/' + BLOBS[m.group(1)], b)
    b = b.replace('<video ', '<video preload="none" ').replace('<video preload="none" data-px="video" src=', '<video preload="none" data-px="video" data-src=')
    for k, v in LINKS.items():
        b = b.replace('href="%s"' % k, 'href="%s"' % v)
    if mobile:
        b = b.replace('onClick="{{toggleMenu}}" aria-label="Open menu" aria-expanded="{{menuOpen}}"',
                      'data-menu-toggle aria-label="Open menu" aria-expanded="false"')
        b = re.sub(r'<sc-if value="\{\{menuOpen\}\}"[^>]*>', '<div data-menu hidden>', b).replace('</sc-if>', '</div>')
        b = b.replace(' onClick="{{toggleMenu}}"', '')
        b = b.replace('width: 390px;', 'width: 100%;', 1)
        b = re.sub(r' id="([\w-]+)"', r' id="m-\1"', b)
        b = re.sub(r'href="#([\w-]+)"', r'href="#m-\1"', b)
    b = re.sub(r'<form data-signup.*?</form>', lambda m: m.group(0).replace('type="button"', 'type="submit"'), b, flags=re.S)
    if '{{' in b or '<sc-' in b:
        raise SystemExit('Unconverted template left: ' + re.search(r'.{40}(\{\{|<sc-).{40}', b, re.S).group(0))
    return b


def esc(t):
    return t.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')


for p in PAGES:
    mb, mcss, fonts = parts(p['mobile'])
    db, dcss, _ = parts(p['desktop'])
    css = dcss + '\n' + '\n'.join(l for l in mcss.splitlines() if l not in dcss) + SHARED_CSS
    html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(p['title'])}</title>
<meta name="description" content="{esc(p['desc'])}">
<meta name="theme-color" content="{p['bg']}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(p['title'])}">
<meta property="og:description" content="{esc(p['desc'])}">
<meta property="og:image" content="{SITE_URL}{p['image']}">
<meta property="og:url" content="{SITE_URL}{'' if p['out'] == 'index.html' else p['out']}">
<link rel="canonical" href="{SITE_URL}{'' if p['out'] == 'index.html' else p['out']}">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{chr(10).join(fonts)}
<style>{css}</style>
</head>
<body>
<div class="v-m">
{convert(mb, p['var'], p['val'], True)}
</div>
<div class="v-d">
{convert(db, p['var'], p['val'], False)}
</div>
<script>{SCRIPT}</script>
</body>
</html>
'''
    (OUT / p['out']).write_text(html)
    print('wrote', p['out'], len(html) // 1024, 'KB')

(OUT / 'assets' / 'favicon.svg').write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="30" fill="#4f6b2c"/>'
    '<circle cx="32" cy="32" r="25" fill="none" stroke="#e2c07e" stroke-width="2"/>'
    '<text x="32" y="43" text-anchor="middle" font-family="Georgia,serif" font-size="30" font-style="italic" fill="#f6f0e3">O</text></svg>')
missing = [v for v in BLOBS.values() if not (OUT / 'assets' / v).exists()]
print('missing assets:', missing or 'none')
