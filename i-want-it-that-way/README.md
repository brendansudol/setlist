# I Want It That Way

[Open the interactive tab](index.html) · [Kenneth Acoustic’s fingerstyle performance](https://www.youtube.com/watch?v=A0KxhiF1RkU)

The sheet follows the Backstreet Boys arrangement in the supplied MP4, including the
opening rest, all 89 numbered bars, 53 lyric captions and 13 chord diagrams.
The page synthesizes the tab locally. The section timestamps link to the performance.

## Playing the sheet

Use standard tuning and a capo at fret 2. The printed frets and chord names are
relative to the capo. Playback sounds two semitones higher. Bar 1 is a four-beat
rest, so the extra count-in starts switched off. Turn it on in the tempo menu for
a count before practicing a shorter loop.

The diagram follows the chord changes. Select **All shapes** for the finger numbers
and a link to each shape’s first bar. The three D diagrams show the open fingering,
the higher shape starting at fret 3, and the mini-barre in bar 62. Use the tab for
the actual notes. For example, the mini-barre leaves a finger free for the melody
at fret 5 on the high e.

| Practice passage | Bars | What to try |
|---|---|---|
| [Intro](index.html#section-1) | 1–5 | In bars 2 and 4, pull off from B1 to the open B. |
| [Verse 1](index.html#section-6) | 6–21 | Add the bass taps at bar 13. The x marks can coincide with melody notes. |
| [Chorus 1](index.html#section-22) | 22–29 | Start at bar 21 for the two pickup notes. Slide both fretted strings together in bar 23. |
| [Verse 2](index.html#section-30) | 30–37 | Listen for the short G-string pull-off at the end of bar 35. |
| [Chorus 2](index.html#section-38) | 38–45 | Hold the Bsus2 barre at fret 2 with the index and put the ring and pinky at fret 4. |
| [Bridge](index.html#section-46) | 46–61 | In bar 51 the diagram changes from open D to the higher D shape. |
| [Chorus 3](index.html#section-62) | 62–69 | Keep the capo in place through the key change. |
| [Final chorus](index.html#section-70) | 70–85 | Practice the paired G and B slides in bars 70, 72, 78 and 80. |
| [Outro](index.html#section-86) | 86–89 | Roll the last A in bar 87. Keep it ringing through both tied bars. |

## Transcription and timing

The tab, chord boxes, finger numbers and captions were read from the supplied
video. The player keeps the section boundaries and writes out the different
passes through the choruses. Several lyric pickups fall in the preceding section.
The video shows whole lines over an instrumental performance, so the choice of
melody note for each word is an interpretation. Each of the 258 words starts on
a specific played note. For example, the two words at the end of bar 47 follow
the two sixteenths of the D-string hammer-on. The lead and the answer in bar 75
have separate highlights.

Words stay highlighted across beats. A dash marks a word that continues from
the previous bar. During playback the dash shows the word, even when a loop
starts there. The last word rings through both tied bars.

The tab is in 4/4 at 99 bpm. The video marks 90 bpm partway through bar 86.
The practice player applies that change from the beginning of bar 86 and scales
both tempos together. Rhythms were inferred from the cursor, spacing and recording.
Small approach notes take a thirty-second from the start of the beat or offbeat.
The slide into B1 in bar 34 has no starting number, so playback approaches it from
two frets above. Wavy lines are quick rolls. The marked brushes use Π for a downstroke
and V for an upstroke. A loop beginning at bar 88 or 89 sounds the tied notes once.

## Rebuild

Run `python3 -B i-want-it-that-way/build.py` from the repository root.
[score.py](score.py) holds the tab and section boundaries, [lyrics.py](lyrics.py)
the word cues and [chords.py](chords.py) the diagrams. Each word cue gives an
eighth-note column counted from zero, followed by the string and fret. The
generator looks up the exact playback tick, including slide and hammer-on
landings. It checks each cue against the tab and validates the measures, chord
changes, slides and ties. [build.py](build.py) writes [index.html](index.html)
with the shared practice player, [fingerings.js](fingerings.js) and [sheet.css](sheet.css).
