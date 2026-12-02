/* ============================================================
   McCollam Marine — motion layer (reliable, degrades safe)
   ============================================================ */
(function () {
  'use strict';
  var root = document.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var io = ('IntersectionObserver' in window);

  /* ---- scroll reveals (only enabled when we can observe; safety net reveals all) ---- */
  var reveals = [].slice.call(document.querySelectorAll('.reveal'));
  function revealAll(){ reveals.forEach(function(e){ e.classList.add('in'); }); }
  if (!reduce && io && reveals.length) {
    root.classList.add('r'); // CSS now hides .reveal until .in
    var rObs = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('in'); rObs.unobserve(e.target); }
      });
    }, { threshold: 0.14, rootMargin: '0px 0px -8% 0px' });
    reveals.forEach(function (el) { rObs.observe(el); });
    // belt-and-braces: never let content stay hidden
    setTimeout(revealAll, 2600);
    window.addEventListener('load', function(){ setTimeout(revealAll, 1400); });
  }

  /* ---- header state ---- */
  var header = document.querySelector('.site-header');
  function onScroll(){ if (header) header.classList.toggle('scrolled', window.scrollY > 40); }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* ---- mobile nav ---- */
  var burger = document.querySelector('.burger');
  var mnav = document.querySelector('.mobile-nav');
  var scrim = document.querySelector('.scrim');
  function closeNav(){ if(!burger) return; burger.classList.remove('open'); mnav.classList.remove('open'); scrim.classList.remove('open'); document.body.style.overflow=''; }
  if (burger) {
    burger.addEventListener('click', function () {
      var open = burger.classList.toggle('open');
      mnav.classList.toggle('open', open); scrim.classList.toggle('open', open);
      document.body.style.overflow = open ? 'hidden' : '';
    });
    scrim.addEventListener('click', closeNav);
    mnav.querySelectorAll('a').forEach(function (a) { a.addEventListener('click', closeNav); });
  }

  /* ---- count-up stats ---- */
  function animateCount(el){
    var target = parseFloat(el.getAttribute('data-count'));
    var suffix = el.getAttribute('data-suffix') || '';
    if (reduce || isNaN(target)) { el.textContent = (isNaN(target)?el.textContent:target) + suffix; return; }
    var start=null, dur=1500;
    function step(ts){ if(!start)start=ts; var p=Math.min((ts-start)/dur,1);
      el.textContent = Math.round(target*(1-Math.pow(1-p,3))) + suffix;
      if(p<1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }
  var counters = [].slice.call(document.querySelectorAll('[data-count]'));
  if (io && counters.length) {
    var cObs = new IntersectionObserver(function(entries){
      entries.forEach(function(e){ if(e.isIntersecting){ animateCount(e.target); cObs.unobserve(e.target);} });
    }, { threshold: 0.6 });
    counters.forEach(function(el){ cObs.observe(el); });
  }

  /* ---- parallax (hero + any [data-par]); transform-only, never hides content ---- */
  var paraEls = [].slice.call(document.querySelectorAll('.hero-media, [data-par]'));
  if (!reduce && paraEls.length) {
    var ticking = false;
    function para(){
      var vh = window.innerHeight;
      paraEls.forEach(function(el){
        var speed = parseFloat(el.getAttribute('data-par')) || 0.16;
        var r = el.getBoundingClientRect();
        var mid = r.top + r.height/2;
        var off = (mid - vh/2) / vh;            // -1..1 ish
        el.style.transform = 'translate3d(0,' + (off * speed * -100) + 'px,0)';
      });
      ticking = false;
    }
    window.addEventListener('scroll', function(){ if(!ticking){ ticking=true; requestAnimationFrame(para);} }, { passive:true });
    window.addEventListener('resize', para, { passive:true });
    para();
  }


  /* ---- "Which service do I need?" helper ---- */
  var helper = document.querySelector('[data-helper]');
  if (helper) {
    var steps = helper.querySelectorAll('.hstep');
    var results = helper.querySelectorAll('.hres');
    var prog = helper.querySelector('.hprog');
    var back = helper.querySelector('.hback');
    var vessel = '', stage = 1;
    function show(n, key) {
      stage = n;
      steps.forEach(function (s) { s.hidden = (String(n) !== s.getAttribute('data-step')); });
      results.forEach(function (r) { r.hidden = !(n === 3 && r.getAttribute('data-res') === key); });
      prog.textContent = n === 3 ? 'Our suggestion' : 'Step ' + n + ' of 2';
      back.hidden = (n === 1);
      back.textContent = n === 3 ? '← Start again' : '← Back';
    }
    helper.addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b) return;
      if (b === back) { show(stage === 3 ? 1 : stage - 1); return; }
      if (b.hasAttribute('data-v')) { vessel = b.getAttribute('data-v'); show(2); return; }
      if (b.hasAttribute('data-n')) {
        var need = b.getAttribute('data-n'), fishing = vessel === 'Fishing vessel';
        var key = { buy: 'pre', ins: 'ins', dmg: 'dmg', build: 'design', op: fishing ? 'fish' : 'code', ton: fishing ? 'fish' : 'ton' }[need];
        show(3, key);
        var r = helper.querySelector('.hres[data-res="' + key + '"]');
        var service = r.getAttribute('data-service');
        var body = 'Vessel type: ' + vessel + '\nI need to: ' + b.textContent.trim() + '\nSuggested service: ' + service +
          '\n\nVessel name / length:\nLocation:\nTimescale:\n\nDetails:\n';
        r.querySelector('.hmail').href = 'mailto:info@mccollammarine.com?subject=' +
          encodeURIComponent('Enquiry: ' + service + ' — ' + vessel) + '&body=' + encodeURIComponent(body);
        helper.scrollIntoView({ block: 'nearest', behavior: reduce ? 'auto' : 'smooth' });
      }
    });
  }


  /* ---- gallery filter ---- */
  var gf = document.querySelector('.gfilter');
  if (gf) {
    gf.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      gf.querySelectorAll('button').forEach(function (x) { x.classList.toggle('on', x === b); });
      var f = b.getAttribute('data-f');
      document.querySelectorAll('.gal-full .gcell').forEach(function (c) { c.hidden = !(f === 'all' || c.getAttribute('data-cat') === f); });
    });
  }

  /* ---- lightbox ---- */
  var lbHost = document.querySelector('[data-lightbox]');
  if (lbHost) {
    var lb = document.createElement('div');
    lb.className = 'lb'; lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-modal', 'true'); lb.setAttribute('aria-label', 'Photo viewer'); lb.hidden = true;
    lb.innerHTML = '<button type="button" class="lb-x" aria-label="Close">×</button><button type="button" class="lb-n lb-prev" aria-label="Previous photo">‹</button><figure><img alt=""><figcaption></figcaption></figure><button type="button" class="lb-n lb-next" aria-label="Next photo">›</button>';
    document.body.appendChild(lb);
    var lbImg = lb.querySelector('img'), lbCap = lb.querySelector('figcaption'), cur = 0, last = null;
    function cells() { return [].slice.call(lbHost.querySelectorAll('.gcell:not([hidden])')); }
    function lbShow(i) {
      var list = cells(); if (!list.length) return;
      cur = (i + list.length) % list.length;
      var im = list[cur].querySelector('img');
      lbImg.src = im.getAttribute('data-full') || im.getAttribute('src'); lbImg.alt = im.alt;
      lbCap.textContent = im.alt + '  ·  ' + (cur + 1) + ' / ' + list.length;
    }
    function lbOpen(i) { last = document.activeElement; lbShow(i); lb.hidden = false; document.body.style.overflow = 'hidden'; lb.querySelector('.lb-x').focus(); }
    function lbClose() { lb.hidden = true; document.body.style.overflow = ''; if (last) last.focus(); }
    lbHost.addEventListener('click', function (e) { var c = e.target.closest('.gcell'); if (c) lbOpen(cells().indexOf(c)); });
    lb.addEventListener('click', function (e) {
      if (e.target.closest('.lb-prev')) lbShow(cur - 1);
      else if (e.target.closest('.lb-next')) lbShow(cur + 1);
      else if (e.target.closest('.lb-x') || e.target === lb) lbClose();
    });
    document.addEventListener('keydown', function (e) {
      if (lb.hidden) return;
      if (e.key === 'Escape') lbClose(); else if (e.key === 'ArrowLeft') lbShow(cur - 1); else if (e.key === 'ArrowRight') lbShow(cur + 1);
    });
    var tx = null;
    lb.addEventListener('touchstart', function (e) { tx = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener('touchend', function (e) { if (tx === null) return; var dx = e.changedTouches[0].clientX - tx; tx = null; if (Math.abs(dx) > 45) lbShow(cur + (dx < 0 ? 1 : -1)); }, { passive: true });
  }

  /* ---- footer year ---- */
  var y = document.querySelector('[data-year]'); if (y) y.textContent = new Date().getFullYear();
})();
