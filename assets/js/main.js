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

  /* ---- footer year ---- */
  var y = document.querySelector('[data-year]'); if (y) y.textContent = new Date().getFullYear();
})();
