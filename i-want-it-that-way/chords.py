"""The video's chord boxes in order of appearance, from low E to high e."""
from practice.chordbox import chordbox
from practice.chordguide import FINGERS, LABELS


def grip(name, pattern, fingers, variant="", barre=None):
    frets = [None if char == "x" else int(char) for char in pattern]
    fingers = [int(char) for char in fingers]
    assert len(frets) == len(fingers) == 6
    assert all(bool(f) == bool(n) and 0 <= n <= 4 for f, n in zip(frets, fingers))
    shape = dict(name=name, frets=frets, fingers=fingers, variant=variant, pattern=pattern)
    if barre:
        shape["barre"] = barre
    return shape


SHAPES = {
    "Em":    grip("Em",    "022000", "012000"),
    "C":     grip("C",     "x32010", "032010"),
    "G":     grip("G",     "320003", "320004"),
    "D":     grip("D",     "xx0232", "000132", "Open"),
    "D3":    grip("D",     "x54030", "032010", "3rd fret"),
    "Bsus2": grip("Bsus2", "x24422", "013411", barre=(1, 1, 5, 2)),
    "Am7":   grip("Am7",   "x02010", "002010"),
    "Cmaj7": grip("Cmaj7", "x32000", "032000"),
    "Dbar":  grip("D",     "xx0232", "000121", "Mini-barre", barre=(1, 3, 5, 2)),
    "E":     grip("E",     "022100", "023100"),
    "F#m":   grip("F♯m",   "2x4222", "103111", barre=(1, 0, 5, 2)),
    "A":     grip("A",     "x02220", "001230"),
    "F#m7":  grip("F♯m7",  "2x0220", "100230"),
}


def guide(first_use):
    cards = []
    for key, shape in SHAPES.items():
        n = first_use[key]
        variant = shape["variant"]
        fingers = ", ".join(
            f"{label} {FINGERS[finger]}" for label, finger in zip(LABELS, shape["fingers"]) if finger
        )
        cards.append(f'''<article data-shape="{key}">
  <h3>{shape["name"]}</h3><small>{variant}</small>
  {chordbox(shape, LABELS)}
  <code>{shape["pattern"]}</code><span class="sr">{fingers}</span>
  <a href="#bar-{n}" aria-label="Loop bar {n} with {shape['name']} {variant}">Bar {n:02}</a>
</article>''')
    return f'''<dialog id="fingerings" aria-labelledby="shapes-title">
  <header><h2 id="shapes-title">Chord fingerings</h2>
    <form method="dialog"><button type="submit" autofocus>Close</button></form>
  </header>
  <p class="finger-key"><b>1</b> index · <b>2</b> middle · <b>3</b> ring · <b>4</b> pinky</p>
  <p class="note">Read from low E to high e, counting frets from the capo. ○ means open, × means skip.
    A bar across the strings uses one finger. The tab shows which strings to play and where the melody leaves the shape.</p>
  <div class="shape-grid">{"".join(cards)}</div>
</dialog>'''


LIVE_SHAPE = '''<button id="show-shapes" type="button" aria-haspopup="dialog" aria-controls="fingerings">
  <span id="diagram"></span>
  <span class="grip-name"><strong id="shape-name"></strong><span id="variant"></span>
    <code id="frets"></code></span>
  <span class="show-all">All shapes</span>
</button>'''
