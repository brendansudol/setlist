#!/usr/bin/env python3
"""Build the playable Acoustic Academy lesson sheet and chord guide."""
import json
import sys
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from practice.chordguide import FINGERS, diagram
from practice.lesson import video_dock
from practice.notation import ASSETS, EIGHTH, LOOP_ICON, QUARTER, STRINGS, WHOLE
from practice.notation import bar_button, practice_controls, section_range, timeline
import chords
from score import BPM, CHAPTERS, SOURCE, TRIPLET_MELODY, VIDEO_ID


def fingering_guide():
    cards = []
    for bar, grip in chords.MAIN_GRIPS:
        lines = []
        for (string, fret), finger in zip(bar.steps[0].notes, grip):
            placement = f'fret {fret}, {FINGERS[finger]}' if fret else 'open'
            lines.append(f'<li><b>{STRINGS[string][1]}</b> {placement}</li>')
        box = diagram(chords.chord_data(bar, grip))
        cards.append(f'<div class="grip">{box}<div><h3>{bar.chord}</h3>'
                     f'<ul>{"".join(lines)}</ul></div></div>')
    return f'''<section class="finger-guide" id="fingerings" aria-labelledby="fingering-title">
<h2 id="fingering-title">Chord fingerings</h2>
<p><a href="chords.html">Practice the chord shapes and progressions →</a></p>
<p>These suggested grips use the strings in the tab. On each dot, <b>1</b> means index, <b>2</b> middle,
<b>3</b> ring and <b>4</b> pinky. An open circle means pluck the open string. Skip strings marked ×.</p>
<div class="grip-grid">{''.join(cards)}</div>
<h3>Moving between shapes</h3>
<p><a href="#opening">Opening chords</a> · For D to A, move both fingertips one string toward the bass, staying at fret 2.
For Eadd9 to Bm, leave your pinky on the D string at fret 4. Move your index to A2 and add your middle finger on B3.</p>
<p><a href="#picking">Picking patterns</a> · For the D shape with the bass at A5, put your pinky on A5, ring on D4 and index on G2.
Keep that index in place as the bass changes to open D. On the high E string use middle at fret 2, ring at 4 and pinky at 5.</p>
<p><a href="#closing">Closing variations</a> · For the descent over low E, keep your ring finger on D6.
Play high E frets 7, 5 and 4 with pinky, middle and index. Release this grip when the bass pattern changes.</p>
<p><b>Picking hand</b> · Try the opening D with thumb on open D, index on G and ring on high E. Pluck all three together.
For A, use thumb on open A, index on D and middle on B.</p></section>'''


def lesson_link(passage, seconds, label=None):
    stamp = f"{seconds // 60}:{seconds % 60:02}"
    name = escape(passage.name)
    return (f'<a href="{SOURCE}&amp;t={seconds}s" data-t="{seconds}" data-part="{name}" '
            f'aria-label="Watch {name} at {stamp}">{escape(label or stamp)}</a>')


def prepare_score():
    chapters, sections, bars, visits = [], [], [], []
    tuplet_durations = dict(zip(TRIPLET_MELODY[1:], (64, 80)))
    for anchor, title, passages in CHAPTERS:
        figures = []
        for passage in passages:
            first = len(bars) + 1
            buttons = []
            previous = None
            for bar in passage.bars:
                duration = sum(st.ticks for st in bar.steps)
                triplets = bar in tuplet_durations
                assert duration == tuplet_durations.get(bar, WHOLE)
                events = timeline(bar, previous, width=260)
                for step, event in zip(bar.steps, events):
                    assert step.ticks > 0
                    assert all(s in STRINGS and 0 <= f <= 24 for s, f in step.notes)
                    if step.ties:
                        assert previous and set(step.ties) <= set(previous.notes)
                        event["release"] = []  # Hold the open B through its printed tie.
                    elif event["at"] == 0:
                        event["cut"] = True
                    previous = step
                buttons.append(bar_button(len(bars), bar, events, triplet_grid=triplets,
                                          sixteenths=not triplets and any(e["at"] % EIGHTH for e in events)))
                bars.append(events)
            last = len(bars)
            sections.append((first, last, passage.name))
            visits.extend((seconds, first, last) for seconds in passage.times)
            links = ' <span aria-hidden="true">·</span> '.join(lesson_link(passage, t) for t in passage.times)
            figures.append(f'''<article class="figure" aria-labelledby="section-{first}">
<header class="figure-head"><div><h3 id="section-{first}">{escape(passage.name)}</h3>
<p class="timestamps">Lesson {links}</p></div>
<button type="button" class="section-loop" data-loop="{first}-{last}" aria-label="Loop {escape(passage.name)}">
{LOOP_ICON}<span>{section_range(first, last)}</span></button></header>
<div class="tab" data-length="{len(buttons)}">{"".join(buttons)}</div></article>''')
        chapters.append(f'<section class="chapter" id="{anchor}" aria-labelledby="{anchor}-title">'
                        f'<h2 id="{anchor}-title">{escape(title)}</h2>{"".join(figures)}</section>')
    assert len(bars) == 51 and len(sections) == 13 and len({t for t, _, _ in visits}) == len(visits) == 20
    order = [i for _, first, last in sorted(visits) for i in range(first - 1, last)]
    assert len(order) == 78 and set(order) == set(range(len(bars)))
    return chapters, sections, bars, order


SHORT_TITLES = ("Opening chords", "Picking patterns", "Closing variations")


def document(title, description, other_page, byline, body, bars, all_label, *, order=None, extra_css=()):
    payload = json.dumps(dict(beat=QUARTER, bars=bars, order=order, ringBars=len(bars),
                              allLabel=all_label), separators=(",", ":"))
    jumps = [lesson_link(passages[0], passages[0].times[0], short)
             for (_, _, passages), short in zip(CHAPTERS, SHORT_TITLES)]
    styles = '\n'.join(path.read_text(encoding="utf-8") for path in
                       (ASSETS / "songbook.css", ASSETS / "lesson-player.css", HERE / "sheet.css", *extra_css))
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>To Build a Home · {escape(title)}</title>
<meta name="description" content="{escape(description)}">
<style>{styles}</style></head><body>
{video_dock(VIDEO_ID, "Acoustic Academy guitar lesson", jumps)}
<nav class="breadcrumb" aria-label="Song navigation"><a href="../">← Setlist</a>{other_page}<a href="tab.pdf">Original PDF ↗</a></nav>
<main><header class="mast"><p class="artist">The Cinematic Orchestra</p><h1>To Build a Home</h1>
<p class="byline">{byline}</p></header>
{body}
</main>
<script id="score-data" type="application/json">{payload}</script>
<script>
// Folder links need an explicit index when opened without a web server.
if (location.protocol === 'file:') {{
  for (const link of document.links) {{
    if (link.protocol === 'file:' && link.pathname.endsWith('/')) link.pathname += 'index.html';
  }}
}}
</script>
<script>{(ASSETS / "player.js").read_text(encoding="utf-8")}</script>
<script>{(ASSETS / "lesson-player.js").read_text(encoding="utf-8")}</script>
</body></html>
'''


def page():
    chapters, sections, bars, order = prepare_score()
    toc = ''.join(f'<a href="#{anchor}">{short}</a>' for (anchor, _, _), short in zip(CHAPTERS, SHORT_TITLES))
    body = f'''<nav class="chapter-links" aria-label="Sheet contents"><a href="#fingerings">Chord fingerings</a>{toc}</nav>
<div class="practice" role="region" aria-label="Interactive tablature">
{practice_controls(BPM, sections, "Lesson order · with repeats")}{''.join(chapters)}</div>
{fingering_guide()}
<footer class="source"><h2>Playing the sheet</h2>
<p>Pluck stacked frets together. The blocks under the strings show how long each step lasts.
In “The tied open B,” let the note ring through the parenthesized 0.</p>
<p>Playback uses standard tuning and starts at {BPM} bpm for practice. Repeated passages share one tab.
Choose <b>Lesson order</b> to play the repeats as they appear in the PDF, or select a timestamp to hear the instructor’s phrasing.</p>
<p><a href="tab.pdf">Original three-page tab</a> · <a href="{SOURCE}">Acoustic Academy video lesson</a></p></footer>'''
    return document("Guitar practice sheet",
                    "Play the Acoustic Academy arrangement of To Build a Home. Loop the chord shapes, picking patterns "
                    "and closing melody, or watch each passage in the lesson.",
                    '<a href="chords.html">Chord guide</a>',
                    f'Fingerstyle arrangement from <a href="{SOURCE}">Acoustic Academy</a>',
                    body, bars, "Lesson order", order=order)


def chord_page():
    body, bars = chords.guide(lesson_link)
    return document("Chord shapes & progressions",
                    "Practice the guitar shapes for To Build a Home with playable chord diagrams, "
                    "slow loops and fingering tips for Acoustic Academy’s fingerstyle lesson.",
                    '<a href="./">Interactive tab</a>',
                    '<strong>Chord shapes &amp; progressions</strong> <span>Standard tuning · No capo</span>',
                    body, bars, "All changes", extra_css=(ASSETS / "chord-guide.css",))


if __name__ == "__main__":
    (HERE / "index.html").write_text(page(), encoding="utf-8")
    (HERE / "chords.html").write_text(chord_page(), encoding="utf-8")
