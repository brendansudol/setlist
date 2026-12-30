#!/usr/bin/env python3
"""Build the interactive sheet from the tab, captions and chord boxes."""
import json
import sys
from dataclasses import replace
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from practice.notation import ASSETS, EIGHTH, LOOP_ICON, QUARTER, WHOLE
from practice.notation import bar_button, practice_controls, section_range, timeline
from chords import LIVE_SHAPE, SHAPES, guide
from lyrics import underlays
from score import BARS, BPM, CAPO, SECTIONS

WIDTH = 360
VIDEO = "https://www.youtube.com/watch?v=A0KxhiF1RkU"
DRILLS = (
    (2, 5, "Intro picking"),
    (12, 15, "First bass taps"),
    (21, 23, "Chorus with pickup"),
    (45, 47, "Bsus2 into the bridge"),
    (61, 63, "Key change"),
    (69, 72, "Two-string slides"),
)


def sound(bar, events, previous):
    changes = dict(bar.changes)
    shape = bar.chord or "Em"  # The video shows Em during the opening rest.
    for j, (step, event) in enumerate(zip(bar.steps, events)):
        at = event["at"]
        shape = changes.get(at, shape)
        event["shape"] = shape
        if step.ties:
            assert at == 0 and set(step.ties) <= set(previous.notes + previous.ties)
            event["release"] = sorted(set(range(1, 7)) - dict(step.ties).keys())
        elif at == 0 or at in changes:
            event["cut"] = True
        elif any(f == "x" for _, f in step.notes):
            # A thumb slap kills the bass. Let the melody ring over it.
            event["release"] = [s for s, _ in step.notes]

        if step.tech == "roll":
            event["strum"] = "down"
            event["notes"].sort(reverse=True)
        elif step.tech == "slide from above":
            event.update(tech="slide in", slideOffset=2)
        elif step.tech in ("slide", "hammer", "pull"):
            before = {s: f for s, f in previous.notes if f != "x"}
            moves = {s: f - before[s] for s, f in step.notes if f != "x" and s in before}
            assert moves and all(moves.values()), (step, previous)
            if step.tech == "slide":
                # Bend only the moving voices, even when an open bass or a
                # muted hit shares their landing. Both notes can slide at once.
                events[j-1]["slideBy"] = moves
                del event["slideOffset"], event["tech"]
                event["velocity"] = 0.55
            else:
                assert all((delta > 0) == (step.tech == "hammer") for delta in moves.values())
            if any(f == "x" for _, f in step.notes):
                event.update(tech="mute", velocity=0.55)
        previous = step


def prepare_score():
    assert len(BARS) == 89
    assert [n for a, b, _ in SECTIONS for n in range(a, b+1)] == list(range(1, len(BARS)+1))
    bars, first_use = [], {}
    previous = None
    for i, bar in enumerate(BARS):
        events = timeline(bar, previous, capo=CAPO, width=WIDTH, strummed=True)
        assert events[-1]["at"] + events[-1]["dur"] == WHOLE
        assert all(tick in {e["at"] for e in events} for tick, _ in bar.changes)
        assert all(st.ticks > 0 and all(1 <= s <= 6 for s, _ in st.notes) for st in bar.steps)
        for _, key in ((0, bar.chord), *bar.changes):
            if key:
                first_use.setdefault(key, i+1)

        sound(bar, events, previous)
        previous = bar.steps[-1]
        bars.append(events)
    assert first_use.keys() == SHAPES.keys()

    buttons = []
    for i, lyrics in enumerate(underlays(bars, CAPO, WIDTH)):
        bar, events = BARS[i], bars[i]
        # The printed names are the same for all three D grips.
        printed = replace(bar, chord=SHAPES[bar.chord]["name"] if bar.chord else "",
                          changes=tuple((at, SHAPES[key]["name"]) for at, key in bar.changes))
        buttons.append(bar_button(i, printed, events, lyrics=lyrics, meter="4/4" if i == 0 else "",
                                  sixteenths=any(e["at"] % EIGHTH == EIGHTH // 2 for e in events)))
    return bars, buttons, first_use


def passage(first, last, name, buttons):
    seconds = int((first - 1) * 4 * 60 / BPM)
    stamp = f"{seconds // 60}:{seconds % 60:02}"
    title = escape(name)
    tempo = '<span class="tempo-mark">♩ = 90</span>' if first == 86 else ""
    return f'''<section class="passage" aria-labelledby="section-{first}">
  <div class="passage-head">
    <h2 id="section-{first}">{title}</h2>{tempo}
    <a class="stamp" href="{VIDEO}&amp;t={seconds}s" target="_blank" rel="noopener"
       aria-label="Watch {title} at {stamp} on YouTube">{stamp} ↗</a>
    <button type="button" class="section-loop" data-loop="{first}-{last}" aria-label="Loop {title}">
      {LOOP_ICON}{section_range(first, last)}</button>
  </div>
  <div class="tab">{"".join(buttons[first-1:last])}</div>
</section>'''


def page():
    bars, buttons, first_use = prepare_score()
    tempos = [BPM if n < 86 else 90 for n in range(1, len(bars)+1)]
    score = dict(beat=QUARTER, ringBars=len(bars), sustainBeats=11, hasLyrics=True,
                 tempos=tempos, bars=bars, allLabel="Whole song")
    controls = practice_controls(BPM, SECTIONS, "Whole song", drills=DRILLS,
                                 count_in=False, accessory=LIVE_SHAPE)
    buttons[0] += '''<div class="pick-tip"><strong>Start on bar 2.</strong>
      Bar 1 gives you four clicks. Tap a bar to loop it, or choose <b>Mark phrase</b> to loop several.
      <a href="#playing">How to read the tab</a></div>'''
    styles = "\n".join(p.read_text(encoding="utf-8") for p in
                       (ASSETS / "songbook.css", ASSETS / "vocals.css", HERE / "sheet.css"))
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>I Want It That Way · Backstreet Boys · Interactive guitar tab</title>
<meta name="description" content="Practice Kenneth Acoustic’s fingerstyle arrangement with a playable 89-bar tab, lyrics, chord fingerings and phrase loops.">
<style>{styles}</style>
</head>
<body>
<nav class="breadcrumb" aria-label="Song navigation"><a href="../index.html">Setlist</a></nav>
<main>
<header class="top">
  <div><p class="artist">Backstreet Boys</p><h1>I Want It That Way</h1></div>
  <p class="meta">89 bars · Standard tuning · Capo {CAPO}</p>
</header>
<div class="practice vocal-score" role="region" aria-label="Fingerstyle tab with chord fingerings and lyrics">
  {controls}
  {"".join(passage(*section, buttons) for section in SECTIONS)}
</div>
<section id="playing" aria-labelledby="reading">
  <h2 id="reading">Playing the tab</h2>
  <dl class="facts">
    <div><dt>Capo at 2</dt><dd>Count from the capo. Pluck stacked notes together. At a wavy line, roll from bass to treble. Π means a downstroke and V an upstroke.</dd></div>
    <div><dt>Bass taps</dt><dd>At <a href="#bar-13">bar 13</a>, tap the strings marked x with your thumb. When a fret is stacked above x, pick the melody at the same time.</dd></div>
    <div><dt>H, P and slides</dt><dd>Hammer on at H and pull off at P. Slide up at ↗ and down at ↘. In <a href="#bar-70">bar 70</a>, move the G and B fingers together and slide back.</dd></div>
    <div><dt>Last chord</dt><dd>Slow to 90 bpm in <a href="#section-86">the outro</a>. Let the A shape ring through bars 88 and 89. Parentheses mean the notes are still sounding.</dd></div>
  </dl>
</section>
<footer class="source">
  <p>Fingerstyle arrangement by <a href="{VIDEO}">Kenneth Acoustic</a>. Section times open the performance on YouTube.
  Words light up with the melody notes. A dash carries a word into the next bar.
  The word placements are inferred from the instrumental performance.</p>
</footer>
{guide(first_use)}
</main>
<script id="score-data" type="application/json">{json.dumps(score, separators=(",", ":"))}</script>
<script>{(ASSETS / "player.js").read_text(encoding="utf-8")}</script>
<script>{(HERE / "fingerings.js").read_text(encoding="utf-8")}</script>
</body>
</html>
'''


if __name__ == "__main__":
    (HERE / "index.html").write_text(page(), encoding="utf-8")
