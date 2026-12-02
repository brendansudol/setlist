"""Words aligned to B-RoM’s printed bars for Gild the Lily.

Each line names its starting bar. Each (start, end) pair gives the highlight
interval for one word, in ticks from the start of that bar (24 per beat).
The second and third verse takes start 46 and 110 bars after the first.
"""

VERSE_1 = (
    (24, "Sitting under the cypress tree I saw a miracle flying high",
     ((24, 48), (60, 77), (77, 96), (96, 136), (136, 163), (163, 169), (169, 188),
      (188, 193), (193, 232), (232, 278), (278, 319))),
    (28, "I tuned into the song that she was singing",
     ((19, 25), (25, 56), (56, 76), (76, 87), (87, 121), (121, 136), (136, 153),
      (153, 168), (168, 198))),
    (32, "The melody was an honest friend and it felt like I was learning to fly",
     ((15, 25), (25, 65), (65, 80), (80, 87), (87, 133), (133, 176), (176, 188),
      (188, 194), (194, 207), (207, 225), (225, 232), (232, 242), (242, 267), (267, 276), (276, 304))),
    (36, "But I fear I'll never know the feeling",
     ((18, 30), (30, 36), (43, 61), (83, 98), (98, 121), (134, 156), (156, 172), (172, 205))),
)

VERSE_2 = (
    (24, "Staring into the wishing well has got you feeling a particular way",
     ((24, 56), (56, 77), (77, 89), (89, 135), (135, 163), (163, 171), (171, 185),
      (185, 193), (193, 223), (223, 233), (233, 280), (280, 297))),
    (28, "You can't stand to see your own reflection",
     ((16, 25), (25, 48), (48, 76), (76, 89), (89, 114), (114, 125), (144, 155), (155, 205))),
    (32, "So toss a penny and close your eyes",
     ((14, 24), (24, 46), (46, 51), (51, 79), (79, 86), (86, 115), (115, 128), (168, 177))),
    (33, "And try to think of something to say",
     ((90, 96), (96, 114), (114, 121), (121, 140), (140, 146), (146, 173), (173, 184), (184, 201))),
    (36, "And don't waste your wishes on perfection",
     ((18, 26), (26, 50), (50, 72), (72, 90), (90, 131), (148, 160), (160, 210))),
)

VERSE_3 = (
    (24, "All the wind in the whistlin' world could whip a whisper any given day",
     ((30, 41), (41, 51), (51, 72), (72, 79), (79, 87), (87, 136), (136, 161),
      (161, 172), (172, 190), (190, 195), (195, 227), (227, 239), (256, 278), (278, 311))),
    (28, "Just to see if there was anyone to listen",
     ((25, 40), (40, 49), (49, 67), (67, 76), (76, 90), (90, 98), (110, 159),
      (159, 170), (170, 199))),
    (32, "They say the April rain will fall to resurrect the flowers of May",
     ((16, 26), (26, 42), (42, 61), (61, 96), (96, 115), (115, 144), (144, 171),
      (185, 196), (196, 234), (234, 242), (242, 274), (274, 280), (280, 304))),
    (36, "You can't know who you love until you miss them",
     ((19, 26), (26, 48), (48, 65), (65, 76), (76, 90), (90, 126), (126, 148),
      (148, 162), (162, 179), (179, 192))),
)

CHORUS = (
    (40, "It must be nice (it must feel good)",
     ((43, 50), (50, 72), (72, 87), (87, 144), (144, 149), (149, 171), (171, 199), (199, 242))),
    (42, "To just be heard",
     ((50, 56), (56, 72), (72, 78), (96, 163))),
    (44, "And it might sound a bit absurd",
     ((48, 55), (55, 65), (65, 87), (87, 141), (141, 147), (147, 172), (172, 236))),
    (48, "I'd sing along with the birds",
     ((30, 50), (50, 77), (77, 144), (160, 173), (173, 184), (184, 245))),
    (52, "I'd sing along if I only knew the words",
     ((30, 49), (49, 70), (83, 120), (168, 180), (180, 186), (205, 232), (232, 248),
      (270, 282), (282, 312))),
    (56, "I'd sing along with the birds, if I only knew the words",
     ((32, 50), (50, 83), (83, 160), (160, 174), (174, 182), (182, 220), (264, 274),
      (274, 280), (304, 331), (331, 346), (366, 378), (378, 426))),
)

BRIDGE = (
    "I'd master every verse until my spirit learned to burst",
    "Into the morning sun",
    "While my heart is on the run",
)
