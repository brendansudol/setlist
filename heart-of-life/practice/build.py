#!/usr/bin/env python3
"""Build the standalone practice sheet from the three Heart of Life lessons."""
import json
import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from practice.notation import ASSETS, HALF, QUARTER, STRINGS, WHOLE, bar_button, passage_heading, practice_controls, timeline
from score import LESSON, PASSAGES, TAB

BPM = 88
PASSAGE_NOTES = (
    'Count “1 & 2 & 3 & 4 &” across the bar, with clicks on 1 and 3. Pinch the bass and B strings together on 1. On 2 and 4, tap the bass (x) with your thumb while your index flicks down across the G string. Add the pinky on count 3 of bars 2 and 4.',
    'Keep the thumb moving as before. In bar 10, the melody climbs from the B string onto high e. In bar 12, it starts on G and comes back to B. Aim each flick at the melody note stacked above the x.',
    'At fret 5, listen for C♯–D–E over A, then F♯–E–D over D. Let the two-bar G fill answer those phrases. On the third pass, shorten the G and move to D/F♯. Let the last D pinch ring for a full bar.',
    'Leave A and G open. Move just the fretted notes on D and B, keeping one shape for each bar. The highest pair is D-string fret 16 and B-string fret 15. Retrace the shapes and let the low A7 ring to finish.',
)
DRILLS = ((1, 2, 'D with the pinky'), (3, 4, 'Bm with the pinky'),
          (9, 12, 'Both melody changes'), (19, 20, 'Two-bar G fill'),
          (34, 42, 'Outro climb'), (43, 50, 'Outro descent'))


def prepare_bar(bar):
    assert sum(step.ticks for step in bar.steps) == WHOLE, bar.chord
    events = timeline(bar, None)
    taps = []
    for step, event in zip(bar.steps, events):
        assert len(dict(step.notes)) == len(step.notes)
        assert all(s in STRINGS and (f == "x" or 0 <= f <= 24) for s, f in step.notes)
        if step.tech == "mute":
            assert len(event["notes"]) == 1 and step.notes[0][1] == "x"
            taps.append(event["at"])
        if event["at"] == 0 or step.tech == "mute":
            event["cut"] = True
    assert taps == ([] if len(events) == 1 else [QUARTER, 3 * QUARTER])
    return events


def page():
    scores, passages, sections = [], [], []
    for (name, bars, video, seconds, link_text), note in zip(PASSAGES, PASSAGE_NOTES, strict=True):
        first = len(scores) + 1
        buttons = []
        for bar in bars:
            events = prepare_bar(bar)
            buttons.append(bar_button(len(scores), bar, events))
            scores.append(events)
        last = len(scores)
        sections.append((first, last, name))
        timestamp = f'{seconds // 60}:{seconds % 60:02d}'
        passages.append(f'''<section class="passage" aria-labelledby="section-{first}">
  {passage_heading(first, last, name)}
  <div class="tab">{''.join(buttons)}</div>
  <details class="lesson-note"><summary>Picking notes &amp; lesson</summary><p>{escape(note)} <a href="https://youtu.be/{video}?t={seconds}">{link_text} ({timestamp})</a></p></details>
</section>''')
    total = len(scores)
    assert all(1 <= a <= b <= total for a, b, _ in DRILLS)
    score = json.dumps(dict(beat=HALF, bars=scores, ringBars=total, sustainBeats=2), separators=(",", ":"))
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Heart of Life · Interactive guitar tab</title>
<style>{(ASSETS / "songbook.css").read_text(encoding="utf-8")}</style>
</head>
<body>
<nav class="breadcrumb" aria-label="Song navigation"><a href="../../index.html">Setlist</a><span aria-hidden="true"> / </span><a href="../index.html">Chord shapes &amp; fingering</a></nav>
<main>
<header class="top">
  <div><p class="artist">John Mayer</p><h1>The Heart of Life</h1></div>
  <p class="meta">{total} bars · Fingerstyle · No capo</p>
</header>
<div class="practice" role="region" aria-label="Interactive tablature">
  {practice_controls(BPM, sections, "All four sections", drills=DRILLS, tuning=True)}
  {''.join(passages)}
</div>
<footer class="source">
  <p>The lesson uses standard tuning in cut time at 88 bpm to the half note. Choose half-step-down playback under the tempo settings to match the record. To go from the last chorus into the outro, play G to D/F♯ one extra time, then enter on open A7. <a href="https://youtu.be/Tx6E2w73VcU?t=27">Watch the transition (0:27)</a></p>
  <p><a href="{LESSON}">Six String Fingerpicking lesson videos</a> · <a href="{TAB}">Instructor’s published tab</a></p>
</footer>
</main>
<script id="score-data" type="application/json">{score}</script>
<script>{(ASSETS / "player.js").read_text(encoding="utf-8")}</script>
</body></html>
'''


if __name__ == "__main__":
    out = Path(__file__).with_name("index.html")
    out.write_text(page(), encoding="utf-8")
    print(f"Checked {sum(len(p[1]) for p in PASSAGES)} practice bars and wrote {out.name}.")
