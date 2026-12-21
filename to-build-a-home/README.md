# To Build a Home

[Practice sheet](index.html) · [Chord shapes and progressions](chords.html) · [Supplied three-page tab](tab.pdf) · [Acoustic Academy lesson](https://www.youtube.com/watch?v=5p2-_xA-_zU)

The sheet follows the three chapters of Acoustic Academy’s guitar lesson for The Cinematic Orchestra’s song. The original track appears on *Ma Fleur*. [Ninja Tune release](https://ninjatune.net/release/the-cinematic-orchestra/ma-fleur)

The PDF contains 20 timestamped lines. Seven revisit an earlier line of tab. The sheet gives each distinct line one loop and keeps both timestamp links beside repeated lines. The displayed bar numbers run from 1 to 51. Whole-lesson playback follows all 78 bars in timestamp order. When opened from disk, the timestamp links go directly to YouTube. On the hosted page they open the docked lesson player.

## Reading and timing

Frets and simultaneous notes come from the six strings in the supplied tab. Chord names on the held voicings are reading aids. At 5:20 the open B on the last sixteenth is tied into the following quarter note. On the final pass, the bass moves from open E up the D string before the last E chord.

The PDF gives no tempo or tuning instruction. Playback uses standard tuning at an adjustable 72 bpm. Stemless chords last four practice beats. The bracketed groups at 2:20 and 5:00 use two thirds of the printed note values. The metronome counts from the first attack of each displayed bar. For the instructor’s pacing, use the timestamp links.

## Chord guide

The [guide](chords.html) starts at 60 bpm. Tap a diagram to repeat one shape, or select a pair such as **Eadd9 → Bm** to practice just that change. Press **Play** and follow the highlighted string and fret labels.

The guide has its own 26 practice bars. It keeps the seven opening bars intact, reduces the two endings and final bass changes to held shapes, and plays each repeating picking pattern once. The diagrams show the strings used in each exercise. Chord names for partial shapes and suggested fingerings are practice aids. The tab links take you to the corresponding passages with the melody and original timing.

## Rebuilding

Run `python3 -B to-build-a-home/build.py` from the repository root to regenerate both HTML files. [score.py](score.py) holds the frets, durations and timestamps. [chords.py](chords.py) builds the exercises from that score and supplies the fingerings for both pages. Both use the shared practice player and video dock.
