(() => {
  const host = document.querySelector('.orbit');
  const canvas = host.querySelector('canvas');
  const ctx = canvas.getContext('2d');
  const pause = document.getElementById('pause');
  if (!ctx) { pause.hidden = true; return; }
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const tau = Math.PI * 2;
  let frame, visible = false, x = 0, y = 0, tx = 0, ty = 0;

  // Bake the projected field once per resolution; animate the camera on the compositor.
  function paint() {
    const size = Math.min(1400, Math.round(host.clientWidth * Math.min(2, devicePixelRatio)));
    if (!size || size === canvas.width) return;
    canvas.width = canvas.height = size;
    ctx.setTransform(size/640, 0, 0, size/640, size/2, size/2);
    let seed = 71;
    const random = () => (seed = seed * 16807 % 2147483647) / 2147483647;
    ctx.fillStyle = '#99fff0';
    for (let i=0; i<1500; i++) {
      const a = random()*tau, r = 100+random()*210;
      ctx.globalAlpha = random()*.55;
      ctx.fillRect(Math.cos(a)*r, Math.sin(a)*r, 1.2, 1.2);
    }
    ctx.globalAlpha = 1;
    ctx.lineWidth = .65;
    for (let i=0; i<120; i++) {
      const phase = i*tau/120;
      const radius = 174+42*Math.cos(phase);
      ctx.beginPath();
      for (let j=0; j<=260; j++) {
        const a = j*tau/260, wave = 3*a+phase;
        const r = radius+19*Math.sin(wave)+10*Math.sin(2*a-phase);
        const z = 55*Math.sin(phase)+34*Math.cos(wave);
        const k = 680/(680-z);
        const px = k*r*Math.cos(a), py = k*(r*Math.sin(a)*.91+z*.39);
        ctx.lineTo(px,py);
        if (random() < .16) {
          const dot = random()**4*1.9+.45;
          ctx.fillStyle = z > 0 ? '#bdfff4bb' : '#29ddb88c';
          ctx.fillRect(px,py,dot,dot);
        }
      }
      ctx.strokeStyle = i%12 === 0 ? '#b0ffefd9' : i<60 ? '#46ffdb68' : '#16c9c43d';
      ctx.stroke();
    }
    for (let i=0; i<4; i++) {
      ctx.beginPath();
      ctx.ellipse(0,0, 265+i*12, i===3 ? 118 : 246-i*24, -.62+i*.11, 0,tau);
      ctx.strokeStyle = i===3 ? '#87f7ddaa' : '#63dbcb55';
      ctx.stroke();
    }
    for (let i=0; i<72; i++) {
      ctx.rotate(tau/72);
      ctx.fillStyle = '#70ffeb99';
      ctx.fillRect(0,267,1,i%6===0 ? 10 : 3);
      if (i%13) continue;
      const glow = ctx.createRadialGradient(0,267,0,0,267,17);
      glow.addColorStop(0,'white');
      glow.addColorStop(.16,'#6effe8');
      glow.addColorStop(1,'#0cffd000');
      ctx.fillStyle = glow;
      ctx.fillRect(-17,250,34,34);
    }
  }
  let angle = 0, previous;
  function tick(time) {
    angle += previous === undefined ? 0 : (time - previous) * .003;
    previous = time;
    x += (tx-x)*.07;
    y += (ty-y)*.07;
    canvas.style.transform = `perspective(900px) rotateY(${x*14}deg) rotateX(${y*12}deg) rotate(${angle+scrollY*.035}deg)`;
    frame = requestAnimationFrame(tick);
  }
  function sync() {
    cancelAnimationFrame(frame);
    previous = undefined;
    if (motion.matches) canvas.style.transform = 'none';
    else if (visible && !document.hidden && pause.getAttribute('aria-pressed') !== 'true') frame = requestAnimationFrame(tick);
  }
  host.parentElement.addEventListener('pointermove', event => {
    tx = event.clientX / innerWidth - .5;
    ty = .5 - event.clientY / innerHeight;
  });
  host.parentElement.onpointerleave = () => { tx = ty = 0; };
  pause.onclick = () => {
    const paused = pause.getAttribute('aria-pressed') !== 'true';
    pause.setAttribute('aria-pressed', String(paused));
    pause.textContent = paused ? '▶' : 'Ⅱ';
    document.body.classList.toggle('paused', paused);
    sync();
  };
  new ResizeObserver(paint).observe(host);
  new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; sync(); }).observe(host);
  document.addEventListener('visibilitychange', sync);
  motion.addEventListener('change', sync);
  paint();
})();
