"""Word entrances on the melody notes of the supplied fingerstyle tab.

Each cue names an eighth column (zero-based from the given bar), string
and fret. For example, 6D2 is the landing of the first pickup hammer-on,
7G0 is the open G after it, and 13B1 is column 5 in the next bar.
The last number is the release of the line, also in eighths.
"""
from html import escape

from practice.notation import EIGHTH, STRINGS, WHOLE, x_at

FIRE = "6D2 7G0 13B1 14G4"
DESIRE = "6D2 7G0 13B1"
VERSE_END = "6B3 8D2 11D5 14G4 16G2 19G0"
TELL = ("Tell me why", "6B0 7B3 8B3", 10)
TELL_LOW = ("Tell me why", "6D4 7D2 8G0", 10)
DESCENT = "2B3 4B1 6G2 7G0 8D4"
HEAR = ("I never wanna hear you say", "2B3 3B1 5B0 7G0 8G2 11B0", 14)

# Variations after the key change.
FINAL_TELL = ("Tell me why", "6B2 7e0 8e0", 10)
FINAL_TELL_LOW = ("Tell me why", "6G2 7D4 8D4", 10)
FINAL_DESCENT = "2B5 4B3 6B0 7G2 8G1"
FINAL_HEAR = ("I never wanna hear you say", "2B5 4B3 5B2 7G2 8B0 11B2", 15)

LINES = (
    (5, "You are my fire", FIRE, 20),
    (7, "The one desire", DESIRE, 21),
    (9, "Believe when I say", "6D2 13B1 14G4 16D2", 20),
    (11, "I want it that way", "6B3 11D5 14G4 16G2 19G0", 22),
    (13, "But we are two worlds apart", "6D2 7G0 10B0 13B1 14G4 22D2", 28),
    (16, "can't reach to your heart", "5B1 6G4 8G0 11G2 14G4", 18),
    (18, "when you say", "5B1 6G4 8G0", 13),
    (19, "That I want it that way", VERSE_END, 22),

    (21, *TELL), (22, "Ain't nothin' but a heartache", DESCENT, 13),
    (23, *TELL), (24, "Ain't nothing but a mistake", DESCENT, 13),
    (25, *TELL_LOW), (26, *HEAR),
    (28, "I want it that way", "0D2 3D5 6G4 8G2 11G0", 14),

    (29, "Am I your fire?", FIRE, 20),
    (31, "Your one desire", DESIRE, 21),
    (33, "Yes, I know it's too late", "5B0 6B3 7B3 13D2 14G0 16G2", 21),
    (35, "But I want it that way", VERSE_END, 22),

    (37, *TELL), (38, "Ain't nothin' but a heartache", DESCENT, 11),
    # Here and in bar 71 the high response enters on the previous chord.
    (39, "Tell me why", "3e0 6B3 7B3", 10),
    (40, "Ain't nothin' but a mistake", DESCENT, 13),
    (41, *TELL_LOW), (42, *HEAR),
    (44, "I want it that way", "0D2 3D5 6G4 8G4 11G4", 14),

    (46, "Now I can see that we're fallin' apart", "0G0 1G0 2D4 3G0 5G0 6D4 7G0 10D4", 13),
    (47, "From the way that it used to be, yeah", "7D2 7D4 8G0 9G0 10D4 11G0 13B0 15D2 17D2", 21),
    (49, "No matter the distance", "6e0 7e0 9e2 10e0", 14),
    (50, "I want you to know", "7e0 8e3 9e2 10e0 11e0", 14),
    (51, "That deep down inside of me", "6e0 7e0 8e3 9e2 14B3 16B3", 20),
    (53, "You are my fire", "6D2 7G0 11B0 14G4", 21),
    (55, "The one desire", "6D2 7G0 11B0", 21),
    (57, "You are (You are, you are, you are)", "6D2 7G0 14B1 15B3 18e3 19e2 24D2 27D5", 32),
    (61, "Don't wanna hear you say", "1e3 2e3 4e5 6e3 8e5", 11),

    (62, "Ain't nothin' but a heartache", "3e5 5B3 7D0 8B0 11B2", 15),
    (64, "Ain't nothin' but a mistake", "0e0 3e0 6G2 7G2 8B0", 15),
    (66, "I never wanna hear you say (Oh, yeah)", "0e0 3e0 5G2 6G2 7G2 8B0 11B2 13B3", 16),
    (68, "I want it that way", "2B2 5B2 7B2 8B0 11G2", 14),

    (69, *FINAL_TELL),
    (70, "Ain't nothin' but a heartache", FINAL_DESCENT, 11),
    (71, "Tell me why", "3e2 6B5 7e0", 10),
    (72, "Ain't nothin' but a mistake", FINAL_DESCENT, 13),
    (73, *FINAL_TELL_LOW), (74, *FINAL_HEAR),
    (76, "I want it that way", "0B2 3G2 6B2 8B0 11G2", 14),
    (77, *FINAL_TELL),
    (78, "Ain't nothin' but a heartache", "2B5 4B3 5B2 6B0 7e5", 15),
    (80, "Ain't nothin' but a mistake", FINAL_DESCENT, 13),
    (81, *FINAL_TELL_LOW), (82, *FINAL_HEAR),
    (84, "I want it that way", "0D4 3G2 6B2 8B0 11G2", 14),
    (85, "'cause I want it that way", "6D2 8D4 11G2 14B2 16B0 20G2", 40),
)

# The parenthetical answer starts on the same chord as the lead's "say".
ANSWER = ((75, "(Don't wanna hear you say)", "3G2 4B2 5B2 6B2 7B3", 8),)


def note_times(bars, capo):
    """Index the sounding steps, including landings inside an eighth."""
    notes = {}
    for i, events in enumerate(bars):
        for event in events:
            tick = i * WHOLE + event["at"]
            for string, midi in event["notes"]:
                name, _, tuning = STRINGS[string]
                key = (tick // EIGHTH, name + str(midi - tuning - capo))
                assert key not in notes, key
                notes[key] = tick
    return notes


def word_cues(bars, notes, lines):
    cues = [[] for _ in bars]
    previous_end = 0
    for bar, text, anchors, release in lines:
        offset = (bar - 1) * WHOLE // EIGHTH
        words = text.split()
        times = []
        for anchor in anchors.split():
            key = (offset + int(anchor[:-2]), anchor[-2:])
            assert key in notes, (bar, text, anchor)
            times.append(notes[key])
        assert len(times) == len(words), (bar, text)
        times.append((offset + release) * EIGHTH)
        for word, start, end in zip(words, times, times[1:]):
            assert previous_end <= start < end <= len(bars) * WHOLE, (bar, word)
            # A long word stays lit through all its notes. A continuation
            # in the next bar also works when a loop starts in that bar.
            for i in range(start // WHOLE, (end - 1) // WHOLE + 1):
                at = start - i * WHOLE
                until = min(end - i * WHOLE, WHOLE)
                # Don't flash a continuation for just the grace note
                # before a slide lands at the start of the next bar.
                if at >= 0 or until >= EIGHTH:
                    cues[i].append((max(0, at), until, word, at < 0))
            previous_end = end
    return cues


def lyric_row(cues, events, width):
    # Match the tab's actual column positions, including the extra room
    # used by grace notes. Long words can borrow room from adjacent gaps.
    edges = [0] + [x_at(events, at) for at, *_ in cues] + [width]
    columns = " ".join(f"{b-a:.2f}fr" for a, b in zip(edges, edges[1:]))
    words = []
    for at, end, word, held in cues:
        text = escape(word)
        hold = f' class="held" data-hold="{text}" aria-label="Hold {text}"' if held else ""
        words.append(f'<span data-vocal-at="{at}" data-vocal-end="{end}"{hold}>'
                     f'{"<span>—</span>" if held else text}</span>')
    return f'<span class="lyric-beat" style="grid-template-columns:{columns}">{" ".join(words)}</span>'


def underlays(bars, capo, width):
    notes = note_times(bars, capo)
    parts = [word_cues(bars, notes, lines) for lines in (LINES, ANSWER)]
    for i, events in enumerate(bars):
        rows = "".join(lyric_row(part[i], events, width) for part in parts if part[i])
        yield f'<span class="bar-lyrics" id="bar-lyrics-{i}">{rows}</span>' if rows else ""
