"""Vocal cues placed from the underlay in the PDF. Offsets are sixteenths within a bar."""
from practice.notation import QUARTER
from practice.vocals import lyric_underlay, place_syllable


opening = ("Black- bird sing- ing in the dead of", (0, 2, 4, 5, 6, 7, 8, 10), 12)
wings = ("Take these bro- ken wings and learn to fly", (0, 2, 4, 5, 6, 9, 10, 14, 15), 16)
life = ("All your life,", (0, 3, 5), 8)
waiting = ("You were on- ly wait- ing for this mo-", (0, 1, 2, 6, 7, 8, 12, 13, 15), 16)
rise = ("ment to a- rise", (1, 4, 5, 6), 10)
chorus = ("Black- bird fly", (0, 6, 14), 16)
light = ("In- to the light", (10, 12, 13, 15), 16)
dark = ("of a dark black", (2, 3, 4, 6), 8)
night = ("night", (0,), 4)
night_pickup = ("night", (2,), 6)

CUES = {
    3: opening, 4: night, 5: wings, 7: life, 9: waiting, 10: rise,
    13: opening, 14: night,
    15: ("Take these sun- ken eyes and learn to see", wings[1], 16),
    17: life, 19: waiting, 20: ("ment to be free", (1, 4, 5, 8), 12),
    21: chorus, 23: chorus, 24: light, 25: dark, 26: night_pickup,
    34: chorus, 36: chorus, 37: light, 38: dark, 39: night_pickup,
    47: opening, 48: night, 49: wings, 51: life, 53: waiting, 54: rise,
    55: waiting, 56: rise, 57: waiting, 58: rise,
}


def underlay(number, meter, width):
    if number not in CUES:
        return ""
    text, starts, last = CUES[number]
    words = text.split()
    assert len(words) == len(starts) and 0 <= starts[0] and last <= 4 * meter
    beats = [[] for _ in range(meter)]
    joined = False
    for i, (word, start, end) in enumerate(zip(words, starts, (*starts[1:], last))):
        assert start < end
        # Keep a word together when both syllables fit under the same beat.
        join_next = word.endswith("-") and i + 1 < len(words) and start // 4 == end // 4
        place_syllable(beats, start * QUARTER // 4, end * QUARTER // 4,
                       word.rstrip("-") if join_next else word, joined=joined)
        joined = join_next
    return lyric_underlay(number - 1, beats, bar_start=0, width=width)
