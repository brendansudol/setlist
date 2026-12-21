"""Practice the changes from the Danny's Song lesson map."""
import json
from html import escape
from pathlib import Path

from practice.chordguide import shape_button
from practice.notation import ASSETS, Bar, LOOP_ICON, QUARTER, hit, practice_controls, timeline

PATTERNS = (("strum", "Strum"), ("pick", "Travis pick"), ("bass", "Bass only"))


def accompaniments(chord, beats, downbeat, d_pick):
    """Use a steady four-note picking exercise, leaving melody fills to the tab."""
    strings = {6 - i: f for i, f in enumerate(chord["frets"]) if f is not None}
    bass = max(strings)
    if chord["id"] == "d":
        pick = [s for s, _ in d_pick]
    elif chord["id"] == "c":
        pick = (5, 3, 4, 1)
    elif chord["id"] == "g":
        pick = (6, 2, 4, 3)
    else:
        pick = (bass, 3, 4, 2)

    def play(ticks, selection, stroke=""):
        return hit(ticks, *((s, strings[s]) for s in selection), pick=stroke)

    parts = {
        "strum": (play(QUARTER * beats, strings, "down"),),
        "pick": tuple(play(QUARTER // 4, (s,)) for s in pick) * beats,
        "bass": (play(QUARTER, (bass,)),) * beats,
    }
    patterns = {}
    for key, steps in parts.items():
        events = timeline(Bar(chord["name"], steps), None, strummed=True)
        events[0].update(cut=True, downbeat=downbeat)
        patterns[key] = events
    return patterns


def progression(changes, chords):
    """Use a barline between measures and arrows inside a measure."""
    beat = 0
    parts = []
    for cid, beats in changes:
        if parts:
            parts.append(" → " if beat % 4 else " │ ")
        parts.append(chords[cid]["name"].replace("#", "♯"))
        beat += beats
    assert beat % 4 == 0
    return "".join(parts)


def chord_page(chords, intro, verse, chorus, outro, d_pick):
    # Split the chorus at its three G entries. The strummed chorus uses
    # the second line twice and never plays D/A.
    starts = [i for i, (cid, _) in enumerate(chorus) if cid == "g"]
    assert len(starts) == 3 and starts[0] == 0
    _, second, third = starts
    lines = (intro + verse, chorus[:second], chorus[second:third], chorus[third:], outro)
    sections, drills, rows, ranges = [], [], [], []
    scores = {key: [] for key, _ in PATTERNS}
    for changes in lines:
        first = len(scores["strum"]) + 1
        buttons = []
        beat = 0
        for cid, beats in changes:
            chord = chords[cid]
            patterns = accompaniments(chord, beats, beat % 4 == 0, d_pick)
            for key, events in patterns.items():
                scores[key].append(events)
            buttons.append(shape_button(first + len(buttons), chord, patterns, beats=beats, unit="shape"))
            beat += beats
        ranges.append(list(range(first - 1, first - 1 + len(changes))))
        rows.append("".join(buttons))
    # The numbered drills and tips below refer to these particular changes.
    assert [len(line) for line in lines] == [6, 6, 5, 7, 6]

    def drill(first, last, title):
        drills.append((first, last, title))
        return (f'<button class="section-loop pair" type="button" data-loop="{first}-{last}" '
                f'aria-label="Loop {escape(title)}, shapes {first}–{last}">{LOOP_ICON}{escape(title)}</button>')

    def exercise(title, instruction, tips):
        i = len(sections)
        first, last = ranges[i][0] + 1, ranges[i][-1] + 1
        sections.append((first, last, title))
        return f'''<section class="exercise" aria-labelledby="section-{first}">
<header><h2 id="section-{first}">{escape(title)}</h2>
<p class="sequence">{progression(lines[i], chords)}</p>
<button type="button" class="section-loop" data-loop="{first}-{last}" aria-label="Loop {escape(title)}">
{LOOP_ICON}Loop {first}–{last}</button></header>
<p class="instruction">{instruction}</p>
<div class="changes" data-length="{len(lines[i])}">{rows[i]}</div>
<div class="tips">{tips}</div></section>'''

    start = exercise("Intro & verse",
        'Hold the first D for four beats. Play shapes 2–6 twice per verse. Tap any shape to loop it, then press <b>Play</b>.',
        f'''<p>{drill(2, 3, "D → C")}Play D on beat one and C on beat three. Move your ring finger from B3 to A3 and let both the G and high e strings ring open.</p>
<p>{drill(3, 4, "C → Bm")}Lay your index across fret 2 from A to high e. Add middle on B3, ring on D4 and pinky on G4. Check the two ends of the barre first.</p>
<p>{drill(4, 6, "Bm → E → A")}Release the barre and move your ring finger down the D string to fret 2 for E. For A, line up index, middle and ring at fret 2 on D, G and B.</p>''')

    walk = exercise("Chorus · walk down",
        'Give G and A two beats each. Then change on every beat. Try <b>Bass only</b> to hear D, C♯, B and A descend.',
        f'''<p>{drill(7, 8, "G → A")}Start G on low E3. For A, lift off the two lowest strings and aim your thumb at open A.</p>
<p>{drill(9, 10, "D → D/C♯")}Keep the D triangle in place. Reach your pinky to fret 4 on the A string. If the stretch is hard, practice just the bass first.</p>
<p>{drill(9, 12, "Four-beat walk")}Play open D, then frets 4, 2 and 0 on A. For D/A, return to your D triangle and let open A sound underneath it.</p>''')

    hold = exercise("Chorus · hold Bm",
        'This time, stop the walk on Bm. Keep the barre down through beat four. The strummed chorus uses this line twice.',
        f'''<p>{drill(15, 17, "D → D/C♯ → Bm")}Play D on one and D/C♯ on two. Land your index on A2 for Bm on three. Count “four” before lifting it.</p>
<p><b>Picked chorus</b>Play the walk down once and this line once. Listen for the change on beat four in <a href="practice/#bar-11">bar 11</a> and the held Bm in <a href="practice/#bar-13">bar 13</a>.</p>
<p><b>Strummed chorus</b>Repeat the held Bm ending in both <a href="practice/#bar-27">bar 27</a> and <a href="practice/#bar-29">bar 29</a>. The open A bass drops out.</p>''')

    tail = exercise("Chorus · turnaround",
        'Change every two beats for three bars. Hold the last A for a full bar before returning to D.',
        f'''<p>{drill(18, 21, "G → A → D → C")}Play the first pair on beats one and three. Keep the same count for D and C in the next bar.</p>
<p>{drill(22, 24, "Bm → E → A")}Use the last three verse shapes. Give Bm and E only two beats each here. Start A on beat one of the next bar.</p>
<p><b>Add the run</b>In <a href="practice/#bar-17">bar 17</a>, let A ring, then play the open A string on the “&amp;” of three, fret 2 on four and fret 4 on the “&amp;” of four.</p>''')

    finish = exercise("Outro",
        'After one instrumental pass through the verse chords, shorten E and A to two beats each and finish on D.',
        f'''<p>{drill(25, 27, "D → C → Bm")}Use the same first two bars as the verse. Leave enough time to hear all four beats of Bm.</p>
<p>{drill(28, 30, "E → A → D")}Count E for one, two and A for three, four. For D, slide your ring finger from B2 to B3 and start on open D.</p>
<p><b>Let D ring</b>The loop gives the final D four beats. In the <a href="practice/#section-34">full outro</a>, strike D again on beat four of bar 37 and hold it through bar 38.</p>''')

    verse_loop = drill(2, 6, "Verse only")
    chorus_loop = drill(7, 24, "Picked changes")

    # Reuse the visible diagrams for all four passes and the instrumental verse.
    opening, first_line, second_line, last_line, ending = ranges
    intro_ids, verse_ids = opening[:len(intro)], opening[len(intro):]
    picked = verse_ids * 2 + first_line + second_line + last_line
    strummed = verse_ids * 2 + second_line * 2 + last_line
    order = intro_ids + picked * 2 + strummed * 2 + verse_ids + ending
    assert set(order) == set(range(len(scores["strum"])))
    assert all(1 <= first <= last <= len(scores["strum"]) for first, last, _ in drills)
    data = dict(beat=QUARTER, patterns=scores, unit="Shape", order=order,
                allLabel="Song order", ringBars=len(scores["strum"]))
    styles = "\n".join(p.read_text(encoding="utf-8") for p in (
        ASSETS / "songbook.css", ASSETS / "chord-guide.css", Path(__file__).with_name("chords.css")))
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Danny’s Song · Chord shapes &amp; progressions</title>
<meta name="description" content="Practice all eight Danny’s Song guitar shapes with playable diagrams. Loop the verse, the two chorus bass walks and the outro with strums, Travis picking or bass alone.">
<style>{styles}</style></head><body>
<nav class="breadcrumb" aria-label="Song navigation"><a href="../">← Setlist</a><a href="./">Lesson notes</a><a href="practice/">Interactive tab</a></nav>
<main><header class="mast"><p class="artist">Loggins &amp; Messina</p><h1>Danny’s Song</h1>
<p class="byline"><strong>Chord shapes &amp; progressions</strong> <span>Key of D · Standard tuning · No capo</span></p></header>
<div class="key">
<p><b>1</b> Index <b>2</b> Middle <b>3</b> Ring <b>4</b> Pinky</p>
<p>○ Open &nbsp; × Skip &nbsp; A2 = A string, fret 2 &nbsp; E = low &nbsp; e = high</p>
</div>
<div class="practice" role="region" aria-label="Chord exercises">
{practice_controls(60, sections, "Song order · with repeats", drills=drills, unit="Shape", patterns=PATTERNS)}
{start}
<aside class="bridge"><h3>Put the picking back in</h3>
<p>Choose <b>Travis pick</b> and tap the first D. Count “1 e &amp; a” as you play D with your thumb, B with your index, G with your thumb and high e with your middle. Repeat on every beat.</p>
<div class="links">{verse_loop}<a href="practice/#section-1">Intro tab</a>
<a href="practice/#section-2">Picked verse</a><a href="practice/#section-18">Strummed verse</a></div></aside>
{walk}{hold}{tail}
<aside class="bridge"><h3>Play the full chorus</h3>
<p>For the picked chorus, use the two different walks. For the strummed chorus, play the second walk twice. Both finish with the same turnaround.</p>
<div class="links">{chorus_loop}<a href="practice/#section-10">Picked chorus</a>
<a href="practice/#section-26">Strummed chorus</a></div></aside>
{finish}
</div>
<footer class="source"><h2>Practicing the changes</h2>
<p>Tap a shape or a loop, then press <b>Play</b>. For a custom loop, choose <b>Mark phrase</b> and tap its two ends.
The numbers above the diagrams count shapes. Each vertical line in the progression starts a new bar.</p>
<p><b>Song order</b> follows the repeats and both chorus variations. Your selected pattern stays on throughout.
Strum plays one downstroke per shape, Travis pick repeats a four-note pattern on each beat and Bass only plays the lowest note on every beat.</p>
<p>These simplified exercises follow the <a href="./#h-map">Jerry’s Guitar Bar lesson notes</a>. The <a href="./#h-shapes">eight fingerings</a> are suggestions.
Use the <a href="practice/">38-bar tab</a> for the fills and original rhythms at 71 bpm. The <a href="./#h-video">lesson timestamps</a> refer to your own video files.</p></footer>
</main>
<script>
if (location.protocol === 'file:') {{
  for (const link of document.links) {{
    if (link.protocol === 'file:' && link.pathname.endsWith('/')) link.pathname += 'index.html';
  }}
}}
</script>
<script id="score-data" type="application/json">{json.dumps(data, separators=(",", ":"))}</script>
<script>{(ASSETS / "player.js").read_text(encoding="utf-8")}</script>
</body></html>
'''
