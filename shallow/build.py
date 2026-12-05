#!/usr/bin/env python3
"""Build the Shallow song chart and its playable examples from the same score."""
import json
import sys
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from practice.chordbox import chordbox
from practice.notation import (
    ASSETS, COUNT, EIGHTH, QUARTER, WHOLE, bar_button, passage_heading,
    practice_controls, timeline, x_at,
)
from practice.vocals import vocal_line
import lyrics
from score import BPM, BREAK, INTRO, PATTERNS, PRECHORUS, SHAPES, STRUMS, VERSE

WIDTH = 384
FORM = (
    ("intro", "Intro"), ("verse-1", "Verse 1"), ("break", "Break"), ("verse-2", "Verse 2"),
    ("pre-chorus", "Pre-chorus"), ("chorus", "Chorus"), ("post-chorus", "Post-chorus"),
    ("bridge", "Bridge"), ("final-chorus", "Final chorus"), ("final-post", "Final post-chorus"),
)
TITLES = dict(FORM)
EXAMPLES = (
    ("intro", INTRO), ("verse-1", VERSE), ("break", BREAK), ("pre-chorus", PRECHORUS),
    ("chorus", STRUMS[:2]), ("bridge", STRUMS[2:]),
)


def chord_reference():
    shapes = []
    for name, grip in SHAPES.items():
        chord = dict(name=name, frets=tuple(None if f == "x" else int(f) for f in grip), fingers=("",) * 6)
        if name == "Bm":
            chord["barre"] = ("", 1, 5, 2)
        shapes.append(f'<figure><figcaption>{name.replace("#", "♯")}</figcaption>'
                      f'{chordbox(chord, (), capo=False)}<samp>{grip}</samp></figure>')
    return (f'<details id="shapes" class="reference" open><summary>Chord shapes</summary>'
            f'<div class="grips">{"".join(shapes)}</div>'
            '<p>Read from low E to high e. ○ is open, × is muted, and the bar on Bm holds fret 2.</p></details>')


def stanza(text):
    return ''.join('<div class="stanza">' +
                   ''.join(vocal_line(line, SHAPES) for line in group.splitlines()) + '</div>'
                   for group in text.split('\n\n'))


def progression(measures):
    bars = ''.join(f'<span>{escape(chords)}</span>' for chords in measures)
    return f'<div class="progression" aria-label="Chord progression in bars">{bars}</div>'


def rhythm_button(i, bar, events, pattern):
    name, chord, strokes, changes, accents = pattern
    parts = [f'<svg class="rhythm" viewBox="0 0 {WIDTH} 89" data-width="{WIDTH}" aria-hidden="true">',
             '<line class="cursor" x1="0" x2="0" y1="7" y2="79"/>']
    event_at = {e["at"]: j for j, e in enumerate(events)}
    chord_at = {0: chord, **dict(changes)}
    for slot, (stroke, count) in enumerate(zip(strokes, COUNT)):
        tick = slot * EIGHTH
        x = x_at(events, tick)
        if tick in chord_at:
            parts.append(f'<text class="shape-label" x="{x}" y="18">{chord_at[tick]}</text>')
        if slot % 2 == 0:
            parts.append(f'<line class="division" x1="{x-15}" x2="{x-15}" y1="29" y2="77"/>')
        if stroke == "-":
            parts.append(f'<text class="skip" x="{x}" y="55">–</text>')
        else:
            j = event_at[tick]
            emphasis = ' marked' if slot in accents or (tick and tick in chord_at) else ''
            parts.append(f'<g class="step{emphasis}" data-step="{j}">')
            if slot in accents:
                parts.append(f'<text class="accent" x="{x+11}" y="36">&gt;</text>')
            direction = "↓" if stroke == "D" else "↑"
            parts.append(f'<text class="stroke" x="{x}" y="55">{direction}</text></g>')
        parts.append(f'<text class="subdivision" x="{x}" y="77">{count}</text>')
    parts.append('</svg>')
    spoken = ', '.join(f'{count if count != "&" else "and"} '
                       f'{ {"D": "down", "U": "up", "-": "skip"}[stroke]}'
                       + (' accented' if slot in accents else '')
                       for slot, (count, stroke) in enumerate(zip(COUNT, strokes)))
    changes_text = ' Change to D on beat 3.' if changes else ''
    return (f'<button class="bar strum-bar" data-bar="{i}" type="button" aria-pressed="false" '
            f'aria-label="Loop {name}, {chord}. {spoken}.{changes_text}">'
            f'<span class="strum-name">{name}</span>{"".join(parts)}</button>')


def prepare_examples():
    bars, ranges, rendered = [], {}, {}
    for section, measures in EXAMPLES:
        first = len(bars) + 1
        buttons = []
        previous = None
        for k, bar in enumerate(measures):
            assert sum(step.ticks for step in bar.steps) == WHOLE
            assert all(name in SHAPES for name in (bar.chord, *(name for _, name in bar.changes)))
            events = timeline(bar, previous, width=WIDTH, strummed=True)
            boundaries = {0, *(at for at, _ in bar.changes)}
            for step, event in zip(bar.steps, events):
                if step.ties:
                    assert previous and step.ties == previous.notes
                    event["release"] = sorted(set(range(1, 7)) - dict(step.ties).keys())
                elif event["at"] in boundaries:
                    event["cut"] = True
                previous = step
            if section in ("chorus", "bridge"):
                pattern = PATTERNS[k] if section == "chorus" else PATTERNS[2]
                accents = pattern[-1]
                if accents:
                    for event in events:
                        event["velocity"] = 0.98 if event["at"] // EIGHTH in accents else 0.55
                buttons.append(rhythm_button(len(bars), bar, events, pattern))
            else:
                buttons.append(bar_button(len(bars), bar, events))
            bars.append(events)
        ranges[section] = (first, len(bars), TITLES[section])
        rendered[section] = f'<div class="tab">{"".join(buttons)}</div>'
    return bars, ranges, rendered


def page():
    bars, ranges, examples = prepare_examples()
    # The break and pre-chorus examples each have a written repeat.
    order = []
    for section, (first, last, _) in ranges.items():
        order.extend(list(range(first - 1, last)) * (2 if section in ("break", "pre-chorus") else 1))
    payload = json.dumps(dict(beat=QUARTER, bars=bars, ringBars=len(bars),
                              order=order, sustainBeats=5, allLabel="All examples"), separators=(",", ":"))
    verses = {"verse-1": lyrics.VERSE_1, "verse-2": lyrics.VERSE_2, "pre-chorus": lyrics.PRECHORUS,
              "chorus": lyrics.CHORUS, "post-chorus": lyrics.POST + " [Em]", "bridge": lyrics.BRIDGE,
              "final-chorus": lyrics.CHORUS, "final-post": lyrics.POST}
    instructions = {
        "intro": "Let the last G of the opening figure ring through the next bar. In bar 4, hammer on to fret 2 and pull off to the open high e.",
        "break": "Play the two-bar figure twice.",
        "verse-2": 'Use the <a href="#verse-1">Verse 1 picking pattern</a>.',
        "pre-chorus": "Play twice. In the last bar, pinch the G notes together on beat 1 and change to D on beat 3.",
        "chorus": "Play this four-bar progression twice for the chorus and twice for the post-chorus. The arrows show suggested strokes. Change from G to D on the downstroke on beat 3.",
        "post-chorus": "Hold Em for one extra bar before the bridge.",
        "bridge": "Use downstrokes on all eight counts. Accent beat 1, the offbeat after 2, and beat 4.",
    }
    chorus_chords = ("Am", "D", "G · D", "Em")
    sections = []
    for section, title in FORM:
        head = (passage_heading(*ranges[section]) if section in ranges else
                f'<div class="passage-head"><h2>{title}</h2></div>')
        body = [head]
        if section in ("chorus", "final-chorus"):
            body.append(progression(chorus_chords))
        elif section == "bridge":
            body.extend([progression(("Bm", "D", "A", "Em")), progression(("Bm", "D", "A"))])
        if section in instructions:
            body.append(f'<p class="direction">{instructions[section]}</p>')
        if section in examples:
            body.append(examples[section])
        if section in verses:
            body.append(stanza(verses[section]))
        sections.append(f'<section class="passage" id="{section}" aria-label="{title}">{"".join(body)}</section>')
    jumps = ''.join(f'<a href="#{key}">{name}</a>' for key, name in FORM)
    controls = practice_controls(BPM, list(ranges.values()), "All written examples")
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Shallow · Guitar song sheet</title>
<meta name="description" content="A guitar chart for Shallow with playable fingerpicking, lyrics with chords, nine chord shapes and counted strumming patterns.">
<style>{(ASSETS / "songbook.css").read_text()}
{(HERE / "sheet.css").read_text()}</style></head>
<body><a class="skip-link" href="#intro">Skip to song</a>
<div class="shell">
<nav class="toplinks" aria-label="Sheet navigation"><a href="../index.html">← Setlist</a><a href="tab.pdf">Original PDF ↗</a></nav>
<main>
<header class="mast"><div><p class="artist">Lady Gaga &amp; Bradley Cooper</p><h1>Shallow</h1></div>
<dl class="setup"><div><dt>Key</dt><dd>E minor</dd></div><div><dt>Time</dt><dd>4/4</dd></div>
<div><dt>Tempo</dt><dd>97 bpm</dd></div><div><dt>Tuning</dt><dd>Standard</dd></div><div><dt>Capo</dt><dd>None</dd></div></dl></header>
<div class="layout">
<aside aria-label="Guitar reference"><div class="rail">{chord_reference()}
<details class="reference" id="song-form" open><summary>Song sections</summary><nav class="form-links" aria-label="Song sections">{jumps}</nav></details>
</div></aside>
<div class="practice" role="region" aria-label="Song chart and practice examples">
<p class="player-note">Play the picking and strumming examples, or tap a bar to loop it.</p>
{controls}
{"".join(sections)}
</div></div>
<footer><p>Words and music by Stefani Germanotta, Mark Ronson, Anthony Rossomando and Andrew Wyatt.</p><a href="tab.pdf">Original guitar chart (PDF)</a></footer>
</main></div>
<script id="score-data" type="application/json">{payload}</script>
<script>{(ASSETS / "player.js").read_text()}</script>
<script>if (matchMedia('(max-width: 850px)').matches) {{
  for (const el of document.querySelectorAll('.reference')) el.open = false;
}}</script></body></html>'''


if __name__ == "__main__":
    (HERE / "index.html").write_text(page(), encoding="utf-8")
