(() => {
  const dock = document.getElementById('player');
  if (!dock || location.protocol === 'file:') return;

  const title = document.getElementById('player-title');
  const message = document.getElementById('player-msg');
  const messageText = document.getElementById('player-msg-text');
  const external = document.getElementById('player-msg-link');
  const speed = document.getElementById('player-speed');
  const loop = document.getElementById('player-loop');
  const close = document.getElementById('player-close');
  const page = document.querySelector('main');
  const speeds = [1, 0.75, 0.5];
  let player, opener, timeout, polling;
  let requested = 0, loading = false, ready = false, failed = false;
  let start = null, end = null;

  function timestamp(t) {
    return Math.floor(t / 60) + ':' + String(Math.floor(t) % 60).padStart(2, '0');
  }

  function bandHeight() {
    return !dock.hidden && getComputedStyle(dock).position === 'sticky' ? dock.offsetHeight : 0;
  }

  function setOpen(open, anchor) {
    const top = anchor.getBoundingClientRect().top;
    dock.hidden = !open;
    document.documentElement.classList.toggle('dock-open', open);
    window.scrollBy(0, anchor.getBoundingClientRect().top - top);
  }

  function clearLoop() {
    clearInterval(polling);
    start = end = null;
    loop.textContent = 'Loop from here';
    loop.setAttribute('aria-pressed', 'false');
    loop.removeAttribute('aria-label');
  }

  function showMessage(text) {
    messageText.textContent = text;
    message.hidden = false;
  }

  function unavailable() {
    failed = true;
    ready = false;
    clearLoop();
    clearTimeout(timeout);
    speed.disabled = loop.disabled = true;
    showMessage('The video could not be played here.');
  }

  function showRate(rate) {
    speed.textContent = rate + '×';
    speed.setAttribute('aria-label', 'Playback speed ' + rate + '×. Change speed.');
  }

  function practiceRates() {
    const available = player.getAvailablePlaybackRates();
    return speeds.filter(rate => available.includes(rate));
  }

  function playRequested() {
    player.seekTo(requested, true);
    player.playVideo();
  }

  function build() {
    player = new YT.Player('player-video', {
      host: 'https://www.youtube-nocookie.com',
      videoId: dock.dataset.video,
      playerVars: {start: requested, playsinline: 1, rel: 0, origin: location.origin},
      events: {
        onReady() {
          if (failed) return;
          clearTimeout(timeout);
          ready = true;
          message.hidden = true;
          player.getIframe().title = dock.getAttribute('aria-label');
          speed.disabled = practiceRates().length < 2;
          loop.disabled = false;
          if (!dock.hidden) playRequested();
        },
        onError: unavailable,
        onStateChange(event) {
          if (ready && event.data === YT.PlayerState.PLAYING) {
            speed.disabled = practiceRates().length < 2;
            if (dock.hidden) player.pauseVideo();
          }
        },
        onPlaybackRateChange(event) { showRate(event.data); }
      }
    });
  }

  function load() {
    loading = true;
    showMessage('Loading the video…');
    timeout = setTimeout(() => showMessage('The video is taking a while to load.'), 10000);
    if (window.YT?.Player) { build(); return; }
    window.onYouTubeIframeAPIReady = build;
    const script = document.createElement('script');
    script.src = 'https://www.youtube.com/iframe_api';
    script.onerror = unavailable;
    document.head.appendChild(script);
  }

  document.addEventListener('click', event => {
    if (failed || event.defaultPrevented || event.button || event.metaKey || event.ctrlKey || event.altKey || event.shiftKey) return;
    const link = event.target.closest('a[data-t]');
    if (!link) return;
    event.preventDefault();
    document.dispatchEvent(new Event('setlist:lesson-play'));
    if (!dock.contains(link)) opener = link;
    const anchor = link.closest('.grip') || link;
    if (dock.hidden) setOpen(true, anchor);
    if (!dock.contains(link)) {
      const offset = anchor.getBoundingClientRect().top - bandHeight() - 8;
      if (offset < 0) window.scrollBy(0, offset);
      if (event.detail === 0) close.focus({preventScroll: true});
    }
    requested = Number(link.dataset.t);
    title.textContent = link.dataset.part + ' · ' + timestamp(requested);
    external.href = link.href;
    clearLoop();
    if (ready) playRequested();
    else if (!loading) load();
  });

  speed.addEventListener('click', () => {
    const rates = practiceRates();
    if (rates.length) player.setPlaybackRate(rates[(rates.indexOf(player.getPlaybackRate()) + 1) % rates.length]);
  });

  loop.addEventListener('click', () => {
    if (!ready) return;
    if (end !== null) { clearLoop(); return; }
    const t = player.getCurrentTime();
    if (start === null) {
      start = t;
      loop.textContent = 'Loop to here';
      return;
    }
    end = Math.max(start, t);
    start = Math.min(start, t);
    end = Math.min(player.getDuration(), Math.max(end, start + 2));
    start = Math.max(0, Math.min(start, end - 2));
    loop.textContent = timestamp(start) + '–' + timestamp(end);
    loop.setAttribute('aria-pressed', 'true');
    loop.setAttribute('aria-label', 'Looping ' + loop.textContent + '. Stop loop.');
    player.seekTo(start, true);
    player.playVideo();
    polling = setInterval(() => {
      const ended = player.getPlayerState() === YT.PlayerState.ENDED;
      const t = player.getCurrentTime();
      if (ended || t >= end || t < start - 1) {
        player.seekTo(start, true);
        if (ended) player.playVideo();
      }
    }, 200);
  });

  function closeDock(restoreFocus = true) {
    clearLoop();
    if (ready) player.pauseVideo();
    // Keep the diagram the reader is looking at steady when the dock disappears.
    const x = page.getBoundingClientRect().left + 36;
    const visible = document.elementFromPoint(x, bandHeight() + 12);
    setOpen(false, visible && page.contains(visible) ? visible : opener);
    if (restoreFocus) opener.focus({preventScroll: true});
  }
  close.addEventListener('click', () => closeDock());
  document.addEventListener('setlist:practice-play', () => {
    if (!dock.hidden) closeDock(false);
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && !dock.hidden) closeDock();
  });
})();
