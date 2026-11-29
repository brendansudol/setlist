#!/usr/bin/env python3
"""Build the standalone Thugz Mansion practice sheet."""
import json
import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from practice.notation import ASSETS, QUARTER, WHOLE, bar_button, passage_heading, practice_controls, timeline
from chords import guide
from score import BPM, CAPO, LESSON, PASSAGES, SOURCE


def watch(seconds, label):
    return f'<a href="{LESSON}&amp;t={seconds}s">{escape(label)} · {seconds // 60}:{seconds % 60:02}</a>'


def validate(bar, previous):
    assert sum(step.ticks for step in bar.steps) == WHOLE
    for step in bar.steps:
        notes = dict(step.notes)
        assert len(notes) == len(step.notes)
        assert all(1 <= string <= 6 for string in notes)
        if step.tech == "mute":
            assert set(notes.values()) == {"x"}
        else:
            assert all(isinstance(f, int) and 0 <= f <= 24 for f in notes.values())
        if step.tech in ("hammer", "pull", "slide"):
            before = dict(previous.notes)
            deltas = {fret - before[string] for string, fret in notes.items()}
            assert len(deltas) == 1 and 0 not in deltas
            if step.tech != "slide":
                assert (deltas.pop() > 0) == (step.tech == "hammer")
        previous = step


def page():
    sections, passages, bars = [], [], []
    for name, seconds, measures in PASSAGES:
        first = len(bars) + 1
        header_id = f"section-{first}"
        buttons = []
        previous = None
        for bar in measures:
            validate(bar, previous)
            events = timeline(bar, previous, capo=CAPO, width=374, strummed=True)
            # Release the previous voicing when the fretting hand changes shape.
            boundaries = {0, *(tick for tick, _ in bar.changes)}
            for event in events:
                if event["at"] in boundaries:
                    event["cut"] = True
            buttons.append(bar_button(len(bars), bar, events, sixteenths=True))
            bars.append(events)
            previous = bar.steps[-1]
        last = len(bars)
        sections.append((first, last, name))
        links = watch(seconds, "Lesson")
        if first == 1:
            links += " · " + watch(301, "Second half")
        passages.append(f'''<section class="passage" aria-labelledby="{header_id}">
  {passage_heading(first, last, name)}
  <div class="tab">{''.join(buttons)}</div>
  <p class="lesson">{links}</p>
</section>''')

    payload = json.dumps(dict(beat=QUARTER, ringBars=len(PASSAGES[0][2]) + len(PASSAGES[1][2]), bars=bars),
                         separators=(",", ":"))
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Thugz Mansion · Interactive guitar tab</title>
<style>{(ASSETS / "songbook.css").read_text(encoding="utf-8")}</style>
</head>
<body>
<nav class="breadcrumb" aria-label="Song navigation"><a href="../index.html">Setlist</a><span aria-hidden="true"> / </span><a href="chords.html">Chord guide</a></nav>
<main>
<header class="top">
  <div><p class="artist">Tupac Shakur</p><h1>Thugz Mansion</h1></div>
  <p class="meta">16 bars · Standard tuning · Capo {CAPO} · 4/4</p>
</header>
<div class="practice" role="region" aria-label="Interactive tablature">
  {practice_controls(BPM, sections, "All four patterns")}
  {''.join(passages)}
</div>
<section aria-labelledby="reading">
  <h2 id="reading">Playing the tab</h2>
  <dl class="facts">
    <div><dt>Capo 1</dt><dd>Count frets from the capo. A 0 means an open string with the capo on. The G shape sounds A♭.</dd></div>
    <div><dt>Fingerpicking</dt><dd>Pluck stacked frets together. H is a hammer-on, P is a pull-off, and an arrow connects the frets of a slide.</dd></div>
    <div><dt>Strumming</dt><dd>Π marks a downstroke and V an upstroke. At an x, damp the strings for a short percussive hit.</dd></div>
    <div><dt>Counting</dt><dd>Turn on Count-in for four clicks before you play. Count each beat “1 e &amp; a” to place the quick fills and muted strokes.</dd></div>
  </dl>
</section>
<footer class="source">
  <p>Frets, voicings and strum directions follow Daniel Chavez’s tab. The player places them on a steady sixteenth-note grid for practice. <a href="{SOURCE}">Original DC Guitar tab</a> · <a href="{LESSON}">Video lesson</a></p>
</footer>
</main>
<script id="score-data" type="application/json">{payload}</script>
<script>{(ASSETS / "player.js").read_text(encoding="utf-8")}</script>
</body>
</html>
'''


if __name__ == "__main__":
    Path(__file__).with_name("index.html").write_text(page(), encoding="utf-8")
    Path(__file__).with_name("chords.html").write_text(guide(), encoding="utf-8")
