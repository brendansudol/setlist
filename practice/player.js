// Inlined by build.py so the practice sheet also plays directly from disk.
(() => {
  'use strict';
  const score = JSON.parse(document.getElementById('score-data').textContent);
  const unit = score.unit || 'Bar';
  const pattern = score.patterns && document.getElementById('pattern');
  const variations = score.variations && document.getElementById('variations');
  const baseBars = score.bars;
  const bars = Array.from(document.querySelectorAll('.bar'));
  const groups = bars.map(bar => bar.querySelectorAll('.step'));
  const words = score.hasLyrics ? bars.map(bar => Array.from(bar.querySelectorAll('[data-vocal-at]'))) : null;
  const cursors = bars.map(bar => bar.querySelector('.cursor'));
  const widths = cursors.map(cursor => Number(cursor.ownerSVGElement.dataset.width));
  const go = document.getElementById('go');
  const goText = document.getElementById('go-text');
  const tempo = document.getElementById('tempo');
  const tuning = document.getElementById('tuning');
  const tempoOut = document.getElementById('tempo-out');
  const clickBox = document.getElementById('click');
  const loop = document.getElementById('loop');
  const position = document.getElementById('position');
  const controls = document.querySelector('.controls');
  const restart = document.getElementById('restart');
  const countIn = document.getElementById('count-in');
  const selectBars = document.getElementById('select-bars');
  const selectionStatus = document.getElementById('selection-status');
  const settingsToggle = document.getElementById('settings-toggle');
  const clearLoop = document.getElementById('clear-loop');
  const rangeNameLabel = document.getElementById('range-name');
  const menus = Array.from(controls.querySelectorAll('details'));
  const practice = controls.closest('.practice');
  const settingsPath = score.settingsPath ? new URL(score.settingsPath, location.href).pathname : location.pathname;
  const storageKey = 'setlist.practice.v1:' + settingsPath.replace(/index\.html$/, '');
  const Audio = window.AudioContext || window.webkitAudioContext;

  const buffers = new Map();
  const ringing = new Map();
  let ctx, master, run, timer, frame, muteBuffer, playRequest;
  let selecting = false, endpoint = null, anchor = 0;
  let first = 0, last = bars.length - 1;
  let queue = [], activeBar = -1, activeStep = null, activeWord = null;

  // Steel-string voice from Woodshed's js/audio.js (b7265be).
  function fundamentalDecay(midi) {
    if (midi <= 50) return 2.6;
    if (midi <= 57) return 2.6 + ((midi - 50) / 7) * 8.4;
    return 11 + (midi - 57) * 0.15;
  }

  function stringBuffer(midi) {
    if (buffers.has(midi)) return buffers.get(midi);
    const sr = ctx.sampleRate, f0 = 440 * 2 ** ((midi - 69) / 12);
    // Include any sustain across barlines, even at the slowest slider setting.
    const seconds = (score.sustainBeats ?? 4) * 60 / Number(tempo.min) + 0.2;
    const sound = ctx.createBuffer(1, Math.ceil(sr * seconds), sr);
    const samples = sound.getChannelData(0);
    const pickPosition = 0.19 + 0.035 * Math.sin(midi * 1.9);
    const baseDecay = fundamentalDecay(midi);
    const top = Math.min(5200, sr * 0.45);
    const tilt = 1.55 - 0.45 * Math.min(1, Math.max(0, (midi - 50) / 14));
    for (let k = 1; k * f0 < top; k++) {
      const hz = k * f0 * Math.sqrt(1 + 0.00005 * k * k);
      const body = hz * hz / (hz * hz + 115 * 115) / Math.sqrt(1 + (hz / 4200) ** 4);
      const amp = Math.max(Math.abs(Math.sin(k * Math.PI * pickPosition)), 0.14) / k ** tilt * body;
      const decay = baseDecay + 24 * (hz - f0) / 1000;
      // The lower partials have a strong attack and a quieter, lingering component.
      const parts = k <= 12 ? [[0.72, 1, -0.00014], [0.28, 0.5, 0.00036]] : [[1, 1, 0]];
      for (const [share, speed, detune] of parts) {
        const r = 10 ** (-(decay * speed) / 20 / sr);
        const w = 2 * Math.PI * hz * (1 + detune) / sr;
        const length = Math.min(samples.length, Math.ceil(60 / (decay * speed) * sr));
        const c1 = 2 * r * Math.cos(w), c2 = r * r;
        let last = 0, previous = -amp * share * Math.sin(w) / r;
        for (let i = 0; i < length; i++) {
          const sample = c1 * last - c2 * previous;
          samples[i] += sample;
          previous = last;
          last = sample;
        }
      }
    }

    // A repeatable, twelve-millisecond pick transient.
    let seed = midi * 9301 + 49297, noise = 0, peak = 0;
    for (let i = 0; i < samples.length; i++) peak = Math.max(peak, Math.abs(samples[i]));
    const attack = Math.floor(sr * 0.012);
    for (let i = 0; i < attack; i++) {
      seed = (seed * 1103515245 + 12345) & 0x7fffffff;
      noise += 0.35 * (seed / 0x3fffffff - 1 - noise);
      samples[i] += noise * peak * 0.22 * (1 - i / attack) ** 2;
    }
    const windowLength = Math.floor(sr * 0.3);
    let energy = 0;
    for (let i = 0; i < windowLength; i++) energy += samples[i] ** 2;
    const level = 0.16 / Math.sqrt(energy / windowLength);
    const fade = Math.floor(sr * 0.2);
    for (let i = 0; i < samples.length; i++) {
      samples[i] *= level * Math.min(1, (samples.length - i) / fade);
    }
    buffers.set(midi, sound);
    return sound;
  }

  function damp(time, strings = ringing.keys()) {
    for (const string of strings) {
      const voice = ringing.get(string);
      if (!voice) continue;
      voice.gain.gain.setTargetAtTime(0, time, 0.004);
      voice.source.stop(time + 0.025);
      ringing.delete(string);
    }
  }

  function pluck(string, midi, event, time, duration) {
    const source = ctx.createBufferSource();
    const gain = ctx.createGain();
    const filter = ctx.createBiquadFilter();
    const soft = ['hammer', 'pull', 'slide'].includes(event.tech);
    const velocity = event.velocity ?? (event.ghosts?.includes(string) ? 0.35 : soft ? 0.55 : 0.85);
    source.buffer = stringBuffer(midi + run.transpose);
    filter.type = 'lowpass';
    filter.frequency.value = 1800 + velocity * 5200;
    gain.gain.value = velocity * 0.8 / (event.strum ? Math.sqrt(event.notes.length) : 1);
    if (soft) {
      gain.gain.setValueAtTime(0, time);
      gain.gain.linearRampToValueAtTime(velocity * 0.8, time + 0.006);
    }
    source.connect(filter).connect(gain).connect(master);
    let vibrato, depth;
    if (event.tech === 'slide' || event.tech === 'slide in') {
      // The approach mark before fret 10 gives direction only.
      source.detune.setValueAtTime(100 * (event.slideOffset ?? -2), time);
      source.detune.linearRampToValueAtTime(0, time + Math.min(0.10, duration * 0.45));
    } else if (event.slideBy?.[string]) {
      const end = time + duration;
      source.detune.setValueAtTime(0, end - Math.min(0.12, duration / 2));
      source.detune.linearRampToValueAtTime(100 * event.slideBy[string], end);
    } else if (event.tech === 'bend') {
      source.detune.setValueAtTime(0, time);
      source.detune.linearRampToValueAtTime(100, time + duration * 0.85);
    } else if (event.tech === 'vibrato') {
      vibrato = ctx.createOscillator();
      depth = ctx.createGain();
      vibrato.frequency.value = 5.5;
      depth.gain.value = 16;
      vibrato.connect(depth).connect(source.detune);
      vibrato.start(time);
    }
    source.onended = () => {
      if (vibrato) {
        vibrato.stop();
        vibrato.disconnect();
        depth.disconnect();
      }
      source.disconnect();
      filter.disconnect();
      gain.disconnect();
    };
    source.start(time, soft ? 0.012 : 0);
    ringing.set(string, { source, gain });
  }

  function tick(time, downbeat) {
    const osc = ctx.createOscillator(), gain = ctx.createGain();
    osc.frequency.value = downbeat ? 1568 : 1047;
    gain.gain.setValueAtTime(0.0001, time);
    gain.gain.exponentialRampToValueAtTime(downbeat ? 0.5 : 0.32, time + 0.002);
    gain.gain.exponentialRampToValueAtTime(0.0001, time + 0.06);
    osc.connect(gain).connect(master);
    osc.start(time);
    osc.stop(time + 0.08);
  }

  function mutedStroke(time) {
    if (!muteBuffer) {
      const rate = ctx.sampleRate;
      muteBuffer = ctx.createBuffer(1, Math.ceil(rate * 0.065), rate);
      const samples = muteBuffer.getChannelData(0);
      let seed = 813, noise = 0;
      for (let i = 0; i < samples.length; i++) {
        seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
        noise += 0.48 * (2 * seed / 4294967296 - 1 - noise);
        const t = i / rate;
        samples[i] = (0.65 * noise + 0.2 * Math.sin(2 * Math.PI * 160 * t))
          * Math.min(1, t / 0.001) * Math.exp(-100 * t);
      }
    }
    const source = ctx.createBufferSource();
    source.buffer = muteBuffer;
    source.connect(master);
    source.onended = () => source.disconnect();
    source.start(time);
  }

  // Wake at every beat and every written onset. Rests advance the same clock
  // as notes, including the full-bar rests and the two half rests in bar 59.
  function pump() {
    while (run && run.time < ctx.currentTime + 0.15) {
      const tempoRatio = score.tempos ? score.tempos[run.bar] / Number(tempo.defaultValue) : 1;
      const beatSeconds = 60 / (Number(tempo.value) * tempoRatio);
      const time = run.time;
      if (run.count < 4) {
        tick(time, run.count === 0);
        run.count++;
        run.time += beatSeconds;
        queue.push({ time, end: run.time, bar: -1, count: run.count });
        continue;
      }
      const steps = score.bars[run.bar], event = steps[run.step];
      const beatOffset = run.at % score.beat;
      const ticks = Math.min(event.at + event.dur - run.at, score.beat - beatOffset);
      if (run.at === event.at) {
        const entering = run.step === 0 && run.entry;
        const letRing = run.bar < score.ringBars && event.notes.length && !event.cut;
        const release = event.release ?? (letRing ? event.notes.map(([string]) => string) : undefined);
        damp(time, entering ? undefined : release);
        if (event.tech === 'mute') mutedStroke(time);
        const spread = event.strum ? 0.004 : 0;
        // Supply a tied note when a practice loop starts in the middle of its sustain.
        if (entering && run.index === 0 && event.ties) {
          for (const [string, midi] of event.ties) pluck(string, midi, event, time, beatSeconds);
        }
        for (const [i, [string, midi]] of event.notes.entries()) {
          pluck(string, midi, event, time + i * spread, event.dur * beatSeconds / score.beat);
        }
        if (event.tech === 'staccato') {
          // Release halfway through the note without changing the next onset.
          damp(time + event.dur * beatSeconds / score.beat / 2, event.notes.map(([string]) => string));
        }
      }
      // A chord guide can split a measure across several diagrams.
      if (clickBox.checked && beatOffset === 0) tick(time, run.at === 0 && event.downbeat !== false);
      const dx = (event.endX - event.x) / event.dur;
      const x = event.x + (run.at - event.at) * dx;
      run.time += ticks * beatSeconds / score.beat;
      queue.push({ time, end: run.time, bar: run.bar, step: run.step, at: run.at, ticks, x, endX: x + dx * ticks });
      run.at += ticks;
      if (run.at === event.at + event.dur) run.step++;
      if (run.step === steps.length) {
        run.step = run.at = 0;
        const previous = run.bar;
        run.index = (run.index + 1) % run.order.length;
        run.bar = run.order[run.index];
        run.entry = run.index === 0 || run.bar !== previous + 1;
      }
    }
  }

  function reveal(element, force = false) {
    const rect = element.getBoundingClientRect();
    const top = controls.offsetHeight + 20;
    if (force || rect.top < top || rect.bottom > window.innerHeight - 10) {
      window.scrollBy(0, rect.top - top);
    }
  }

  function draw() {
    const now = ctx.currentTime;
    while (queue.length && queue[0].end <= now) queue.shift();
    const q = queue[0];
    if (q && q.time <= now) {
      if (q.bar < 0) {
        position.textContent = 'Count-in · ' + q.count;
      } else {
        const bar = bars[q.bar], step = groups[q.bar][q.step];
        if (activeBar !== q.bar) {
          if (activeBar >= 0) bars[activeBar].classList.remove('now');
          activeBar = q.bar;
          bar.classList.add('now');
          position.textContent = positionLabel(q.bar);
          reveal(bar);
        }
        if (activeStep !== step) {
          if (activeStep) activeStep.classList.remove('on');
          activeStep = step;
          step.classList.add('on');
        }
        const progress = (now - q.time) / (q.end - q.time);
        const x = q.x + (q.endX - q.x) * progress;
        if (words) {
          const tick = q.at + q.ticks * progress;
          const word = words[q.bar].find(el =>
            +el.dataset.vocalAt <= tick && tick < +el.dataset.vocalEnd && !el.closest('[hidden]'));
          if (word !== activeWord) {
            activeWord?.classList.remove('singing');
            word?.classList.add('singing');
            activeWord = word;
          }
        }
        const cursor = cursors[q.bar];
        const percent = (100 * x / widths[q.bar]).toFixed(3) + '%';
        cursor.setAttribute('x1', percent);
        cursor.setAttribute('x2', percent);
      }
    }
    if (playRequest) frame = requestAnimationFrame(draw);
  }

  function setAudioSessionType(type) {
    try {
      if (navigator.audioSession) navigator.audioSession.type = type;
    } catch {
      // Audio session hints are optional. Web Audio can still play without one.
    }
  }

  function initialSession() {
    const order = loop.selectedIndex === 0 && score.order
      ? score.order : Array.from({ length: last - first + 1 }, (_, i) => first + i);
    return { order, index: 0, bar: order[0], entry: true, step: 0, at: 0, time: 0,
      count: countIn.checked ? 0 : 4, transpose: Number(tuning?.value || 0) };
  }

  function positionLabel(index) {
    return unit + ' ' + String(index + 1).padStart(2, '0') + ' / ' + bars.length;
  }

  function showTransport() {
    go.classList.toggle('playing', !!playRequest);
    goText.textContent = !Audio ? 'Audio unavailable' : playRequest ? 'Pause' : run ? 'Resume' : 'Play';
    if (!run) position.textContent = positionLabel(first);
  }

  async function play() {
    if (!Audio || playRequest) return;
    document.dispatchEvent(new Event('setlist:practice-play'));
    if (!run) run = initialSession();
    // A new click can pause, resume or replace a session while Web Audio wakes.
    const request = playRequest = {};
    showTransport();
    try {
      setAudioSessionType('playback');
      if (!ctx) ctx = new Audio();
      await ctx.resume();
      if (playRequest !== request) return;
      bars[first].classList.remove('at-start');
      reveal(bars[activeBar >= 0 ? activeBar : first]);
      if (!master) {
        master = ctx.createGain();
        master.gain.value = 0.5;
        master.connect(ctx.destination);
        const pitches = run.order.flatMap(i => score.bars[i].flatMap(event =>
          event.notes.concat(event.ties || []).map(([, midi]) => midi + run.transpose)));
        run.toWarm = [...new Set(pitches)].filter(midi => !buffers.has(midi));
        run.time = ctx.currentTime + 0.07;
      }
      pump();
      timer = setInterval(() => {
        pump();
        if (run.toWarm.length) stringBuffer(run.toWarm.shift());
      }, 25);
      draw();
    } catch {
      if (playRequest === request) {
        reset();
        goText.textContent = 'Retry audio';
      }
    }
  }

  function haltScheduler() {
    playRequest = null;
    clearInterval(timer);
    cancelAnimationFrame(frame);
  }

  async function pause() {
    if (!playRequest) return;
    haltScheduler();
    showTransport();
    const session = run;
    try {
      // Suspend the audio clock itself. Queued notes, ringing strings, count-in
      // clicks and the cursor all continue from the same instant on resume.
      await ctx.suspend();
      if (run === session && !playRequest) {
        draw();
        setAudioSessionType('auto');
      }
    } catch {
      if (run === session && !playRequest) reset();
    }
  }

  function reset() {
    haltScheduler();
    run = null;
    if (master) {
      const output = master;
      output.gain.setTargetAtTime(0, ctx.currentTime, 0.006);
      damp(ctx.currentTime);
      if (ctx.state === 'running') setTimeout(() => output.disconnect(), 80);
      else output.disconnect();
      master = null;
    }
    queue = [];
    if (activeBar >= 0) bars[activeBar].classList.remove('now');
    if (activeStep) activeStep.classList.remove('on');
    activeWord?.classList.remove('singing');
    activeWord = null;
    activeBar = -1;
    activeStep = null;
    showTransport();
    setAudioSessionType('auto');
  }

  function rangeName(a, b) {
    return unit + (a === b ? ' ' + (a + 1) : 's ' + (a + 1) + '–' + (b + 1));
  }

  function finishSelection() {
    selecting = false;
    if (endpoint !== null) bars[endpoint].classList.remove('anchor');
    endpoint = null;
    practice.classList.remove('picking');
    selectBars.textContent = 'Mark phrase';
    selectBars.setAttribute('aria-pressed', 'false');
    selectionStatus.textContent = '';
    clearLoop.hidden = loop.selectedIndex === 0;
  }

  function setRange(a, b, custom, jump) {
    const wasPlaying = !!playRequest;
    finishSelection();
    first = a;
    last = b;
    anchor = a;
    reset();
    document.getElementById('custom-loop')?.remove();
    if (custom) {
      const option = new Option(rangeName(a, b), 'custom');
      option.id = 'custom-loop';
      loop.add(option);
    }
    loop.value = custom ? 'custom' : (a + 1) + '-' + (b + 1);
    const subset = custom || a > 0 || b < bars.length - 1;
    rangeNameLabel.textContent = subset ? rangeName(a, b) : (score.allLabel || 'Whole score');
    clearLoop.hidden = !subset;
    bars.forEach((bar, i) => {
      const inside = a <= i && i <= b;
      bar.classList.toggle('out', !inside);
      bar.classList.toggle('at-start', i === a);
      bar.setAttribute('aria-pressed', String(subset && inside));
    });
    const startX = (100 * score.bars[a][0].x / widths[a]).toFixed(3) + '%';
    cursors[a].setAttribute('x1', startX);
    cursors[a].setAttribute('x2', startX);
    if (jump) reveal(document.getElementById('section-' + (a + 1)) || bars[a], true);
    selectionStatus.textContent = 'Loop set to ' + rangeName(a, b).toLowerCase() + '.';
    if (wasPlaying) play();
  }

  function remember() {
    const settings = { first, last, custom: loop.value === 'custom', tempo: Number(tempo.value),
      click: clickBox.checked, countIn: countIn.checked, tuning: tuning?.value, pattern: pattern?.value,
      variations: variations?.checked };
    try { localStorage.setItem(storageKey, JSON.stringify(settings)); } catch {}
  }

  function updateTempo() {
    const label = tempo.value + ' bpm';
    tempoOut.textContent = label;
    document.getElementById('tempo-summary').textContent = label;
    settingsToggle.setAttribute('aria-label', 'Tempo and click settings, ' + label);
  }

  function applyPreset(jump) {
    const [a, b] = loop.value.split('-').map(Number);
    setRange(a - 1, b - 1, false, jump);
  }

  // Chord exercises supply entire patterns. A tab can override individual
  // bars, leaving the rest of the song and the vocal timing alone.
  function applyPattern() {
    const version = pattern && score.patterns[pattern.value];
    const overrides = variations?.checked ? score.variations : null;
    score.bars = baseBars ? Object.assign(baseBars.slice(), version, overrides) : version;
    for (const tip of practice.querySelectorAll('[data-for-pattern]')) {
      tip.hidden = !tip.dataset.forPattern.split(' ').includes(pattern?.value);
    }
    bars.forEach((bar, i) => {
      const key = score.variations?.[i] ? (variations.checked ? 'variation' : 'base') : pattern?.value;
      for (const strip of bar.querySelectorAll('[data-pattern]')) {
        const selected = strip.dataset.pattern === key;
        strip.toggleAttribute('hidden', !selected);
        if (selected) {
          groups[i] = strip.querySelectorAll('.step');
          const cursor = strip.querySelector('.cursor');
          if (cursor) {
            cursors[i] = cursor;
            widths[i] = Number(cursor.ownerSVGElement.dataset.width);
          }
        }
      }
    });
  }

  function restore() {
    let saved;
    try { saved = JSON.parse(localStorage.getItem(storageKey)); } catch {}
    if (saved?.tempo >= Number(tempo.min) && saved.tempo <= Number(tempo.max)) tempo.value = saved.tempo;
    if (typeof saved?.click === 'boolean') clickBox.checked = saved.click;
    if (typeof saved?.countIn === 'boolean') countIn.checked = saved.countIn;
    if (tuning && Array.from(tuning.options).some(o => o.value === saved?.tuning)) tuning.value = saved.tuning;
    if (pattern && Array.from(pattern.options).some(o => o.value === saved?.pattern)) pattern.value = saved.pattern;
    if (variations) variations.checked = saved?.variations === true;
    if (pattern || variations) applyPattern();
    updateTempo();
    if (Number.isInteger(saved?.first) && Number.isInteger(saved.last)
        && saved.first >= 0 && saved.first <= saved.last && saved.last < bars.length) {
      const value = (saved.first + 1) + '-' + (saved.last + 1);
      if (saved.custom || Array.from(loop.options).some(o => o.value === value)) {
        setRange(saved.first, saved.last, saved.custom, false);
        return;
      }
    }
    applyPreset(false);
  }

  function toggle() {
    finishSelection();
    if (playRequest) pause();
    else play();
  }

  go.addEventListener('click', toggle);
  document.addEventListener('setlist:lesson-play', pause);
  restart.addEventListener('click', () => {
    finishSelection();
    reset();
    play();
  });

  for (const menu of menus) {
    menu.addEventListener('toggle', () => {
      if (menu.open) for (const other of menus) if (other !== menu) other.open = false;
    });
  }
  document.addEventListener('pointerdown', event => {
    for (const menu of menus) if (!menu.contains(event.target)) menu.open = false;
  });
  function closeMenu(menu) {
    menu.open = false;
    menu.querySelector('summary').focus({ preventScroll: true });
  }
  controls.querySelector('.contents').addEventListener('click', event => {
    const item = event.target.closest('[data-jump]');
    if (!item) return;
    pause();
    closeMenu(item.closest('details'));
    const target = document.getElementById(item.dataset.jump);
    if (target instanceof HTMLDetailsElement) target.open = true;
    reveal(target, true);
  });
  function chooseLoop(value, jump) {
    loop.value = value;
    applyPreset(jump);
    remember();
  }
  clearLoop.addEventListener('click', () => {
    selectBars.focus({ preventScroll: true });
    chooseLoop(loop.options[0].value, false);
  });
  for (const button of practice.querySelectorAll('.section-loop')) {
    button.addEventListener('click', () => chooseLoop(button.dataset.loop, false));
  }
  const verse = practice.querySelector('#lyric-verse');
  if (verse) {
    const versions = practice.querySelectorAll('[data-verse]');
    const showVerse = () => {
      for (const element of versions) element.hidden = element.dataset.verse !== verse.value;
      if (run && !playRequest) draw();
    };
    verse.addEventListener('change', showVerse);
    showVerse();
  }
  tuning?.addEventListener('change', () => {
    const wasPlaying = !!playRequest;
    reset();
    if (wasPlaying) play();
    remember();
  });
  function changePart(event) {
    applyPattern();
    setRange(first, last, loop.value === 'custom', false);
    if (event.target === variations && loop.selectedIndex !== 0 && score.variations[first]) reveal(bars[first]);
    remember();
  }
  pattern?.addEventListener('change', changePart);
  variations?.addEventListener('change', changePart);
  for (const button of practice.querySelectorAll('[data-variation-loop]')) {
    button.addEventListener('click', () => {
      const [a, b] = button.dataset.variationLoop.split('-').map(Number);
      variations.checked = true;
      applyPattern();
      setRange(a - 1, b - 1, true, true);
      remember();
    });
  }
  tempo.addEventListener('input', updateTempo);
  for (const setting of [tempo, countIn, clickBox]) setting.addEventListener('change', remember);
  loop.addEventListener('change', () => {
    closeMenu(loop.closest('details'));
    chooseLoop(loop.value, true);
  });

  selectBars.addEventListener('click', () => {
    if (selecting) { finishSelection(); return; }
    pause();
    selecting = true;
    clearLoop.hidden = true;
    practice.classList.add('picking');
    selectBars.textContent = 'Cancel';
    selectBars.setAttribute('aria-pressed', 'true');
    selectionStatus.textContent = 'Tap one end of the phrase.';
  });

  bars.forEach((bar, i) => bar.addEventListener('click', event => {
    if (selecting && endpoint === null) {
      endpoint = i;
      bar.classList.add('anchor');
      selectionStatus.textContent = unit + ' ' + (i + 1) + ' selected. Tap the other end of your loop.';
      return;
    }
    if (selecting || event.shiftKey) {
      const start = selecting ? endpoint : anchor;
      setRange(Math.min(start, i), Math.max(start, i), true, false);
      anchor = start;
    } else if (first === i && last === i) {
      setRange(0, bars.length - 1, false, false);
    } else {
      setRange(i, i, true, false);
    }
    remember();
  }));

  function followPassageLink() {
    const hash = location.hash.slice(1);
    if (!hash) return;
    // Some browsers restore the scroll position on refresh without reopening
    // the disclosure around the link target.
    const guide = document.getElementById(hash)?.closest('details');
    if (guide && !controls.contains(guide)) {
      guide.open = true;
      return;
    }
    const barLink = /^bar-([1-9]\d*)$/.exec(hash);
    if (barLink) {
      const i = Number(barLink[1]) - 1;
      if (i < bars.length) setRange(i, i, true, true);
      return;
    }
    const option = Array.from(loop.options).find(o => o.dataset.anchor === hash);
    if (option) {
      loop.value = option.value;
      applyPreset(true);
    }
  }

  restore();
  followPassageLink();
  window.addEventListener('hashchange', followPassageLink);
  // After clearing a loop, the same fragment won't fire hashchange again.
  for (const link of document.querySelectorAll('a[href^="#bar-"]')) {
    link.addEventListener('click', event => {
      if (link.hash !== location.hash || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      followPassageLink();
    });
  }
  document.addEventListener('keydown', event => {
    const menu = menus.find(item => item.open);
    if (event.key === 'Escape' && menu) {
      closeMenu(menu);
      return;
    }
    if (event.key === 'Escape' && selecting) {
      finishSelection();
      selectBars.focus({ preventScroll: true });
      return;
    }
    if (event.key !== ' ' || event.repeat || event.metaKey || event.ctrlKey || event.altKey) return;
    if (selecting && event.target.closest('.bar')) return;
    if (event.target.closest('button:not(.bar), input, select, summary, a, textarea, [contenteditable]')) return;
    event.preventDefault();
    toggle();
  });
  document.addEventListener('visibilitychange', () => { if (document.hidden) pause(); });
  if (!Audio) go.disabled = restart.disabled = true;
})();
