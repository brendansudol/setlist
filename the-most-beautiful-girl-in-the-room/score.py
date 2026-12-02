"""Voicings and countable practice loops from Zebechek's guitar lesson."""
from dataclasses import dataclass

from practice.notation import Bar, EIGHTH, QUARTER, WHOLE, hit

VIDEO_ID = "ubFQbLjjdoc"
SOURCE = f"https://www.youtube.com/watch?v={VIDEO_ID}"
BPM = 100  # A practice tempo. The 1:51 demonstration runs faster.


@dataclass(frozen=True)
class Grip:
    frets: tuple  # low E to high e; None = skip, 0 = open
    fingers: tuple
    seconds: int
    tip: str
    barre: tuple = ()  # (finger, first string index, last string index, fret)


GRIPS = {
    "Dmaj7": Grip((None, None, 0, 6, 7, 5), (0, 0, 0, 2, 3, 1), 19,
        "Make an open D minor shape, then slide the three fingers up four frets. Index takes high e5, ring takes B7 and middle takes G6. Start the strum on open D. Listen for that low D under the high A."),
    "Amaj7": Grip((None, 0, 6, 6, 5, 0), (0, 0, 2, 3, 1, 0), 62,
        "Move the three fingers to the next set of strings. Put middle on D6, ring on G6 and index on B5, as if you slid an open A minor shape up four frets. Strum from open A and let high e ring. Keep your thumb clear of the A string when muting low E."),
    "Bm11/A": Grip((None, 0, 4, 4, 3, 0), (0, 0, 2, 3, 1, 0), 86,
        "Keep the Amaj7 fingers together and slide them two frets toward the nut. The fretted strings now make a B minor triad. Open A in the bass and open high e give it the seventh and eleventh. Aim for all five strings to ring."),
    "A6": Grip((None, 0, 7, 6, 7, 0), (0, 0, 2, 1, 3, 0), 148,
        "For the verse turnaround, place middle on D7, index on G6 and ring on B7. Leave A and high e open. To go home to Amaj7, move index to B5 as middle and ring settle side by side at fret 6."),
    "Dm(add9)/A": Grip((None, 0, 7, 7, 6, 0), (0, 0, 2, 3, 1, 0), 235,
        "From Amaj7, move all three fretted notes up just one fret toward the body. The open A and high e stay put. Listen to the B-string note rise from E to F against that ringing high E, then slide the grip back."),
    "Bm": Grip((None, 2, 4, 4, 3, 2), (0, 1, 3, 4, 2, 1), 291,
        "Barre fret 2 from A through high e with index. Let its tip touch low E to mute it. Put middle on B3, ring on D4 and pinky on G4. Pick the two outside notes of the barre separately to check your pressure.", (1, 1, 5, 2)),
    "Dmaj7 (open)": Grip((None, None, 0, 2, 2, 2), (0, 0, 0, 1, 1, 1), 316,
        "Release Bm and keep index at fret 2. Flatten it over G, B and high e only, keeping D open. Three separate fingertips also work. Compare the high F♯ here with the high A in the opening Dmaj7.", (1, 3, 5, 2)),
    "E": Grip((0, 2, 2, 1, 0, 0), (0, 2, 3, 1, 0, 0), 353,
        "Index goes on G1, middle on A2 and ring on D2. Let all six strings sound. This low E leads back into the opening Dmaj7."),
    "A": Grip((None, 0, 2, 2, 2, 0), (0, 0, 1, 2, 3, 0), 373,
        "For the last chord, fit index, middle and ring across D2, G2 and B2. Pick from open A and check that the side of your ring finger clears high e. Let the final strum ring."),
}


def stroke_frets(frets, ticks, direction):
    notes = [(6-i, fret) for i, fret in enumerate(frets)
             if fret is not None and (direction == "down" or i >= 3)]
    return hit(ticks, *notes, pick=direction)


def stroke(chord, ticks, direction):
    return stroke_frets(GRIPS[chord].frets, ticks, direction)


def groove(chord, second=None, *, beat=QUARTER, play_stroke=stroke):
    # Down on each numbered beat; brush up after beats 2 and 3.
    ending = second or chord
    half = beat // 2
    return Bar(chord, (play_stroke(chord, beat, "down"), play_stroke(chord, half, "down"),
                       play_stroke(chord, half, "up"), play_stroke(ending, half, "down"),
                       play_stroke(ending, half, "up"), play_stroke(ending, beat, "down")),
               changes=((2 * beat, second),) if second else ())


def opening_fill(note_length=EIGHTH):
    steps = []
    for string, low, high in ((1, 9, 10), (1, 7, 9), (1, 5, 7), (2, 5, 7)):
        steps.extend((hit(note_length, (string, low)), hit(note_length, (string, high), tech="hammer")))
    return Bar("", tuple(steps))


FIRST_THREE = (groove("Dmaj7"), groove("Amaj7"), groove("Bm11/A"))
VERSE = (*FIRST_THREE, groove("A6", "Amaj7"))
ENDING_PAIR = (groove("Bm"), groove("Bm"), groove("Dmaj7 (open)"), groove("Dmaj7 (open)"))

PASSAGES = (
    ("Opening & hammer-on lick", 111,
     "Strum the three grips, then pick only the first note of each pair in bar 4. On high e play 9h10, 7h9 and 5h7. Move across to B for the last 5h7. The H arc means the fretting hand sounds the second note.",
     (*FIRST_THREE, opening_fill())),
    ("Verse turnaround", 173,
     "Start with the same three bars. In the fourth, give A6 two beats and return to Amaj7 for two. Use that chord change in place of the opening lick.",
     VERSE),
    ("Dance break", 234,
     "Stay on the Amaj7 grip for two bars. Shift it up one fret for two bars while the outer A and e strings ring. Loop these four bars for the extended passage, then come back to the verse.",
     (groove("Amaj7"), groove("Amaj7"), groove("Dm(add9)/A"), groove("Dm(add9)/A"))),
    ("Part-time model section", 336,
     "Alternate the Bm barre and the low-position Dmaj7, giving each two bars. Play the pair twice. The open E at the end leads back to the verse shapes.",
     (*ENDING_PAIR, *ENDING_PAIR, groove("E"), groove("E"))),
    ("Return & final A", 359,
     "The lesson brings back the verse groove before the last open A. This loop takes one pass through the four-bar progression, then lets the final chord ring.",
     (*VERSE, Bar("A", (stroke("A", WHOLE, "down"),)))),
)
