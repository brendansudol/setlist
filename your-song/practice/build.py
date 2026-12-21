#!/usr/bin/env python3
"""Validate and render the standalone Your Song practice sheet."""
import json
import sys
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from practice.lesson import video_dock
from practice.notation import (ASSETS, HALF, QUARTER, STRINGS, WHOLE, bar_button,
                               passage_heading, practice_controls, timeline)
from score import BARS, BPM, CAPO, VIDEO_ID

SECTIONS = (
    (1, 2, "Intro"), (3, 6, "Verse · Line 1"), (7, 10, "Verse · Line 2"),
    (11, 14, "Second half · Line 1"), (15, 18, "Second half · Line 2"),
)
DRILLS = (
    (3, 10, "First half"), (11, 18, "Second half"),
    (3, 4, "High E ornaments"), (5, 6, "Descending Bm bass"),
    (8, 9, "F♯7 slide to Em"), (9, 10, "First ending"),
    (12, 13, "Early Bm pickup"), (17, 18, "D ending"),
)
CAPOS = ((CAPO, "Capo 2 · lesson"), (1, "Capo 1 · recording"), (0, "No capo"))
LESSONS = (
    ('Keep your thumb on the open D string. Slide from 4 to 6 on G, then reach for 7 on high e over <a href="../#chord-g-over-d">G/D</a>.',
     ((61, "Intro lesson"), (157, "Pinky slide"), (255, "Slow intro"))),
    ('Hold the barre through <a href="../#chord-bm-over-a">Bm/A</a>. Move the bass from B to open A, then use your thumb for G♯ and G.',
     ((266, "Verse lesson"), (479, "Bass walk"), (920, "Slow first half"))),
    ('Roll the high strings over <a href="../#chord-fsharp-7">F♯7</a>. Slide up to 7, then pinch G and B just before the bass lands on beat 3.',
     ((646, "Line 2"), (715, "Slide to Bm"), (887, "A ending"))),
    ('Start with the bass and melody together. Play the high e hammer-on and pull-off faster over <a href="../#chord-a-over-csharp">A/C♯</a>. Let the last pinch in bar 12 ring into bar 13.',
     ((956, "Second half"), (1046, "Faster hammer-on"), (1318, "Slow second half"))),
    ('Move the Bm shape up to fret 7 for <a href="../#chord-em">Em</a>. Finish on D, adding your pinky at fret 3 on high e for Dsus4 and lifting it for the last downstroke.',
     ((1195, "Light strums"), (1235, "F♯7 variation"), (1285, "D ending"))),
)


def prepare_bar(number, bar):
    assert sum(step.ticks for step in bar.steps) == WHOLE, number
    events = timeline(bar, None, capo=CAPO, width=380, strummed=True)
    previous = {}
    for step, event in zip(bar.steps, events, strict=True):
        at = event["at"]
        notes = step.notes + step.ties
        assert len(dict(notes)) == len(notes), number
        assert all(s in STRINGS and 0 <= f <= 24 - CAPO for s, f in notes), number
        if step.tech:
            (string, fret), = step.notes
            assert string in previous and fret != previous[string], number
            if step.tech in ("hammer", "pull"):
                assert (fret > previous[string]) == (step.tech == "hammer"), number
        if step.ties:
            assert at == 0 and step.ties == BARS[number - 2].steps[-1].notes, number
        previous = dict(step.notes)

        # Let the fingers ring within each grip. Where the upper voices move
        # before the bass, keep just those strings through the chord change.
        if at == 0 and not step.ties:
            event["cut"] = True
        if at == HALF:
            held = {5: (2,), 6: (1, 2), 8: (2, 3), 12: (1, 2), 13: (2,), 16: (2, 3)}
            event["release"] = [s for s in STRINGS if s not in held.get(number, ())]
        if (number, at) in ((8, 42), (16, 42), (12, 90)):
            event["cut"] = True
        if step.pick:
            event["velocity"] = 0.7
    return events


def watch(seconds, label, *, shortcut=False):
    title = escape(label)
    time = "" if shortcut else f' · {seconds // 60}:{seconds % 60:02d}'
    return (f'<a href="https://youtu.be/{VIDEO_ID}?t={seconds}" data-t="{seconds}" '
            f'data-part="{title}">{title}{time}</a>')


def page():
    total = len(BARS)
    assert [i for a, b, _ in SECTIONS for i in range(a, b + 1)] == list(range(1, total + 1))
    assert all(1 <= a <= b <= total for a, b, _ in DRILLS)
    scores = [prepare_bar(n, bar) for n, bar in enumerate(BARS, 1)]
    data = json.dumps(dict(beat=QUARTER, bars=scores, ringBars=total, sustainBeats=3,
                           allLabel="Intro + verse"), separators=(",", ":"))
    passages = []
    for (first, last, name), (note, links) in zip(SECTIONS, LESSONS, strict=True):
        bars = ''.join(bar_button(i, BARS[i], scores[i], sixteenths=True) for i in range(first - 1, last))
        passages.append(f'''<section class="passage" aria-labelledby="section-{first}">
  {passage_heading(first, last, name)}
  <div class="tab">{bars}</div>
  <p class="note">{note}</p>
  <div class="linkrow">{''.join(watch(t, title) for t, title in links)}</div>
</section>''')
    jumps = [watch(t, title, shortcut=True) for t, title in
             ((8, "Demo"), (255, "Intro"), (920, "First half"), (1318, "Second half"))]
    css = '\n'.join(path.read_text(encoding="utf-8") for path in
                    (ASSETS / "songbook.css", ASSETS / "lesson-player.css", HERE / "sheet.css"))
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Your Song · Interactive fingerstyle tab</title>
<meta name="description" content="Play and loop the intro and verse of Elton John’s Your Song, with Chris Murrin’s Six String Fingerpicking lesson.">
<style>{css}</style>
</head>
<body>
{video_dock(VIDEO_ID, "Your Song fingerstyle lesson", jumps)}
<nav class="breadcrumb" aria-label="Song navigation"><a href="../../">Setlist</a><span aria-hidden="true"> / </span><a href="../">Chord shapes &amp; fingering</a></nav>
<main>
<header class="top">
  <div><p class="artist">Elton John</p><h1>Your Song</h1></div>
  <p class="meta">Fingerstyle · {total} bars · 4/4<br>Standard tuning · <span id="capo">Capo 2</span></p>
</header>
<div class="practice" role="region" aria-label="Interactive tablature">
  {practice_controls(BPM, SECTIONS, "Intro + verse", drills=DRILLS, capo_options=CAPOS)}
  <p class="key">Tap a bar to loop it. Count frets from the capo. <span><b>H</b> hammer-on · <b>P</b> pull-off · <b>↗</b> slide</span></p>
  {''.join(passages)}
</div>
<footer class="source">
  <p>Pluck stacked notes together. A square mark below the strings means a downstroke, a V means an upstroke. Roll the marked pinches in bars 6 and 8. Parentheses carry notes over from the previous bar.</p>
  <p>Music by Elton John · Words by Bernie Taupin · Fingerstyle arrangement by Chris Murrin of {watch(8, "Six String Fingerpicking")}.</p>
  <p>Bars 1–8 follow the printed tab. Bars 9–18 follow the lesson with timing and fills adapted for practice. Open the tempo settings to switch between capo 2 for the lesson and capo 1 for the recording.</p>
</footer>
</main>
<script id="score-data" type="application/json">{data}</script>
<script>{(ASSETS / "player.js").read_text(encoding="utf-8")}</script>
<script>{(ASSETS / "lesson-player.js").read_text(encoding="utf-8")}</script>
<script>
const capo = document.getElementById('tuning');
function showCapo() {{
  document.getElementById('capo').textContent = capo.selectedOptions[0].textContent.split(' · ')[0];
}}
capo.addEventListener('change', showCapo);
showCapo();
if (location.protocol === 'file:') {{
  for (const link of document.links) {{
    if (link.protocol === 'file:' && link.pathname.endsWith('/')) link.pathname += 'index.html';
  }}
}}
</script>
</body>
</html>
'''


if __name__ == "__main__":
    out = HERE / "index.html"
    out.write_text(page(), encoding="utf-8")
    print(f"Checked {len(BARS)} practice bars and wrote {out.name}.")
