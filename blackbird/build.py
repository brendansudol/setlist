#!/usr/bin/env python3
"""Validate the transcription and build the standalone Blackbird practice sheet."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from practice.notation import ASSETS, QUARTER, STRINGS, bar_button, passage_heading, practice_controls, timeline
from lyrics import underlay
from score import BARS, METER_CHANGES, SECTIONS, TEMPO_CHANGES

WIDTH = 384


def prepare_score():
    assert len(BARS) == 59
    assert [n for a, b, _ in SECTIONS for n in range(a, b + 1)] == list(range(1, 60))
    meter, bpm = METER_CHANGES[1], TEMPO_CHANGES[1]
    bars, tempos, buttons = [], [], []
    ringing = {}
    for number, bar in enumerate(BARS, 1):
        meter = METER_CHANGES.get(number, meter)
        bpm = TEMPO_CHANGES.get(number, bpm)
        assert sum(st.ticks for st in bar.steps) == meter * QUARTER, f"Bar {number}, expected {meter}/4"
        boundaries = {0, *(at for at, _ in bar.changes)}
        events = timeline(bar, None, width=WIDTH, strummed=True)
        for step, event in zip(bar.steps, events):
            frets = dict(step.notes)
            if step.ties:
                assert event["at"] == 0 and all(ringing.get(s) == f for s, f in step.ties)
                event["release"] = sorted(STRINGS.keys() - dict(step.ties).keys())
            elif event["at"] in boundaries or not frets or (1, "x") in step.notes:
                event["cut"] = True
            if event.get("cut"):
                ringing.clear()
            for string in event.get("release", ()):
                ringing.pop(string, None)
            ringing.update(frets)
            if step.tech == "slide up":
                # Both fretted fingers move into the next bar's high G voicing.
                destination = dict(BARS[number].steps[0].notes)
                event["slideBy"] = {s: destination[s] - f for s, f in step.notes}
            elif step.tech == "slide out":
                # Only the direction is printed. Leave the open G at concert pitch.
                event["slideBy"] = {s: -2 for s, f in step.notes if f > 0}
        bars.append(events)
        tempos.append(bpm)
        buttons.append(bar_button(number - 1, bar, events, meter=f"{meter}/4",
                                  sixteenths=any(e["at"] % (QUARTER // 2) for e in events),
                                  lyrics=underlay(number, meter, WIDTH)))
    return bars, tempos, buttons


def page():
    bars, tempos, buttons = prepare_score()
    passages = [
        f'<section class="passage" aria-labelledby="section-{first}">'
        f'{passage_heading(first, last, name)}<div class="tab">{"".join(buttons[first-1:last])}</div></section>'
        for first, last, name in SECTIONS
    ]
    payload = json.dumps(dict(beat=QUARTER, ringBars=len(bars), sustainBeats=6, hasLyrics=True,
                              tempos=tempos, bars=bars), separators=(",", ":"))
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Blackbird · Interactive guitar tab</title>
<style>{(ASSETS / "songbook.css").read_text(encoding="utf-8")}
{(ASSETS / "vocals.css").read_text(encoding="utf-8")}
.bar .ch {{ font-size: 12px; }}
.bar {{ container-type: inline-size; }}
@container (max-width: 310px) {{
  .fr {{ font-size: 12px; letter-spacing: -.05em; }}
}}
</style>
</head>
<body>
<nav class="breadcrumb" aria-label="Song navigation"><a href="../index.html">Setlist</a></nav>
<main>
<header class="top">
  <div><p class="artist">The Beatles</p><h1>Blackbird</h1></div>
  <p class="meta">59 bars · Standard tuning · No capo</p>
</header>
<div class="practice vocal-score" role="region" aria-label="Interactive guitar tab with lyric cues">
  {practice_controls(tempos[0], SECTIONS, "Whole song")}
  {"".join(passages)}
</div>
<section aria-labelledby="playing">
  <h2 id="playing">Playing the tab</h2>
  <dl class="facts">
    <div><dt>Thumb and index</dt><dd>Pluck the bass with your thumb and brush the upper strings with your index. Play stacked frets together. Π marks a downstroke and V an upstroke.</dd></div>
    <div><dt>Moving shapes</dt><dd>Slide the two fretted notes up to the high G shape where you see ↗. At ↘, slide the fretted notes back down. Let the open G ring through the brushes.</dd></div>
    <div><dt>Light and held notes</dt><dd>Brush parenthesized frets lightly within a phrase. In bars 43 and 59, the parentheses carry the previous notes across the barline. Keep the high E muted at the final x.</dd></div>
    <div><dt>Counting</dt><dd>The meter above each staff gives the beats in that bar. Playback starts at 93 bpm and lifts to 95 in bars 21–33 and 39–44. The tempo control scales both speeds together.</dd></div>
  </dl>
</section>
<footer class="source"><p><a href="tab.pdf">Open the original seven-page tab (PDF)</a> for the printed accents, dynamics and phrasing.</p></footer>
</main>
<script id="score-data" type="application/json">{payload}</script>
<script>{(ASSETS / "player.js").read_text(encoding="utf-8")}</script>
</body>
</html>
'''


if __name__ == "__main__":
    Path(__file__).with_name("index.html").write_text(page(), encoding="utf-8")
