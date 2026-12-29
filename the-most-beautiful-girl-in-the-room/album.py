"""The studio arrangement, with two beats of guitar and vocal underlay per practice bar."""
import re
from dataclasses import replace
from pathlib import Path

from practice.notation import Bar, EIGHTH, HALF, QUARTER, Step, hit
from practice.vocals import place_syllable
from score import groove, opening_fill, stroke_frets
from singalong import SECTIONS, SHAPES

BPM = 72
BAR_TICKS = HALF
SIXTEENTH = EIGHTH // 2


def stroke(chord, ticks, direction="down"):
    return stroke_frets(SHAPES[chord]["frets"], ticks, direction)


def strum(chord, second=None):
    return groove(chord, second, beat=EIGHTH, play_stroke=stroke)


Dmaj7, Amaj7, Bm7, Dm, A6 = (strum(c) for c in ("Dmaj7", "Amaj7", "Bm7", "Dm", "A6"))
turn = strum("A6", "Em/A")
cycle = (Dmaj7, Amaj7, Bm7, turn)
dance = (Amaj7, Amaj7, Dm, Dm)
lick = replace(opening_fill(SIXTEENTH), chord="Lick")
rest = Bar("", (hit(HALF),))
short_a = Bar("Amaj7", (stroke("Amaj7", EIGHTH), hit(HALF - EIGHTH)))
short_sixth = Bar("A6", (*A6.steps[:-1], stroke("A6", SIXTEENTH), hit(SIXTEENTH)))
ring_d = Bar("Dmaj7", (stroke("Dmaj7", HALF),))
ring_a = Bar("Amaj7", (stroke("Amaj7", HALF),))
hold_a = Bar("", (Step(HALF, ties=ring_a.steps[0].notes),))
hold_d = Bar("", (Step(QUARTER, ties=ring_d.steps[0].notes), hit(QUARTER)))

# The first “room” in verse 1 comes on beat 2. Pick the three notes in the
# preceding vocal gap, letting the last one ring twice as long on the grid.
room_lead = (hit(SIXTEENTH, (1, 5), tech="staccato"),
             hit(SIXTEENTH, (1, 7), tech="staccato"), hit(EIGHTH, (1, 9)))
room_fill = Bar("Fill", (*room_lead, stroke("Dmaj7", QUARTER)), changes=((QUARTER, "Dmaj7"),))
ROOM_PARTS = (
    ("fill", "Fill + Dmaj7", room_fill),
    ("lead", "Lead only", Bar("Fill", (*room_lead, hit(QUARTER)))),
    ("strum", "Original strum", Dmaj7),
)

# Each tuple runs once, in album order. The missing strums are vocal breaks.
PASSAGES = (
    ("Intro", (lick, Dmaj7, Amaj7, Bm7, lick, Dmaj7, Amaj7, Bm7, strum("A13", "A7"), Dmaj7, Amaj7, Bm7, lick)),
    ("Verse 1", cycle + (room_fill, Amaj7, Bm7, turn) + (Dmaj7, Amaj7, Bm7, short_a, rest, lick) + cycle
     + (Dmaj7, Amaj7, A6, short_sixth, rest, rest) + cycle * 5),
    ("Chorus", cycle * 3 + (Dmaj7,)),
    ("Post-chorus", (Amaj7, Bm7, turn) + dance * 2),
    ("Bridge", dance * 2),
    ("Verse 2", cycle * 4),
    ("Final chorus", (ring_d,) + (rest,) * 7 + (Bm7, Bm7, Dmaj7, Dmaj7, Bm7, Bm7, ring_d, hold_d, rest, rest, Dmaj7)),
    ("Outro", (Amaj7, Bm7, lick, Dmaj7, Amaj7, Bm7, turn, Dmaj7, Amaj7, Bm7, turn, Dmaj7)),
    ("Instrumental ending", (Amaj7, Bm7, turn, Dmaj7, Amaj7, Bm7, ring_a, hold_a, hold_a)),
)


def sung_words(body):
    """Use the sing-along's spellings and its existing mid-word change markers."""
    for word in body.split():
        parts = re.split(r"(?<=[A-Za-z])\[[^\]]+\](?=[A-Za-z])", word)
        parts = [re.sub(r"\[[^\]]+\]", "", part) for part in parts]
        if any(parts):
            yield parts


def vocal_beats(total_bars):
    # Times are absolute practice ticks from the opening lick, at 24 ticks per slow beat.
    blocks = Path(__file__).with_name("album-vocal-ticks.txt").read_text().strip().split("\n\n")
    if len(blocks) != len(SECTIONS):
        raise ValueError("Expected vocal timing for every sing-along section")
    beats = [[] for _ in range(total_bars * 2)]
    previous_end = 0
    for (section, _, body), block in zip(SECTIONS, blocks):
        key, *timings = block.split()
        words = list(sung_words(body))
        if key != section or len(words) != len(timings):
            raise ValueError(f"Word count or section mismatch for {section}")
        for parts, word_timing in zip(words, timings):
            spans = word_timing.split("/")
            if len(spans) != len(parts):
                raise ValueError(f"Syllable count mismatch in {section}: {word_timing}")
            previous_piece = None
            for part, span in zip(parts, spans):
                start, end = map(int, span.split("-"))
                if not previous_end <= start < end <= total_bars * BAR_TICKS:
                    raise ValueError(f"Invalid vocal span in {section}: {span}")
                beat = start // QUARTER
                # Only print a hyphen where the two parts read in different beat columns.
                joined = previous_piece is not None and previous_piece["at"] // QUARTER == beat
                if previous_piece is not None and not joined:
                    previous_piece["text"] += "‐"
                piece = place_syllable(beats, start, end, part, joined=joined)
                previous_end = end
                previous_piece = piece
    return beats
