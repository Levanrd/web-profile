(() => {
  const pivot = document.querySelector('.pendulum');
  const button = pivot.querySelector('.badge');
  const rotor = button.querySelector('.id-rotor');
  const portrait = button.querySelector('.portrait');
  const gesture = document.querySelector('#gesture');
  const front = rotor.querySelector('.id-front');
  const back = rotor.querySelector('.id-back');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const mobile = matchMedia('(max-width: 800px)');
  const motion = () => window.gsap && !reduced.matches;
  const tilt = 4;
  const swing = {time:0};
  let reversed = false, drag, moved, blink, expression, visible = true;
  button.disabled = false;

  function react(type, duration) {
    if (!motion() || reversed || !visible) return;
    portrait.dataset.expression = type;
    clearTimeout(expression);
    expression = setTimeout(() => delete portrait.dataset.expression, duration);
  }

  function scheduleBlink() {
    clearTimeout(blink);
    if (visible && motion() && !reversed) {
      blink = setTimeout(() => {
        if (!portrait.dataset.expression && !drag) react('blink', 155);
        scheduleBlink();
      }, 3500 + Math.random() * 3100);
    }
  }
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      scheduleBlink();
    }).observe(button);
  }

  function setMode() {
    drag = null;
    delete portrait.dataset.expression;
    gesture.textContent = motion() ? 'Drag to swing · Tap to flip' : 'Tap to flip';
    window.gsap?.killTweensOf([swing, rotor]);
    if (window.gsap) {
      gsap.set(pivot, {rotation:motion() && !reversed ? tilt : 0});
      gsap.set(rotor, {rotationY:reversed ? 180 : 0});
    }
    rotor.style.removeProperty('--shine');
    scheduleBlink();
  }
  setMode();
  reduced.addEventListener('change', setMode);

  // A damped pendulum around the wire, preserving the release speed.
  function settle(angle, velocity = 0) {
    const rest = reversed ? 0 : tilt;
    const delta = angle - rest;
    const damp = 3.2, frequency = 10;
    const amplitude = (velocity + damp * delta) / frequency;
    const rotate = gsap.quickSetter(pivot, 'rotation', 'deg');
    gsap.fromTo(swing, {time:0}, {
      time:2.1, duration:2.1, ease:'none', overwrite:true,
      onUpdate() {
        const t = swing.time;
        rotate(rest + Math.exp(-damp*t) *
          (delta * Math.cos(frequency*t) + amplitude * Math.sin(frequency*t)));
      }, onComplete:() => rotate(rest)
    });
  }
  if (motion()) settle(mobile.matches ? -4 : -8);

  button.addEventListener('pointerdown', event => {
    if (event.button !== 0 || !event.isPrimary) return;
    moved = false;
    if (!motion()) return;
    gsap.killTweensOf(swing);
    const angle = Number(gsap.getProperty(pivot, 'rotation'));
    drag = {id:event.pointerId, start:event.clientX, initial:angle, angle, time:event.timeStamp, speed:0};
    button.setPointerCapture(event.pointerId);
  });

  button.addEventListener('pointermove', event => {
    if (!motion()) return;
    if (drag?.id === event.pointerId) {
      const dx = event.clientX - drag.start;
      if (!moved && Math.abs(dx) < 5) return;
      if (!moved) react('blink', 360);
      moved = true;
      const limit = mobile.matches ? 13 : 22;
      const angle = gsap.utils.clamp(-limit, limit, drag.initial - dx * 88 / pivot.offsetHeight);
      const speed = (angle - drag.angle) * 1000 / Math.max(8,event.timeStamp - drag.time);
      drag.speed = gsap.utils.clamp(-95,95, .5 * (drag.speed + speed));
      drag.time = event.timeStamp;
      drag.angle = angle;
      gsap.set(pivot, {rotation:angle});
    } else if (event.pointerType === 'mouse') {
      const rect = button.getBoundingClientRect();
      const shine = 100 * (1 - (event.clientX - rect.left) / rect.width);
      gsap.to(rotor, {'--shine':shine+'%',duration:.32,overwrite:'auto'});
    }
  });
  button.addEventListener('pointerenter', e => {
    if (e.pointerType === 'mouse') react('wink', 410);
  });
  button.addEventListener('pointerleave', () => {
    if (motion()) gsap.to(rotor, {'--shine':'100%',duration:.45,overwrite:'auto'});
  });
  button.addEventListener('lostpointercapture', event => {
    if (drag?.id !== event.pointerId) return;
    settle(drag.angle, event.timeStamp - drag.time < 80 ? drag.speed : 0);
    drag = null;
  });

  button.addEventListener('click', event => {
    if (event.detail && moved) return;
    reversed = !reversed;
    front.setAttribute('aria-hidden',String(reversed));
    back.setAttribute('aria-hidden',String(!reversed));
    if (motion()) {
      gsap.to(rotor, {rotationY:reversed ? 180 : 0,duration:.72,ease:'power3.inOut',
        overwrite:'auto',onComplete:() => react('wink', 400)});
      settle(reversed ? 6 : 2);
    } else if (window.gsap) gsap.set(rotor, {rotationY:reversed ? 180 : 0});
    else rotor.style.transform = reversed ? 'rotateY(180deg)' : '';
    scheduleBlink();
  });
})();
