"""Optional one-guitar parts from the music video, aligned to the album's bars."""
from dataclasses import dataclass

from practice.notation import Bar, EIGHTH, HALF, QUARTER, Step, hit
from album import SIXTEENTH, ring_a, ring_d, stroke
from score import GRIPS, opening_fill, stroke_frets

VIDEO = "https://www.youtube.com/watch?v=9jLDZjMF3tk"
THIRTY_SECOND = SIXTEENTH // 2


def brush(name, duration):
    if name == "A7":
        frets = (None, 0, 2, 0, 2, 0)
    elif name == "A7/C#":
        frets = (None, 4, 2, 0, 2, 0)
    else:
        frets = GRIPS[name].frets
    return stroke_frets(frets, duration, "down")


def two_hits(first, second):
    # Lift after each eighth and leave the offbeat empty.
    return Bar(first, (brush(first, EIGHTH), hit(EIGHTH), brush(second, EIGHTH), hit(EIGHTH)),
               changes=() if first == second else ((QUARTER, second),))


def quiet_change(chord):
    return Bar(chord, (brush(chord, QUARTER), hit(QUARTER, tech="mute")))


# Each slide gets one pick attack. The second fret is reached by the slide.
slides = Bar("A6", (
    stroke("A6", EIGHTH),
    hit(THIRTY_SECOND, (4, 7)), hit(EIGHTH - THIRTY_SECOND, (4, 2), tech="slide"),
    brush("A7", EIGHTH),
    hit(THIRTY_SECOND, (2, 2)), hit(EIGHTH - THIRTY_SECOND, (2, 7), tech="slide"),
), changes=((QUARTER, "A7"),))

# The first high note blends with the backing. Pinch it with the low D, then
# let that bass sustain under the two clear high notes.
rise = Bar("Fill", (
    hit(SIXTEENTH, (4, 0), (1, 5)), hit(SIXTEENTH, (1, 7), tech="staccato"),
    hit(EIGHTH, (1, 9), tech="staccato"), stroke("Dmaj7", QUARTER),
), changes=((QUARTER, "Dmaj7"),))

# The video pairs land about 0.11 seconds apart at 72 bpm. Keep the four
# picks on eighths and release each hammered note before the next pick.
pairs = opening_fill(THIRTY_SECOND).steps
quick = Bar("Quick lick", tuple(step for i in range(0, 8, 2)
                               for step in (pairs[i], pairs[i + 1], hit(SIXTEENTH))))
half_lick = Bar("Lick", (*quick.steps[:6], brush("A7", QUARTER)), changes=((QUARTER, "A7"),))
short_finish = Bar("Quick lick", (*quick.steps[:9], hit(SIXTEENTH, (2, 5)), hit(SIXTEENTH)))

stops = two_hits("A6", "A6")
turn = two_hits("A6", "A7")
part_time = two_hits("A6", "A7/C#")
dance = Bar("Dm(add9)/A", (brush("Dm(add9)/A", EIGHTH), hit(EIGHTH, (3, 7), (2, 6)),
                           brush("Dm(add9)/A", EIGHTH), hit(EIGHTH, (3, 7), (2, 6))))
quiet = (quiet_change("Amaj7"), quiet_change("Bm11/A"))
rock = Bar("Bm7", (stroke("Bm7", EIGHTH), hit(EIGHTH, (4, 2)),
                   hit(EIGHTH, (4, 4), (3, 2), (2, 3)), hit(EIGHTH, (4, 2))))

# Roll into Amaj7 just before the barline under the sustained vocal.
pickup = Bar("Dmaj7", (stroke("Dmaj7", HALF - SIXTEENTH), hit(THIRTY_SECOND, (4, 6)),
                       hit(THIRTY_SECOND, (3, 6))))
arrival = Bar("Amaj7", (Step(HALF, notes=((5, 0), (2, 5)), ties=((4, 6), (3, 6))),))
ring_b = Bar("Bm", (hit(HALF, (5, 2), (4, 4), (3, 4), (2, 3), pick="down"),))
ending = Bar("A", (brush("A", HALF),))
held = Bar("", (Step(HALF, ties=ending.steps[0].notes),))


@dataclass(frozen=True)
class Study:
    name: str
    tip: str
    # Album bar, video seconds, and the optional notes starting at that bar.
    # The video cuts several passages, so a single time offset won't work.
    examples: tuple


STUDIES = (
    Study("Down and back up",
          "Brush A6 on 1. On & slide down the D string from 7 to 2. Play open A7 on 2, then slide up the B string from 2 to 7 on &. Leave your ring finger there for Dmaj7.",
          ((21, 31.7, slides), (31, 48.4, slides), (57, 91.7, slides))),
    Study("High answer over D",
          "On “Dave” and “couch,” pinch open D with high e5. Pick 7 on “e” and 9 on “&”. Cut the high string short and brush Dmaj7 on 2.",
          ((42, 66.7, rise), (102, 160.0, rise))),
    Study("Four quick hammer-ons",
          "Pick on 1 & 2 &. Hammer immediately and lift for the gap. Play 9h10, 7h9 and 5h7 on high e, then 5h7 on B. At “My place” finish short on B5.",
          ((1, 11.7, quick), (13, 18.4, quick), (27, 41.7, quick), (45, 71.7, quick),
           (53, 85.1, quick), (65, 105.1, quick), (97, 151.7, quick), (105, 165.0, quick),
           (127, 201.7, quick), (135, 208.4, short_finish))),
    Study("Half a lick",
          "Over “dance moves,” take just the two clearest pairs, 9h10 and 7h9. Drop to A7 on beat 2 to cover the backing part.",
          ((73, 118.4, half_lick),)),
    Study("Stop on the words",
          "Play four short A6 downstrokes on “what / is / she / doin’.” Touch the strings with your picking hand to stop the open strings. In bar 49 change to A7 for the second hit.",
          ((34, 53.4, stops, stops), (49, 78.4, turn))),
    Study("Dance break on open A",
          "From Amaj7, move the three fretted fingers up one fret to x07760. Keep both outside notes ringing. Brush on each beat and pick G7 and B6 together on the offbeats.",
          ((76, 123.4, dance, dance), (84, 130.1, dance, dance), (88, 136.7, dance, dance))),
    Study("Quiet chorus replies",
          "After the ringing Dmaj7, play Amaj7 then Bm11/A. Brush on 1 and tap muted strings on 2. For “part time,” play A6 then put C♯ in the bass of A7 with your pinky at A4.",
          ((69, 111.7, part_time), (107, 168.4, *quiet, turn), (110, 173.4, ring_d, *quiet, part_time))),
    Study("Moving note under “model”",
          "Keep the Bm7 barre at fret 2. Lift the ring finger off D4 to sound D2 on both offbeats. Let the other strings ring through the change.",
          ((114, 180.0, rock, rock), (118, 186.7, rock, rock))),
    Study("Roll into the last chords",
          "Under “me,” play D6 then G6 just before the barline. Land on B5 with open A and let it ring. Use one stroke per chord in the outro. Finish on open A major, x02220.",
          ((124, 196.7, pickup, arrival, ring_b), (128, 203.4, ring_d), (133, 205.1, ring_a, ring_b),
           (136, 210.1, ring_d), (141, 211.7, ring_a, ring_b, ending, held, held))),
)
