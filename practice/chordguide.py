"""Playable chord diagrams for the shared practice player."""
from html import escape

from .chordbox import chordbox
from .notation import QUARTER, STRINGS

FINGERS = ("open", "index", "middle", "ring", "pinky")
LABELS = [STRINGS[s][0] for s in range(6, 0, -1)]


def diagram(chord):
    return chordbox(chord, LABELS, capo=False)


def beat_strip(patterns, beats):
    """Align each pattern's attacks with one cursor, in score ticks."""
    width = beats * QUARTER
    strips = []
    for pattern, events in patterns.items():
        assert events[-1]["at"] + events[-1]["dur"] == width
        marks = []
        for event in events:
            event["x"] = event["at"]
            event["endX"] = event["at"] + event["dur"]
            x = 100 * event["at"] / width
            length = 100 * event["dur"] / width
            strings = " ".join(f"s{s}" for s, _ in event["notes"])
            marks.append(f'<rect class="step {strings}" x="{x:g}%" y="5" width="{length:g}%" height="4"/>')
        strip = "".join(marks)
        if pattern:
            strip = f'<g data-pattern="{escape(pattern)}">{strip}</g>'
        strips.append(strip)
    ticks = ''.join(f'<line x1="{100*i/beats:g}%" x2="{100*i/beats:g}%" y1="4" y2="10"/>'
                    for i in range(1, beats))
    return f'''<svg class="beats" width="100%" height="14" data-width="{width}" aria-hidden="true">
{"".join(strips)}{ticks}<line class="cursor" x1="0" x2="0" y1="1" y2="13"/></svg>'''


def shape_button(number, chord, patterns, *, beats=4, unit="bar"):
    codes, placements = [], []
    for string, (fret, finger) in enumerate(zip(chord["frets"], chord["fingers"])):
        if fret is None:
            continue
        s = 6 - string
        codes.append(f'<span class="s{s}">{STRINGS[s][0]}{fret}</span>')
        where = f"fret {fret} with {FINGERS[finger]}" if fret else "open"
        placements.append(f"{STRINGS[s][1]} {where}")
    name = escape(chord["name"])
    duration = ""
    if unit == "shape":
        count = "1 beat" if beats == 1 else f"{beats} beats"
        duration = f'<span class="duration">{count}</span>'
        placements.insert(0, count)
    return f'''<button type="button" class="bar" aria-pressed="false" aria-label="Loop {unit} {number}, {name}"
 aria-describedby="grip-{number}">
<span class="number" aria-hidden="true">{number:02}</span><span class="chord-name">{name}</span>{duration}
{diagram(chord)}
<span class="frets">{" ".join(codes)}</span>
{beat_strip(patterns, beats)}
<span class="sr" id="grip-{number}">{", ".join(placements)}.</span></button>'''
