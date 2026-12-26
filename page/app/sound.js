// The engine heard from inside. Every voice is driven by a computed trace and slows with the time lever.
export class Sound {
  constructor() { this.on = false; }
  async start() {
    const A = this.A = new (window.AudioContext || window.webkitAudioContext)(); await A.resume?.();
    const n = A.sampleRate * 2, b = A.createBuffer(1, n, A.sampleRate), d = b.getChannelData(0); let l = 0; for (let i = 0; i < n; i++) { l = l * .97 + (Math.random() * 2 - 1) * .03; d[i] = l * 6 + (Math.random() * 2 - 1) * .15; }
    this.noise = b; const out = this.out = A.createGain(); out.gain.value = 0; const cmp = A.createDynamicsCompressor(); out.connect(cmp); const hp = A.createBiquadFilter(); hp.type = 'highpass'; hp.frequency.value = 30; cmp.connect(hp); hp.connect(A.destination);
    // small speakers cannot make 24 beats a second of 30 Hz; steel does it for them, by ringing in overtones
    const ws = this.steel = A.createWaveShaper(), cv = new Float32Array(1025); for (let i = 0; i < 1025; i++) { const x = i / 512 - 1; cv[i] = Math.tanh(3.2 * x + .9 * x * x); } ws.curve = cv; const sg = A.createGain(); sg.gain.value = .5; ws.connect(sg); sg.connect(out);
    const voice = (type, f, q) => { const s = A.createBufferSource(); s.buffer = b; s.loop = true; const F = A.createBiquadFilter(); F.type = type; F.frequency.value = f; F.Q.value = q; const g = A.createGain(); g.gain.value = 0; s.connect(F); F.connect(g); g.connect(out); s.start(); return { F, g, s }; };
    this.hull = voice('lowpass', 70, 1); this.swoosh = voice('bandpass', 420, .8); this.gas = voice('bandpass', 900, .6); this.blow = voice('highpass', 2600, .7); this.rain = voice('highpass', 4200, .5);
    this.tc = A.createOscillator(); this.tc.type = 'sine'; this.tcg = A.createGain(); this.tcg.gain.value = 0; this.tc.connect(this.tcg); this.tcg.connect(out); this.tc.start();
    this.on = true; out.gain.setTargetAtTime(.8, A.currentTime, .4);
  }
  mute(m) { if (this.A) this.out.gain.setTargetAtTime(m ? 0 : .8, this.A.currentTime, .15); this.on = !m; }
  // pictures come every 17 ms, firings every 42: each is sounded at its own moment between two pictures, all of them the same 30 ms late
  beat() { if (!this.on) return; const n = performance.now() / 1000, o = this.A.currentTime - n; this.off = this.off == null || Math.abs(o - this.off) > .1 ? o : this.off + (o - this.off) * .02; this.was = this.now ?? n; this.now = n; }
  moment(f) { return this.on ? Math.max(this.A.currentTime, this.off + this.was + (this.now - this.was) * f + .03) : 0; }
  thump(level, rate, bright, when) { // one firing, as felt through steel
    if (!this.on) return; const A = this.A, t = when || A.currentTime, o = A.createOscillator(), g = A.createGain(); const k = Math.max(.12, rate);
    o.frequency.setValueAtTime(92 * k + 18, t); o.frequency.exponentialRampToValueAtTime(26, t + .16 / k); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(level, t + .012 / k); g.gain.exponentialRampToValueAtTime(.0008, t + .34 / k);
    o.connect(g); g.connect(this.steel); o.start(t); o.stop(t + .4 / k);
    const s2 = A.createBufferSource(), f2 = A.createBiquadFilter(), h2 = A.createGain(); s2.buffer = this.noise; s2.playbackRate.value = .4 + k * .6; f2.type = 'bandpass'; f2.frequency.value = 90 + 230 * k; f2.Q.value = 1.6; h2.gain.setValueAtTime(level * 1.5, t); h2.gain.exponentialRampToValueAtTime(.0008, t + .13 / k); s2.connect(f2); f2.connect(h2); h2.connect(this.steel); s2.start(t, Math.random()); s2.stop(t + .16 / k);
    if (bright > .02) { const s = A.createBufferSource(); s.buffer = this.noise; s.playbackRate.value = .5 + k * .5; const f = A.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 1400; f.Q.value = 3; const h = A.createGain(); h.gain.setValueAtTime(bright, t); h.gain.exponentialRampToValueAtTime(.0008, t + .07 / k); s.connect(f); f.connect(h); h.connect(this.out); s.start(t, Math.random()); s.stop(t + .1 / k); }
  }
  knock(level) { // a slack main bearing: dull and heavy, no ring to it
    if (!this.on || level < .02) return; const A = this.A, t = A.currentTime, o = A.createOscillator(), g = A.createGain(); o.type = 'triangle'; o.frequency.setValueAtTime(132, t); o.frequency.exponentialRampToValueAtTime(58, t + .09); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(level, t + .004); g.gain.exponentialRampToValueAtTime(.0008, t + .17); o.connect(g); g.connect(this.steel); o.start(t); o.stop(t + .2);
    const s = A.createBufferSource(), f = A.createBiquadFilter(), h = A.createGain(); s.buffer = this.noise; f.type = 'lowpass'; f.frequency.value = 420; h.gain.setValueAtTime(level * 1.8, t); h.gain.exponentialRampToValueAtTime(.0008, t + .06); s.connect(f); f.connect(h); h.connect(this.out); s.start(t, Math.random()); s.stop(t + .08);
  }
  boom() { this.thump(1.6, .35, .9); }
  frame({ speed, gas, blow, rate, tcHz, inside, leak }) {
    if (!this.on) return; const t = this.A.currentTime, S = (p, v) => p.setTargetAtTime(v, t, .03), r = Math.max(.04, Math.min(1, rate ** .35));
    S(this.swoosh.g.gain, Math.min(.25, speed * .018) * inside); S(this.swoosh.F.frequency, 160 + speed * 45); S(this.gas.g.gain, gas); S(this.gas.F.frequency, 200 + 1100 * r); S(this.hull.g.gain, .28 * Math.min(1, rate * 4 + .1));
    S(this.blow.g.gain, blow * .5 + leak * .5); S(this.blow.F.frequency, 500 + 2300 * r); S(this.rain.g.gain, .05 * inside * r); S(this.tc.frequency, Math.max(20, tcHz * r)); S(this.tcg.gain, .012 * (1 - .7 * inside) * r);
  }
}
