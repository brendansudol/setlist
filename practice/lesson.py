"""Video dock shared by the lesson-linked song sheets."""
from html import escape


def video_dock(video_id, title, jumps):
    return f'''<aside class="player" id="player" data-video="{escape(video_id)}" aria-label="{escape(title)}" hidden>
<div class="player-in"><div class="player-frame">
<div id="player-video"></div>
<div class="player-msg" id="player-msg" hidden><span id="player-msg-text" role="status"></span>
<a id="player-msg-link" href="https://www.youtube.com/watch?v={escape(video_id)}">Open this part on YouTube</a></div></div>
<div class="player-bar"><p class="player-title" id="player-title" aria-live="polite"></p>
<nav class="player-jumps" aria-label="Jump within the lesson">{''.join(jumps)}</nav>
<button type="button" class="pbtn" id="player-speed" aria-label="Playback speed 1×. Change speed." disabled>1×</button>
<button type="button" class="pbtn" id="player-loop" aria-pressed="false" disabled>Loop from here</button>
<button type="button" class="pbtn pbtn-x" id="player-close" aria-label="Close the video">×</button>
</div></div></aside>'''
