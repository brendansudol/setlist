# Blackbird

[Open the interactive sheet](index.html) · [Open the supplied tab (PDF)](tab.pdf)

The sheet follows all 59 numbered measures of the supplied Beatles guitar tab, from the three-beat intro through the final tied G. The section names, chord symbols, fret positions, index-finger brush directions and vocal cues follow the seven-page PDF.

## Playing the sheet

The printed quarter-note tempo starts at 93 bpm. It rises to 95 at the first chorus, returns to 93 at the second chorus, rises to 95 at the bridge and returns to 93 at the second interlude. The tempo slider adjusts the starting tempo and scales the later changes proportionally.

The player sounds the lighter notes in parentheses and lets the strings ring between brushes. Bars 43 and 59 sustain across the barline. Starting a loop on either bar sounds the held notes so you can hear the harmony. Downward slides with no printed destination fall two semitones in playback. The lyric cues use the syllable positions under the printed tab, rounded to sixteenths. The PDF preserves the original dynamics and accent markings.

## Rebuilding

Run `python3 -B blackbird/build.py` from the repository root. [score.py](score.py) holds the frets, rhythms, meters and section boundaries. [lyrics.py](lyrics.py) holds the vocal cues. The generator checks measure lengths, ties and section coverage, then writes a standalone HTML page with the shared Songbook player.
