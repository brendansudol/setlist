#!/usr/bin/env python3
"""Build a standalone interactive practice sheet from B-RoM's 69-bar score."""
import json
import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from practice.notation import (
    ASSETS, PLAY_ICON, STRINGS, TECHNIQUES,
    bar_button, passage_heading, practice_controls, note_name, sounding, timeline,
)
from practice.vocals import lyric_underlay, place_syllable
from lyrics import BRIDGE, CHORUS, VERSE_1, VERSE_2, VERSE_3
from score import BARS, PRE_INTRO, QUARTER, SECTIONS, WHOLE

LYRIC_VIDEO = "https://www.youtube.com/watch?v=xBkRCd2UCLI"
VERSES = ((VERSE_1, 36), (VERSE_2, 108), (VERSE_3, 208))

def yt(t):
    return f"https://www.youtube.com/watch?v=U9BqvaBOR8Y&t={t}s"


def mmss(t):
    return f"{t // 60}:{t % 60:02d}"


# Playing notes for the original seven-bar pre-intro.
BAR_NOTES = [
    "The open D string under an open D shape. On beat 3, pick fret 2 of the high E and hammer on to fret 3, then let it ring through beat 4.",
    "The open A string under an Am shape. Every fretted note in the bar is already under your fingers if you hold the chord.",
    "The bass moves to fret 3 of the low E. Over it the G string goes 2, 4, then 4 pulled off to 2, and 2 once more on the last half beat.",
    "Two open D strings, a beat each, then the open D with fret 2 of the G string, held for two beats.",
    "Two open D strings again, then the ending of bar 1: fret 2 of the high E hammered on to fret 3.",
    "The open A string with fret 1 of the B string, then fret 1 of the B string alone. Two beats each.",
    "Two notes together, held for the whole bar: fret 5 of the A string and fret 4 of the D string. That is D with F# above it.",
]

# Where each line of the lesson's tab comes up on screen.
LINES = [("Bars 1 to 3", 193), ("Bars 4 to 6", 201), ("Bar 7", 208), ("Main lick", 211)]

def check():
    assert len(BARS) == 69 and len(BAR_NOTES) == len(PRE_INTRO)
    assert [n for a, b, _ in SECTIONS for n in range(a, b + 1)] == list(range(1, len(BARS) + 1))
    before = {}
    for n, bar in enumerate(BARS, 1):
        assert sum(st.ticks for st in bar.steps) == WHOLE, f"bar {n}: wrong duration"
        assert all(0 < at < WHOLE and name for at, name in bar.changes)
        for st in bar.steps:
            assert st.ticks > 0 and (not st.tech or st.tech in TECHNIQUES)
            assert st.pick in ("", "down", "up")
            assert st.notes or not (st.tech or st.pick), f"bar {n}: marking on a rest"
            frets = {s: f for s, f, _ in st.notes}
            assert len(frets) == len(st.notes), f"bar {n}: two notes on one string"
            for string, fret, written in st.notes:
                assert string in STRINGS and 0 <= fret <= 24
                assert note_name(sounding(string, fret) + 12) == written, f"bar {n}: {written} at {string}/{fret}"
            if st.tech in ("hammer", "pull", "slide"):
                string, fret, _ = st.notes[0]
                assert string in before and before[string] != fret, f"bar {n}: disconnected slur"
                if st.tech != "slide":
                    assert (fret > before[string]) == (st.tech == "hammer")
            before = frets


def vocal_beats(lines, first, last):
    beats = [[] for _ in range(4 * len(BARS))]
    previous_end = (first - 1) * WHOLE
    for bar, line, spans in lines:
        words = line.split()
        assert first <= bar <= last and len(words) == len(spans), line
        for word, (start, end) in zip(words, spans):
            start += (bar - 1) * WHOLE
            end += (bar - 1) * WHOLE
            assert previous_end <= start < end <= last * WHOLE, (bar, word)
            place_syllable(beats, start, end, word)
            previous_end = end
    return beats


def recording_link(seconds, label):
    return f'<a href="{LYRIC_VIDEO}&amp;t={seconds}s">{label} · {mmss(seconds)} ↗</a>'


def verse_picker():
    options = []
    recordings = []
    for number, (_, seconds) in enumerate(VERSES, 1):
        options.append(f'<option value="{number}">Verse {number}</option>')
        hidden = '' if number == 1 else ' hidden'
        link = recording_link(seconds, f'Listen to verse {number}')
        recordings.append(f'<span data-verse="{number}"{hidden}>{link}</span>')
    return (f'<div class="verse-picker"><label for="lyric-verse">Lyrics</label>'
            f'<select id="lyric-verse">{"".join(options)}</select>{"".join(recordings)}</div>')


def page():
    timelines = [timeline(bar, BARS[i-1].steps[-1] if i else None) for i, bar in enumerate(BARS)]
    lyrics = [""] * len(BARS)
    verses = [vocal_beats(lines, 24, 39) for lines, _ in VERSES]
    for i in range(23, 39):
        rows = "".join(lyric_underlay(i, beats[4*i:4*i+4], verse=n)
                       for n, beats in enumerate(verses, 1))
        if rows:
            lyrics[i] = f'<span class="verse-lyrics" id="bar-lyrics-{i}">{rows}</span>'
    chorus = vocal_beats(CHORUS, 40, 61)
    for i in range(39, 61):
        lyrics[i] = lyric_underlay(i, chorus[4*i:4*i+4])
    passages = []
    for start, end, title in SECTIONS:
        bars = "\n".join(bar_button(i, BARS[i], timelines[i], lyrics=lyrics[i])
                         for i in range(start-1, end))
        listen = ""
        if start == 24:
            listen = verse_picker()
        elif start == 40:
            listen = f'<p class="recording">{recording_link(61, "Listen to the chorus")}</p>'
        passages.append(f'<section class="passage" aria-labelledby="section-{start}">'
                        f'{passage_heading(start, end, title)}{listen}<div class="tab">{bars}</div></section>')
    notes = "".join(
        f'<li><span class="n">Bar {i+1}</span><span class="c">{bar.chord}</span><span>{escape(text)}</span></li>'
        for i, (bar, text) in enumerate(zip(PRE_INTRO, BAR_NOTES)))
    links = "".join(
        f'<a class="watch" href="{yt(t).replace("&", "&amp;")}">{PLAY_ICON}<span>{label} at <b>{mmss(t)}</b></span></a>'
        for label, t in LINES)
    js = (ASSETS / "player.js").read_text(encoding="utf-8")
    payload = json.dumps(dict(beat=QUARTER, ringBars=len(PRE_INTRO), bars=timelines,
                              hasLyrics=True, settingsPath="../pre-intro/"), separators=(",", ":"))
    drills = ((1, 3, "First three bars"), (4, 7, "Pre-intro ending"))
    bridge_lyrics = "<br>".join(escape(line) for line in BRIDGE)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Gild the Lily · Interactive guitar tab</title>
<style>{(ASSETS / "songbook.css").read_text(encoding="utf-8")}
{(ASSETS / "vocals.css").read_text(encoding="utf-8")}
.reading-key, .recording, .verse-picker {{ color: var(--muted); font-size: .94rem; margin-block: .65rem; }}
.verse-picker {{ display: flex; flex-wrap: wrap; align-items: center; gap: .5rem; }}
.verse-picker select {{ padding: .35rem; background: var(--paper); border: 1px solid var(--line); border-radius: 5px; }}
.verse-lyrics {{ width: 100%; }}
.bridge-lyrics {{ font: 1.12rem/1.6 var(--display); }}
.vocal-score {{ --vocal-beats: 4; }}
@media print {{ .recording, .verse-picker a {{ display: none; }} }}
</style>
</head>
<body>
<nav class="breadcrumb" aria-label="Song navigation"><a href="../../index.html">Setlist</a><span aria-hidden="true"> / </span><a href="../index.html">Chord guide</a></nav>
<main>
<header class="top">
  <div><p class="artist">Billy Strings</p><h1>Gild the Lily</h1></div>
  <p class="meta">69 bars · Standard tuning · 4/4</p>
</header>
<p class="reading-key">Choose a verse at <a href="#section-24">bar 24</a>. Sing the words as they light up under the tab. A dash carries the last word across a beat.</p>
<div class="practice vocal-score" role="region" aria-label="Interactive tablature with vocal cues">
  {practice_controls(72, SECTIONS, "Whole score", drills=drills)}
  {"".join(passages)}
</div>

<section aria-labelledby="h-bridge">
  <h2 id="h-bridge">Bridge</h2>
  <p class="note">After the second chorus, sing these lines over the <a href="../index.html#bridge-chords">bridge chords</a>. {recording_link(166, "Listen to the bridge")}</p>
  <p class="bridge-lyrics">{bridge_lyrics}</p>
</section>

<section aria-labelledby="h-read">
  <h2 id="h-read">Reading the tab</h2>
  <dl class="facts">
    <div><dt>Strings &amp; frets</dt><dd>High E is on top. Numbers are frets. Play stacked numbers together.</dd></div>
    <div><dt>Timing</dt><dd>The blocks below the count show duration. Dashed blocks mark rests. Count eighths below the staff and three equal notes on beat 3 of bar 38.</dd></div>
    <div><dt>Picking</dt><dd>Π is a downstroke and V is an upstroke. H means hammer-on and P means pull-off.</dd></div>
    <div><dt>Expression</dt><dd>An arrow shows a slide. Vib. means vibrato. For a ½ bend, raise the pitch one semitone.</dd></div>
  </dl>
  <p class="note">In bar 39, play fret 12 on the G string for a thirty-second note, then slide to fret 9 for a dotted sixteenth. Land on fret 7 on the “and” of beat 2.</p>
  <details><summary>Playing notes for the pre-intro</summary><ol class="bars">{notes}</ol>
    <p class="note">The chord names above bars 1–7 are inferred from the notes. Chord changes from bar 8 onward follow the score.</p>
  </details>
</section>

<section aria-labelledby="h-watch">
  <h2 id="h-watch">See it played</h2>
  <p>B-RoM’s video lesson shows the pre-intro and the start of the main lick.</p>
  <div class="linkrow">{links}</div>
</section>
<footer class="source">
  <p>Tab from B-RoM’s five-page <i>Intro &amp; more</i> arrangement of <i>Gild the Lily</i> by Billy Strings. The player synthesizes the written guitar part. Chord names over rests show the harmony.</p>
  <p><a href="https://www.e-chords.com/chords/billy-strings/gild-the-lily">Chord-and-lyric chart</a></p>
</footer>
</main>
<script id="score-data" type="application/json">{payload}</script>
<script>{js}</script>
</body>
</html>
'''


if __name__ == "__main__":
    check()
    out = Path(__file__).with_name("index.html")
    out.write_text(page(), encoding="utf-8")
    print(f"Checked {len(BARS)} bars and wrote {out.name}.")
