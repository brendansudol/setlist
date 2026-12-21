#!/usr/bin/env python3
"""Build the standalone Danny's Song tab and its two-voice playback timeline."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from practice.notation import ASSETS, QUARTER, WHOLE, bar_button, passage_heading, practice_controls, timeline
from score import BARS, BPM, SECTIONS, SONG_ORDER

# Rests in the upper staff while the bass keeps playing. Barline releases
# are handled separately so a printed tie can continue from the preceding bar.
UPPER_RESTS = {10: (8,), 11: (8, 12), 12: (8,), 13: (6, 8), 14: (8,), 16: (8,),
               18: (8,), 22: (8,), 26: (8,), 27: (8,), 28: (8,), 29: (8,),
               30: (8,), 31: (8,), 32: (8,), 34: (8,), 36: (8,)}


def bass_attack(number, slot, step):
    if number <= 16:
        return slot % 2 == 0
    if number in (17, 33):
        return True
    if step.tech == "hammer":
        return True
    # Quarter-note bass in the strummed passages, with a few eighth-note walks.
    return slot % 4 == 0 or (number in (21, 25) and slot == 14) or (number == 37 and slot == 10)


def prepare_score():
    assert len(BARS) == 38 and set(SONG_ORDER) == set(range(1, 39))
    assert [i for a, b, _ in SECTIONS for i in range(a, b+1)] == list(range(1, 39))
    active = {}  # string -> (fret, "bass" or "upper")
    timelines = []
    for number, bar in enumerate(BARS, 1):
        assert sum(step.ticks for step in bar.steps) == WHOLE, number
        events = timeline(bar, None, width=382, strummed=True)
        for step, event in zip(bar.steps, events):
            slot = event["at"] // 6
            frets = dict(step.notes)
            for string, fret in step.ties:
                assert slot == 0 and string in active and active[string][0] == fret, number
            bass = max(frets) if frets and bass_attack(number, slot, step) else None
            voices = {s: "bass" if s == bass else "upper" for s in frets}
            if step.tech == "hammer":
                assert bass in active and active[bass][0] < frets[bass], number
            replaced = set(voices.values())
            if slot in UPPER_RESTS.get(number, ()):
                replaced.add("upper")
            if slot == 0:
                release = set(range(1, 7)) - dict(step.ties).keys()
            else:
                release = {s for s, (_, voice) in active.items() if voice in replaced}
            release.update(frets)
            for s in release:
                active.pop(s, None)
            active.update({s: (fret, voices[s]) for s, fret in frets.items()})
            event["release"] = sorted(release)
        timelines.append(events)
    return timelines


def page():
    timelines = prepare_score()
    passages = []
    for first, last, name in SECTIONS:
        buttons = ''.join(bar_button(i, BARS[i], timelines[i], sixteenths=True)
                          for i in range(first - 1, last))
        if first == last == 1:
            buttons += ('<aside class="pick-tip"><strong>The picking hand</strong>'
                        '<p>Count “1 e &amp; a”. Play D with your thumb, B with your index, '
                        'G with your thumb, then high e with your middle. Repeat on each beat.</p></aside>')
        passages.append(f'<section class="passage" aria-labelledby="section-{first}">'
                        f'{passage_heading(first, last, name)}<div class="tab">{buttons}</div></section>')

    payload = json.dumps(dict(beat=QUARTER, bars=timelines, order=[i-1 for i in SONG_ORDER],
                              sustainBeats=5), separators=(",", ":"))
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Danny’s Song · Interactive guitar tab</title>
<style>{(ASSETS / "songbook.css").read_text(encoding="utf-8")}</style>
</head>
<body>
<nav class="breadcrumb" aria-label="Song navigation"><a href="../../">Setlist</a><span aria-hidden="true"> / </span><a href="../">Lesson notes</a><span aria-hidden="true"> / </span><a href="../chords.html">Chord practice</a></nav>
<main>
<header class="top">
  <div><p class="artist">Loggins &amp; Messina</p><h1>Danny’s Song</h1></div>
  <p class="meta">38 bars · Standard tuning · No capo · 4/4</p>
</header>
<div class="practice" role="region" aria-label="Interactive tablature">
  {practice_controls(BPM, SECTIONS, "Whole song · with repeats")}
  {''.join(passages)}
</div>
<section aria-labelledby="playing">
  <h2 id="playing">Playing the arrangement</h2>
  <dl class="facts">
    <div><dt>Bass and melody</dt><dd>Listen for the alternating bass beneath the picked melody. In the strummed verse, the bass keeps time while the upper strings supply the offbeats.</dd></div>
    <div><dt>Tied notes</dt><dd>Let a fret in parentheses keep ringing across the barline. The final D is struck on beat 4 of bar 37 and held through bar 38.</dd></div>
    <div><dt>Strumming</dt><dd>Follow the bass with light brushes across the stacked frets. Π and V suggest downstrokes and upstrokes. H marks a hammer-on.</dd></div>
  </dl>
  <p class="note">Whole-song playback follows the lesson form. Play the intro once, bars 2–17 twice, and bars 18–33 twice. Return to 18–21 for the instrumental verse, then finish with 34–38. The numbers above the tab match the PDF.</p>
</section>
<footer class="source"><p>Tab from the Jerry’s Guitar Bar lesson for <i>Danny’s Song</i>. <a href="../">Chord shapes, picking patterns and lesson timestamps</a></p></footer>
</main>
<script id="score-data" type="application/json">{payload}</script>
<script>{(ASSETS / "player.js").read_text(encoding="utf-8")}</script>
</body>
</html>
'''


if __name__ == "__main__":
    out = Path(__file__).with_name("index.html")
    out.write_text(page(), encoding="utf-8")
    print(f"Checked {len(BARS)} bars and wrote {out.name}.")
