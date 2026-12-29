"""Shared guitar-tab notation, SVG rendering and score timing."""
from dataclasses import dataclass
from html import escape
from pathlib import Path

WHOLE, HALF, QUARTER, EIGHTH = 96, 48, 24, 12
TRIPLET = 8  # three eighth-note triplets in one quarter


@dataclass(frozen=True)
class Step:
    ticks: int
    notes: tuple = ()
    tech: str = ""
    pick: str = ""
    ties: tuple = ()  # Frets still sounding from the preceding bar.
    ghosts: tuple = ()  # Strings brushed lightly on this attack.


def hit(ticks, *notes, tech="", pick=""):
    return Step(ticks, notes, tech, pick)


@dataclass(frozen=True)
class Bar:
    chord: str
    steps: tuple
    # Additional chord changes, measured in ticks from the start of this bar.
    changes: tuple = ()

# Strings are numbered the way guitarists number them: 1 is the high E.
# (letter drawn at the start of a row, spoken name, MIDI note of the open string)
STRINGS = {
    1: ("e", "high E", 64),
    2: ("B", "B", 59),
    3: ("G", "G", 55),
    4: ("D", "D", 50),
    5: ("A", "A", 45),
    6: ("E", "low E", 40),
}

NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
COUNT = ["1", "&", "2", "&", "3", "&", "4", "&"]
COUNT_SPOKEN = ["beat 1", "the and of 1", "beat 2", "the and of 2",
                "beat 3", "the and of 3", "beat 4", "the and of 4"]


def note_name(midi):
    return f"{NOTE_NAMES[midi % 12]}{midi // 12 - 1}"


def sounding(string, fret):
    return STRINGS[string][2] + fret


TECHNIQUES = {
    "hammer": "hammer on", "pull": "pull off", "bend": "bend up a half step",
    "slide": "slide from the previous fret", "slide in": "slide in from below",
    "slide up": "slide up to the next shape", "slide out": "slide down and off",
    "vibrato": "vibrato", "mute": "muted stroke", "staccato": "play short",
    "roll": "roll from bass to treble", "slide from above": "slide in from above",
}


W, H = 270, 155
X0 = 30
Y0, GAP = 40, 13
COUNT_Y = 133


def y_of(string):
    return Y0 + (string - 1) * GAP


def timeline(bar, previous, *, capo=0, width=W, strummed=False):
    # Guarantee space for two-digit frets even in the thirty-second-note slide.
    span = width - 9 - X0
    duration = sum(st.ticks for st in bar.steps)
    widths = [max(20, st.ticks * span / duration) for st in bar.steps]
    scale = span / sum(widths)
    events, at, x = [], 0, X0
    for st, step_width in zip(bar.steps, widths):
        end = x + step_width * scale
        event = dict(at=at, dur=st.ticks, x=round(x, 2), endX=round(end, 2),
                     notes=[[s, sounding(s, f) + capo] for s, f, *_ in st.notes if f != "x"])
        if st.tech:
            event["tech"] = st.tech
        if st.ties:
            event["ties"] = [[s, sounding(s, f) + capo] for s, f in st.ties if f != "x"]
        if st.ghosts:
            event["ghosts"] = st.ghosts
        if st.tech == "slide":
            string, fret, *_ = st.notes[0]
            event["slideOffset"] = next(f - fret for s, f, *_ in previous.notes if s == string)
        if strummed and st.pick and len(event["notes"]) > 1:
            event["strum"] = st.pick
            event["notes"].sort(reverse=st.pick == "down")
        events.append(event)
        at, x, previous = at + st.ticks, end, st
    return events


def x_at(events, tick):
    for e in events:
        if e["at"] <= tick < e["at"] + e["dur"]:
            return e["x"] + (e["endX"] - e["x"]) * (tick - e["at"]) / e["dur"]
    return events[-1]["endX"]


def bar_svg(i, bar, events, sixteenths, meter="", triplet_grid=False):
    width = round(events[-1]["endX"]) + 9
    # X follows each column's share of the bar. Keep the frets and strings
    # at reading size as the two-column score reflows onto a phone.
    def pct(x):
        return f"{100 * x / width:.3f}%"

    o = [f'<svg width="100%" height="{H}" data-width="{width}" aria-hidden="true" focusable="false">']
    duration = events[-1]["at"] + events[-1]["dur"]
    for tick in range(0, duration, QUARTER):
        x = pct(x_at(events, tick))
        o.append(f'<line class="guide" x1="{x}" y1="33" x2="{x}" y2="120"/>')
    for string, (label, _, _) in STRINGS.items():
        y = y_of(string)
        o.append(f'<line class="sl" x1="15" y1="{y}" x2="100%" y2="{y}"/>'
                 f'<text class="slab" x="2" y="{y+3}">{label}</text>')
    if meter:
        o.append(f'<text class="slab" x="2" y="28">{escape(meter)}</text>')
    o.append(f'<text class="bn" x="99%" y="{28 if meter else 15}" text-anchor="end">{i + 1:02}</text>')
    for tick, chord in ((0, bar.chord), *bar.changes):
        if chord:
            x = pct(x_at(events, tick)) if tick else "2"
            o.append(f'<text class="ch" x="{x}" y="15">{escape(chord.replace("#", "♯"))}</text>')

    o.append(f'<line class="cursor" x1="{pct(X0)}" y1="33" x2="{pct(X0)}" y2="111"/>')
    for j, (st, e) in enumerate(zip(bar.steps, events)):
        x, end = e["x"], e["endX"]
        o.append(f'<g class="step" data-step="{j}">')
        rest = not (st.notes or st.ties)
        block_class = "rhythm-block rest" if rest else "rhythm-block"
        o.append(f'<rect class="{block_class}" x="{pct(x)}" y="{COUNT_Y+8}" '
                 f'width="{pct(end-x-3)}" height="7" rx="2"/>')
        for string, fret, *_ in (*st.notes, *st.ties):
            y = y_of(string)
            label = f"({fret})" if (string, fret) in st.ties or string in st.ghosts else str(fret)
            o.append(f'<text class="fr" x="{pct(x)}" y="{y+4}">{label}</text>')
        if rest:
            label = "4-beat rest" if st.ticks == WHOLE else "rest"
            if st.tech == "mute":
                label = "mute"
            o.append(f'<text class="rest-label" x="{pct((x+end)/2)}" y="74.5">{label}</text>')
        if st.tech in ("hammer", "pull"):
            x1, x2 = events[j-1]["x"] + 1, x - 1
            mid = (x1 + x2) / 2
            for string, fret, *_ in st.notes:
                # The moving voice can land together with a bass note or a slap.
                if fret == "x" or not any(s == string and f != "x" for s, f, *_ in bar.steps[j-1].notes):
                    continue
                y = y_of(string) - 8
                o.append(f'<svg x="{pct(x1)}" y="{y-10}" width="{pct(x2-x1)}" height="11" '
                         f'viewBox="0 0 100 11" preserveAspectRatio="none"><path class="slur" '
                         f'vector-effect="non-scaling-stroke" d="M0 10 Q50 1 100 10"/></svg>'
                         f'<text class="tech" x="{pct(mid)}" y="{y-6}">{st.tech[0].upper()}</text>')
        elif st.tech == "roll":
            top = min(y_of(s) for s, *_ in st.notes) - 5
            bottom = max(y_of(s) for s, *_ in st.notes) + 5
            wave = "q4 3 0 6t0 6" * round((bottom - top) / 12)
            o.append(f'<svg x="{pct(x)}" y="{top}" width="1" height="1" overflow="visible">'
                     f'<path class="slur" d="M-10 0{wave}"/></svg>')
        elif st.tech == "slide" and events[j-1].get("slideBy"):
            # Show each moving string when the bass stays put or a pair
            # slides together. The fret numbers mask the ends of the line.
            start = events[j-1]["x"]
            slides = events[j-1]["slideBy"]
            for string, delta in slides.items():
                y = y_of(string)
                rise = 4 if delta > 0 else -4
                o.append(f'<line class="slur" x1="{pct(start + (x-start)*.24)}" y1="{y+rise}" '
                         f'x2="{pct(x - (x-start)*.24)}" y2="{y-rise}"/>')
            arrow = "↗" if next(iter(slides.values())) > 0 else "↘"
            o.append(f'<text class="tech" x="{pct((start+x)/2)}" y="28">{arrow}</text>')
        elif st.tech and st.tech != "mute":
            if st.tech == "slide":
                fret = st.notes[0][1]
                arrow = "↗" if e["slideOffset"] < 0 else "↘"
                mark = f'{fret + e["slideOffset"]}{arrow}{fret}'
            else:
                mark = {"slide in": "sl. ↗", "slide up": "sl. ↗", "slide out": "sl. ↘",
                        "vibrato": "vib.", "bend": "½ bend", "staccato": "•",
                        "slide from above": "sl. ↘"}[st.tech]
            o.append(f'<text class="tech" x="{pct(x)}" y="28">{mark}</text>')
        if st.pick:
            path = "M-3 3v-6h6v6" if st.pick == "down" else "M-3 -3l3 6 3-6"
            o.append(f'<svg x="{pct(x)}" y="116" overflow="visible" width="1" height="1">'
                     f'<path class="pick" d="{path}"/></svg>')
        o.append('</g>')

    hits = {e["at"] for e in events if e["notes"] or e.get("tech") == "mute"}
    counts = [(k * EIGHTH, label) for k, label in enumerate(COUNT) if k * EIGHTH < duration]
    if triplet_grid:
        counts = [(tick, (str(tick // QUARTER + 1), "trip", "let")[tick % QUARTER // TRIPLET])
                  for tick in range(0, duration, TRIPLET)]
    if sixteenths:
        counts.extend((at, "e" if at % QUARTER == 6 else "a") for at in range(6, duration, EIGHTH))
    for st, e in zip(bar.steps, events):
        if not triplet_grid and st.ticks == TRIPLET and e["at"] % QUARTER == 0:
            at = e["at"]
            counts.remove((at + EIGHTH, "&"))
            counts.extend([(at + TRIPLET, "trip"), (at + 2 * TRIPLET, "let")])
    for tick, label in sorted(counts):
        cls = "cnt hit" if tick in hits else "cnt"
        o.append(f'<text class="{cls}" x="{pct(x_at(events,tick))}" y="{COUNT_Y}">{escape(label)}</text>')
    o.append('</svg>')
    return "".join(o)


def count_spoken(at):
    if at % EIGHTH == 0:
        return COUNT_SPOKEN[at // EIGHTH]
    beat, offset = divmod(at, QUARTER)
    if offset in (TRIPLET, 2 * TRIPLET):
        return f"triplet {offset // TRIPLET + 1} of beat {beat + 1}"
    if offset in (6, 18):
        return f"the {'e' if offset == 6 else 'a'} of beat {beat + 1}"
    if offset == 9:
        return f"a thirty-second before the and of beat {beat + 1}"
    if offset == 15:
        return f"a thirty-second after the and of beat {beat + 1}"
    if offset == 21:
        return f"the last thirty-second of beat {beat + 1}"
    return f"a thirty-second after beat {beat + 1}"


def describe_fret(fret):
    if fret == "x":
        return "muted"
    return "open" if fret == 0 else f"fret {fret}"


def bar_description(i, bar, events, meter):
    parts = [f"Bar {i+1}. " + (bar.chord + "." if bar.chord else "")]
    if meter:
        parts.append(f"{meter} time.")
    for tick, chord in bar.changes:
        parts.append(f"{chord} on {count_spoken(tick)}.")
    for st, e in zip(bar.steps, events):
        notes = " with ".join(f"{STRINGS[s][1]} string {describe_fret(f)}" + (" lightly" if s in st.ghosts else "")
                              for s, f, *_ in st.notes)
        markings = [TECHNIQUES[st.tech]] if st.tech else []
        if st.pick:
            markings.append(st.pick + "stroke")
        if st.ties:
            markings.append("hold " + " and ".join(f"{STRINGS[s][1]} string {describe_fret(f)}" for s, f in st.ties))
        actions = ([notes] if notes else []) + markings
        parts.append(", ".join([count_spoken(e["at"]).capitalize(), *(actions or ["rest"])]) + ".")
    return escape(" ".join(parts))


def bar_button(i, bar, events, *, sixteenths=False, lyrics="", meter="", triplet_grid=False,
               patterns=None):
    descriptions = f"bar-words-{i}" + (f" bar-lyrics-{i}" if lyrics else "")
    if patterns:
        # Keep a single loop target and lyric track while the notation changes.
        views = []
        for key, (version, attacks) in patterns.items():
            hidden = "" if not views else " hidden"
            views.append(f'<span data-pattern="{escape(key)}"{hidden}>'
                         f'{bar_svg(i, version, attacks, sixteenths, meter, triplet_grid)}'
                         f'<span class="sr">{bar_description(i, version, attacks, meter)}</span></span>')
        body = f'<span class="bar-patterns" id="bar-words-{i}">{"".join(views)}</span>{lyrics}'
    else:
        body = (f'{bar_svg(i, bar, events, sixteenths, meter, triplet_grid)}{lyrics}'
                f'<span class="sr" id="bar-words-{i}">{bar_description(i, bar, events, meter)}</span>')
    return (f'<button type="button" class="bar" data-bar="{i}" aria-pressed="false" '
            f'aria-label="Loop bar {i+1}" aria-describedby="{descriptions}">{body}</button>')


def icon(paths, cls=""):
    return (f'<svg class="ico {cls}" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
            f'{paths}</svg>')


PLAY_ICON = icon('<path d="M6 3.5 21 12 6 20.5z"/>', "ico-play")
PAUSE_ICON = icon('<path d="M7 4h3v16H7zM15 4h3v16h-3z"/>', "ico-pause")
RESTART_ICON = icon('<path d="M4 4v16M20 4 7 12l13 8z"/>')
LOOP_ICON = icon('<path d="m5 3-3 3 3 3M2 6h12a4 4 0 0 1 4 4v2m1 9 3-3-3-3m3 3H10a4 4 0 0 1-4-4v-2"/>')
SETTINGS_ICON = icon('<path d="M3 7h3m6 0h9M3 17h9m6 0h3"/><circle cx="9" cy="7" r="3"/><circle cx="15" cy="17" r="3"/>')
SECTIONS_ICON = icon('<path d="M3 6h17M3 12h11M3 18h7"/>', "ico-sections")


def section_range(first, last):
    return f"{first:02}" if first == last else f"{first:02}–{last:02}"


def passage_heading(first, last, name):
    return (f'<div class="passage-head"><h2 id="section-{first}">{escape(name)}</h2>'
            f'<button type="button" class="section-loop" data-loop="{first}-{last}" '
            f'aria-label="Loop {escape(name)}">{LOOP_ICON}{section_range(first, last)}</button></div>')


def practice_controls(bpm, sections, whole_label, *, drills=(), tuning=False, unit="Bar", patterns=(),
                      capo_options=(), variation_label="", count_in=True, accessory=""):
    total = sections[-1][1]
    presets = [f'<option value="1-{total}">{escape(whole_label)}</option>']
    jumps = []
    for first, last, name in sections:
        measures = section_range(first, last)
        presets.append(f'<option value="{first}-{last}" data-anchor="section-{first}">'
                       f'{escape(name)} · {measures}</option>')
        jumps.append(f'<button type="button" data-jump="section-{first}"><span>{escape(name)}</span>'
                     f'<small>{measures}</small></button>')
    if drills:
        options = ''.join(f'<option value="{a}-{b}">{escape(name)} · {section_range(a, b)}</option>'
                          for a, b, name in drills)
        presets.append(f'<optgroup label="Practice phrases">{options}</optgroup>')
    tuning_control = ('''<label>Playback tuning <select id="tuning"><option value="0">Standard · lesson</option>
      <option value="-1">Half-step down · recording</option></select></label>''' if tuning else "")
    if capo_options:
        # The score is already pitched at the first capo position.
        base = capo_options[0][0]
        options = ''.join(f'<option value="{fret - base}">{escape(name)}</option>'
                          for fret, name in capo_options)
        tuning_control = f'<label>Playback capo <select id="tuning">{options}</select></label>'
    pattern_control = ""
    if patterns:
        options = "".join(f'<option value="{escape(key)}">{escape(name)}</option>' for key, name in patterns)
        pattern_control = f'<select id="pattern" aria-label="Playing pattern">{options}</select>'
    if variation_label:
        pattern_control += (f'<label class="variation-toggle"><input type="checkbox" id="variations">'
                            f'{escape(variation_label)}</label>')
        jumps.insert(0, f'<button type="button" data-jump="variation-guide">{escape(variation_label)}</button>')
    return f'''<div class="controls" role="group" aria-label="Practice player">
    <div class="transport">
      <button type="button" class="go" id="go" aria-keyshortcuts="Space">{PLAY_ICON}{PAUSE_ICON}<span id="go-text">Play</span></button>
      <button type="button" class="restart" id="restart" aria-label="Restart loop" title="Restart loop">{RESTART_ICON}</button>
      <span class="position" id="position">{escape(unit)} 01 / {total}</span>{pattern_control}
      <details class="settings-menu"><summary id="settings-toggle" aria-label="Tempo and playback settings"><span id="tempo-summary">{bpm} bpm</span>{SETTINGS_ICON}</summary>
        <div class="popup settings" id="settings">
          <label class="tempo"><span>Tempo</span><output id="tempo-out" for="tempo">{bpm} bpm</output><input type="range" id="tempo" min="40" max="130" value="{bpm}"></label>
          <label class="check"><input type="checkbox" id="click" checked> Metronome</label>
          <label class="check"><input type="checkbox" id="count-in"{' checked' if count_in else ''}> Four-click count-in</label>{tuning_control}
          <label>Practice loop <select id="loop">{''.join(presets)}</select></label>
        </div>
      </details>
    </div>
    <div class="loop-row">
      <span class="loop-badge">{LOOP_ICON}<span id="range-name">Whole score</span></span>
      <button type="button" class="ink-link" id="select-bars" aria-pressed="false">Mark phrase</button>
      <button type="button" class="ink-link" id="clear-loop" hidden>Clear</button>
      <details class="sections-menu"><summary aria-label="Jump to a section"><span>Sections</span>{SECTIONS_ICON}
        <svg class="ico chevron" viewBox="0 0 24 24" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></summary>
        <div class="popup contents">{''.join(jumps)}</div>
      </details>
    </div>
    <p class="selection-status" id="selection-status" role="status"></p>{accessory}
  </div>'''


ASSETS = Path(__file__).resolve().parent
