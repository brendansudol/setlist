"""Chord changes to practice alongside the Acoustic Academy tab."""
from html import escape

from practice.chordbox import chordbox
from practice.notation import Bar, LOOP_ICON, STRINGS, WHOLE, hit, practice_controls, timeline
from score import CHAPTERS, CLOSING, D_WALK, HIGH_A, HIGH_D, LOW_D, LOWER_ENDING, MOVING_BASS
from score import OPEN_A, OPEN_E, OPENING, OVER_A, SOURCE

FINGERS = ("open", "index", "middle", "ring", "pinky")
LABELS = [STRINGS[s][0] for s in range(6, 0, -1)]

# Finger assignments follow the played strings from low E to high e.
MAIN_GRIPS = ((OPENING[0], (0, 1, 2)), (OPENING[1], (0, 1, 2)),
              (OPENING[2], (0, 4, 1)), (OPENING[3], (1, 4, 2)),
              (OPENING[4], (0, 1, 0)), (CLOSING[-1], (0, 2, 3, 1)))
D, A, ADD9, BM, SUS2, E = MAIN_GRIPS


def notes_in(steps):
    """Collapse repeated plucks of the same string and fret into one dot."""
    notes = sorted({note for step in steps for note in step.notes}, reverse=True)
    assert len(notes) == len(dict(notes)), "A diagram can show only one fret per string"
    return notes


def hold(name, steps, fingers):
    """Practice the hand position for four beats before adding the melody."""
    return Bar(name, (hit(WHOLE, *notes_in(steps)),)), fingers


def diagram(bar, fingers):
    notes = notes_in(bar.steps)
    assert len(notes) == len(fingers)
    frets, numbers = [None] * 6, [None] * 6
    for (string, fret), finger in zip(notes, fingers):
        assert (fret == 0) == (finger == 0) and finger in range(5)
        frets[6 - string], numbers[6 - string] = fret, finger
    return chordbox(dict(name=bar.chord, frets=frets, fingers=numbers), LABELS, capo=False)


# The first row keeps the separate open B in the last Eadd9. Later rows
# isolate the changes, leaving the runs and repeated bars to the full tab.
OPENING_GRIPS = (D, A, ADD9, BM, SUS2, A, (OPENING[-1], (0, 4, 1, 0)))
DMAJ7 = hold("Dmaj7", D_WALK.steps, (0, 1, 2))
AADD9 = hold("Aadd9", LOWER_ENDING[2].steps[:1], (0, 1, 4, 2))
PICKING = (
    (Bar("Low D", LOW_D.steps), (4, 3, 1)),
    (Bar("High D", HIGH_D.steps), D[1]),
    (Bar("A bass", OVER_A.steps), (0, 1, 3)),
    (Bar("D bass", HIGH_A.steps), (0, 1, 4)),
    (Bar("A bass", OPEN_A.steps), (0, 1, 0)),
    (Bar("E bass", OPEN_E.steps), (0, 1, 0)),
)
FINISH = (hold("D bass", MOVING_BASS[0].steps, (0, 1, 4)),
          hold("F♯ bass", MOVING_BASS[2].steps, (3, 1, 4)),
          hold("E5", CLOSING[0].steps, (0, 1, 0)), A, E)


def shape_button(number, bar, fingers, events):
    """Give the shared player a beat strip beneath each chord diagram."""
    assert sum(step.ticks for step in bar.steps) == WHOLE
    codes, placements = [], []
    for (string, fret), finger in zip(notes_in(bar.steps), fingers):
        codes.append(f'<span class="s{string}">{STRINGS[string][0]}{fret}</span>')
        where = f"fret {fret} with {FINGERS[finger]}" if fret else "open"
        placements.append(f"{STRINGS[string][1]} {where}")

    # Use score ticks as the cursor coordinates. The strip spans one whole bar.
    marks = []
    for step, event in zip(bar.steps, events):
        event["x"] = event["at"]
        event["endX"] = event["at"] + event["dur"]
        x = 100 * event["at"] / WHOLE
        length = 100 * event["dur"] / WHOLE
        strings = " ".join(f"s{s}" for s, _ in step.notes)
        marks.append(f'<rect class="step {strings}" x="{x:g}%" y="5" width="{length:g}%" height="4"/>')
    ticks = ''.join(f'<line x1="{x}%" x2="{x}%" y1="4" y2="10"/>' for x in (25, 50, 75))
    return f'''<button type="button" class="bar" aria-pressed="false" aria-label="Loop bar {number}, {bar.chord}"
 aria-describedby="grip-{number}">
<span class="number" aria-hidden="true">{number:02}</span><span class="chord-name">{bar.chord}</span>
{diagram(bar, fingers)}
<span class="frets">{" ".join(codes)}</span>
<svg class="beats" width="100%" height="14" data-width="{WHOLE}" aria-hidden="true">
{"".join(marks)}{ticks}<line class="cursor" x1="0" x2="0" y1="1" y2="13"/></svg>
<span class="sr" id="grip-{number}">{", ".join(placements)}.</span></button>'''


def guide(lesson_link):
    sections, bars, drills = [], [], []
    tab_starts = {}
    first = 1
    for _, _, passages in CHAPTERS:
        for passage in passages:
            tab_starts[passage] = first
            first += len(passage.bars)

    opening, picking, closing = (chapter[2] for chapter in CHAPTERS)

    def links(passage, label="Full tab"):
        return (f'<span class="reference"><a href="./#section-{tab_starts[passage]}" '
                f'aria-label="{escape(label)} · {escape(passage.name)}">{escape(label)}</a> · '
                f'Lesson {lesson_link(passage, passage.times[0])}</span>')

    def change(start):
        name = " → ".join(bar.chord for bar, _ in OPENING_GRIPS[start-1:start+1])
        drills.append((start, start + 1, name))
        return (f'<button type="button" class="section-loop pair" data-loop="{start}-{start+1}" '
                f'aria-label="Loop {name}">{LOOP_ICON}{name}</button>')

    def exercise(title, grips, instruction, notes, *, compact=False):
        first = len(bars) + 1
        buttons = []
        for bar, fingers in grips:
            events = timeline(bar, None)
            events[0]["cut"] = True
            bars.append(events)
            buttons.append(shape_button(len(bars), bar, fingers, events))
        last = len(bars)
        sections.append((first, last, title))
        sequence = " → ".join(bar.chord for bar, _ in grips)
        return f'''<section class="exercise{' compact' if compact else ''}" aria-labelledby="section-{first}">
<header><h2 id="section-{first}">{title}</h2>
<p class="sequence">{sequence}</p>
<button type="button" class="section-loop" data-loop="{first}-{last}" aria-label="Loop {title}">
{LOOP_ICON}Loop {first}–{last}</button></header>
<p class="instruction">{instruction}</p>
<div class="changes" data-length="{len(grips)}">{"".join(buttons)}</div>
<div class="tips">{notes}</div></section>'''

    intro = exercise("Opening chords", OPENING_GRIPS,
        'Pluck the marked strings together every four beats. For the last Eadd9, pick low E, B, D and G one beat each. '
        f'<span class="refs">{links(opening[0])}</span>',
        f'''<p>{change(1)}Move both fingers one string toward the bass. Stay at fret 2. Your thumb moves from open D to open A.</p>
<p>{change(3)}Keep your pinky on D4. Move your index from G1 to A2, then land your middle finger on B3. You can skip the barre.</p>
<p>{change(4)}Lift your middle finger and pinky. Move your index to G2. Let both the D and high e strings ring open.</p>''')

    tied = exercise("The open B ending", (BM, DMAJ7, A, ADD9),
        'Play the four shapes once each. Then add the melody on the B string.',
        f'''<p><b>Bm → Dmaj7</b>After Bm, play open D with G2. Add B2 for the C♯ in this partial Dmaj7. Keep your middle finger on B2 as your index moves to D2 for A.</p>
<p>On A, play B2 → B0 → B2 → B0. Let the last open B ring through beat four.</p>
<p class="refs">{links(opening[3])}</p>''', compact=True)

    lower = exercise("The lower ending", (BM, DMAJ7, AADD9, ADD9),
        'Repeat the change, this time adding one finger to A.',
        f'''<p><b>Dmaj7 → Aadd9</b>Keep your middle finger on B2. Move your index to D2 and put your pinky on G4. That’s the same B you played on the open string.</p>
<p>In the tab, play G4 again on beat three, then G2 on beat four. Move your pinky to D4 for Eadd9.</p>
<p class="refs">{links(opening[4])}</p>''', compact=True)

    patterns = exercise("Changing bass", PICKING,
        'Pinch the lowest and highest marked strings on beat one. Pick the middle string on every “&amp;” and the top string on beats two, three and four. Play each box twice in the full tab.',
        f'''<p><b>Two ways to play D</b>Keep your index on G2. Release A5 and D4, then add your middle finger on high e2.
<span class="refs">{links(picking[0])}</span></p>
<p><b>High e at 4 and 5</b>Keep G2 down. Use your ring finger for e4 over open A, then your pinky for e5 over open D.
<span class="refs">{links(picking[1])}</span></p>
<p><b>Open high e</b>Lift your pinky. As the bass drops from A to low E, slide your index from G2 to G1.
<span class="refs">{links(picking[2])}</span></p>''')

    finish = exercise("Back to E", FINISH,
        'Slow the final changes down to one pinch per shape. Add the bass walk once you can land the last E cleanly.',
        f'''<p><b>D → F♯ in the bass</b>Hold G2 and e5. Put your ring finger on D4. Only the bass note changes.
<span class="refs">{links(closing[3])}</span></p>
<p><b>E5 → A</b>Leave your index on D2. Move your thumb from low E to A and add your middle finger on B2.</p>
<p><b>Walk into E</b>After A, pick low E0, D2, D4 and G2, one per beat. Finish with the four low strings together.
<span class="refs">{links(closing[4])}</span></p>''')

    return f'''<div class="key">
<p><b>1</b> Index <b>2</b> Middle <b>3</b> Ring <b>4</b> Pinky</p>
<p>○ Open &nbsp; × Skip &nbsp; G2 = G string, fret 2 &nbsp; E = low &nbsp; e = high</p>
</div>
<div class="practice" role="region" aria-label="Chord exercises">
{practice_controls(60, sections, "All changes", drills=drills)}
{intro}
<aside class="bridge"><h3>Add the opening melody</h3>
<p>Start with D → A → Eadd9. On D, play e2, e0, B2, then either open high e or B5. Both endings sound the same E.</p>
<p class="refs">{links(opening[1], "Triplets")} &nbsp; · &nbsp; {links(opening[2], "Fret 5")}</p></aside>
{tied}{lower}{patterns}
<aside class="bridge"><h3>Move up the neck</h3>
<p>Play the 4–2–0 fill on high e over D. After the reach to fret 10, come back to e5. For the descent over low E, hold D6 with your ring finger and play e7, e5, e4 with pinky, middle, index.</p>
<p class="refs">{links(closing[0], "4–2–0 fill")} &nbsp; · &nbsp; {links(closing[1], "Fret 10")} &nbsp; · &nbsp; {links(closing[2], "Descent")}</p></aside>
{finish}
</div>
<footer class="source"><h2>Practicing the changes</h2>
<p>Tap a shape or a pair of chords to loop it, then press <b>Play</b>. The highlighted labels show which strings to pick.
For a longer loop, choose <b>Mark phrase</b> and tap the first and last shapes.</p>
<p>These exercises follow <a href="{SOURCE}">Acoustic Academy’s lesson</a>. Fingerings are suggestions. The guide numbers its practice bars separately. Use the <a href="./">interactive tab</a> for the original rhythms, fills and repeats.</p></footer>''', bars
