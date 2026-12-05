"""Beat-aligned lyric text and sustained syllables for the practice player."""
import re
from html import escape

from .notation import QUARTER, W, X0


def place_syllable(beats, start, end, text, *, joined=False):
    beat = start // QUARTER
    piece = dict(at=start, end=min(end, (beat+1)*QUARTER), text=text, joined=joined)
    beats[beat].append(piece)
    for held in range(beat + 1, (end - 1) // QUARTER + 1):
        if end - held * QUARTER >= 3:
            beats[held].append(dict(at=held*QUARTER, end=min(end, (held+1)*QUARTER),
                                    text="—", joined=False))
    return piece


def lyric_underlay(i, beats, *, verse=None, bar_start=None, width=W):
    if not any(beats):
        return ""
    columns = []
    if bar_start is None:
        bar_start = i * len(beats) * QUARTER
    for cues in beats:
        pieces = []
        for cue in cues:
            start, end = cue["at"] - bar_start, cue["end"] - bar_start
            if pieces and not cue["joined"]:
                pieces.append(" ")
            hold = ' aria-label="Hold" class="held"' if cue["text"] == "—" else ""
            pieces.append(f'<span data-vocal-at="{start}" data-vocal-end="{end}"{hold}>'
                          f'{escape(cue["text"])}</span>')
        columns.append('<span class="lyric-beat">' + ''.join(pieces) + '</span>')
    attributes = f'id="bar-lyrics-{i}"' if verse is None else f'data-verse="{verse}"'
    if verse is not None and verse != 1:
        attributes += ' hidden'
    return (f'<span class="bar-lyrics" {attributes} '
            f'style="--vocal-beats:{len(beats)};--left:{100*X0/width:.3f}%;--right:{100*9/width:.3f}%">' +
            ' '.join(columns) + '</span>')


def vocal_line(line, chords, *, cues=()):
    words = []
    for word in line.split():
        # A word can change chord mid-syllable group. Keep the whole word together on wrap.
        pieces = []
        for match in re.finditer(r"(?:\[([^\]]+)\])?([^\[\]]*)", word):
            chord, lyric = match.groups()
            if not (chord or lyric):
                continue
            label = ""
            if chord:
                assert chord in chords or chord in cues, chord
                cls = "change cue" if chord in cues else "change"
                label = f'<b class="{cls}">{escape(chord)}</b>'
            pieces.append(f'<span class="syllable">{label}<span class="sung">{escape(lyric)}</span></span>')
        words.append('<span class="word">' + ''.join(pieces) + '</span>')
    return '<p class="vocal-line">' + ' '.join(words) + '</p>'
