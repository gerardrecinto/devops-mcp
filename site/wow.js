(function () {
  'use strict';
  var A = window.anime; if (!A) return;
  var animate = A.animate, stagger = A.stagger;
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var stats = document.querySelector('.hero .stats'); if (!stats) return;
  var SCN = [
    { q: 'Why is checkout failing in prod?', tools: ['k8s_get_failing_pods', 'k8s_get_events', 'gh_list_failed_runs', 'aws_get_cloudwatch_logs'], a: 'checkout-api is in CrashLoopBackOff since the latest deploy, and the build for that commit failed one test job. The previous image is the safe version to roll back to. I only read state. Nothing was changed.' },
    { q: 'What changed before the alert fired?', tools: ['incident_timeline', 'gh_get_workflow_run', 'jenkins_list_failing_jobs'], a: 'A deploy and a config change landed within minutes of each other, in that order, and the alert came after both. Here is the timeline, oldest first.' },
  ];
  var sleep = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };
  var box = document.createElement('div'); box.className = 'dm-chat';
  box.innerHTML = '<div class="dm-top"><span>assistant + devops-mcp</span><span>read-only</span></div><div class="dm-body" id="dmBody" aria-label="Example conversation"></div><div class="dm-note">Example conversation. The tool names are real devops-mcp tools. The answers are illustrative, not from a live system.</div>';
  stats.parentNode.insertBefore(box, stats.nextSibling);
  var body = box.querySelector('#dmBody');
  function type(el, text, ms) {
    return new Promise(function (res) {
      if (reduce) { el.textContent = text; return res(); }
      var o = { n: 0 };
      animate(o, { n: text.length, duration: Math.max(300, text.length * ms), ease: 'linear', onUpdate: function () { el.textContent = text.slice(0, Math.round(o.n)); }, onComplete: res });
    });
  }
  async function loop() {
    var i = 0;
    for (;;) {
      var s = SCN[i++ % SCN.length]; body.innerHTML = '';
      var q = document.createElement('div'); q.className = 'dm-q'; body.appendChild(q); await type(q, s.q, 35); await sleep(reduce ? 0 : 400);
      var tl = document.createElement('div'); tl.className = 'dm-tools'; body.appendChild(tl);
      var chips = s.tools.map(function (t) { var c = document.createElement('span'); c.className = 'dm-chip'; c.innerHTML = '<i></i>' + t + ' <em>read-only</em>'; tl.appendChild(c); return c; });
      var a = document.createElement('div'); a.className = 'dm-a'; a.innerHTML = '<span class="dm-dots"><b></b><b></b><b></b></span>'; body.appendChild(a);
      if (reduce) chips.forEach(function (c) { c.style.opacity = 1; c.className += ' done'; });
      else {
        animate(chips, { opacity: [0, 1], translateY: [8, 0], scale: [0.85, 1], duration: 450, delay: stagger(160), ease: 'outBack' });
        animate(a.querySelectorAll('b'), { translateY: [0, -5, 0], duration: 700, delay: stagger(120), loop: true, ease: 'inOutSine' });
        for (var k = 0; k < chips.length; k++) { await sleep(520 + k * 170); chips[k].className += ' done'; animate(chips[k], { scale: [1, 1.08, 1], duration: 300 }); }
      }
      await sleep(reduce ? 0 : 400); a.textContent = ''; await type(a, s.a, 16);
      if (reduce && i >= 1) return;
      await sleep(3600);
    }
  }
  loop();
  if (reduce) return;
  var sp = A.splitText('.hero h1', { words: true });
  animate(sp.words, { opacity: [0, 1], translateY: [28, 0], filter: ['blur(8px)', 'blur(0px)'], duration: 900, delay: stagger(70), ease: 'outExpo' });
  animate(box, { opacity: [0, 1], translateY: [30, 0], duration: 1000, delay: 700, ease: 'outExpo' });
  var grid = document.getElementById('grid');
  if (grid) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting && grid.children.length > 2) { io.disconnect(); animate(Array.prototype.slice.call(grid.children, 0, 40), { opacity: [0, 1], translateY: [18, 0], duration: 600, delay: stagger(25), ease: 'outExpo' }); } }); }, { threshold: 0.05 });
    new MutationObserver(function (m, ob) { if (grid.children.length > 2) { ob.disconnect(); io.observe(grid); } }).observe(grid, { childList: true });
  }
})();
