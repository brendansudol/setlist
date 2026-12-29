"""Caption text from the video. Word entrances are estimates in eighths
from the start of the named bar. The last offset ends the line.
"""
from practice.notation import EIGHTH
from practice.vocals import lyric_underlay, place_syllable

TELL = ("Tell me why", (6, 7, 8, 10))
HEART = ("Ain't nothin' but a heartache", (2, 3, 5, 6, 7, 13))
MISTAKE = ("Ain't nothin' but a mistake", (2, 3, 5, 6, 7, 13))
HEAR = ("I never wanna hear you say", (2, 3, 5, 7, 8, 11, 14))
WAY = ("I want it that way", (0, 3, 5, 6, 8, 13))

LINES = (
    (5, "You are my fire", (5, 10, 13, 15, 20)),
    (7, "The one desire", (5, 10, 13, 20)),
    (9, "Believe when I say", (5, 13, 15, 16, 20)),
    (11, "I want it that way", (6, 8, 11, 14, 16, 20)),
    (13, "But we are two worlds apart", (5, 7, 10, 13, 15, 16, 24)),
    (16, "can't reach to your heart", (5, 7, 8, 11, 14, 18)),
    (18, "when you say", (5, 7, 8, 13)),
    (19, "That I want it that way", (6, 8, 11, 13, 14, 16, 21)),

    (21, *TELL), (22, *HEART), (23, *TELL),
    (24, "Ain't nothing but a mistake", MISTAKE[1]),
    (25, *TELL), (26, *HEAR), (28, *WAY),

    (29, "Am I your fire?", (5, 10, 13, 15, 20)),
    (31, "Your one desire", (5, 10, 13, 19)),
    (33, "Yes, I know it's too late", (3, 5, 6, 7, 9, 11, 20)),
    (35, "But I want it that way", (6, 8, 11, 13, 14, 16, 21)),

    (37, *TELL), (38, *HEART), (39, *TELL), (40, *MISTAKE),
    (41, *TELL), (42, *HEAR), (44, *WAY),

    (46, "Now I can see that we're fallin' apart", (0, 1, 2, 3, 5, 6, 7, 10, 14)),
    (47, "From the way that it used to be, yeah", (7, 8, 9, 10, 11, 13, 15, 17, 19, 22)),
    (49, "No matter the distance", (6, 7, 9, 10, 13)),
    (50, "I want you to know", (5, 7, 8, 9, 11, 14)),
    (51, "That deep down inside of me", (6, 7, 8, 10, 14, 16, 20)),
    (53, "You are my fire", (5, 7, 11, 14, 20)),
    (55, "The one desire", (5, 7, 11, 20)),
    (57, "You are (You are, you are, you are)", (6, 7, 9, 14, 18, 21, 24, 27, 31)),
    (61, "Don't wanna hear you say", (0, 1, 3, 4, 6, 8)),

    (62, "Ain't nothin' but a heartache", (0, 3, 5, 7, 8, 14)),
    (64, "Ain't nothin' but a mistake", (0, 3, 5, 7, 8, 14)),
    (66, "I never wanna hear you say (Oh, yeah)", (0, 1, 3, 5, 7, 8, 11, 13, 16)),
    (68, *WAY),

    (69, *TELL), (70, *HEART), (71, *TELL), (72, *MISTAKE),
    (73, *TELL),
    (74, "I never wanna hear you say (Don't wanna hear you say)",
     (2, 3, 5, 7, 8, 10, 11, 12, 13, 14, 15, 16)),
    (76, *WAY), (77, *TELL), (78, *HEART),
    (80, "Ain't nothin' but a mistake", (0, 2, 5, 6, 7, 13)),
    (81, *TELL), (82, *HEAR), (84, *WAY),
    (85, "'cause I want it that way", (6, 8, 11, 14, 16, 20, 32)),
)


def underlays(count, width):
    beats = [[] for _ in range(count * 4)]
    previous_end = 0
    for bar, line, offsets in LINES:
        words = line.split()
        assert len(offsets) == len(words) + 1, line
        times = [(8 * (bar - 1) + pos) * EIGHTH for pos in offsets]
        for word, start, end in zip(words, times, times[1:]):
            assert previous_end <= start < end, line
            place_syllable(beats, start, end, word)
            previous_end = end
    # A word sustained for just the first half of the following beat can
    # stay highlighted there without adding a dash before the next word.
    for i, beat in enumerate(beats):
        if i % 4 and len(beat) > 1 and beat[0]["text"] == "—":
            beats[i-1][-1]["end"] = beat.pop(0)["end"]
    return [lyric_underlay(i, beats[4*i:4*i+4], width=width) for i in range(count)]
