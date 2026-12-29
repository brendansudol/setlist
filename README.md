# Setlist

[Open the setlist](https://bsudol.com/setlist/) to practice guitar with interactive tabs, chord diagrams,
lyrics and lesson videos. Choose **Mark phrase** and tap the first and last bars to loop a passage.
**Sections** jumps within a sheet while keeping your loop. **Pause** holds your place and **Restart**
returns to the start of the loop. The browser remembers your loop and playback settings on that device.

## Songs

| Song | Practice online | How it was made |
|---|---|---|
| I Want It That Way (Backstreet Boys), Kenneth Acoustic’s fingerstyle arrangement | [Interactive tab, lyrics and chord fingerings](https://bsudol.com/setlist/i-want-it-that-way/) | [Transcription notes](i-want-it-that-way/README.md) |
| To Build a Home (The Cinematic Orchestra), Acoustic Academy lesson | [Interactive tab with lesson timestamps](https://bsudol.com/setlist/to-build-a-home/) · [Chord shapes and progressions](https://bsudol.com/setlist/to-build-a-home/chords.html) · [Original tab (PDF)](to-build-a-home/tab.pdf) | [Transcription notes](to-build-a-home/README.md) |
| Shallow (Lady Gaga & Bradley Cooper), the whole song | [Tab, chorded lyrics and strum patterns](https://bsudol.com/setlist/shallow/) · [Original chart (PDF)](shallow/tab.pdf) | [Transcription notes](shallow/README.md) |
| Blackbird (The Beatles), the whole song | [Interactive tab with lyrics](https://bsudol.com/setlist/blackbird/) · [Original tab (PDF)](blackbird/tab.pdf) | [Transcription notes](blackbird/README.md) |
| The Most Beautiful Girl (in the Room) (Flight of the Conchords) | [Full-song tab with lyrics](https://bsudol.com/setlist/the-most-beautiful-girl-in-the-room/album-tab.html) · [Lesson tab](https://bsudol.com/setlist/the-most-beautiful-girl-in-the-room/) · [Chord guide](https://bsudol.com/setlist/the-most-beautiful-girl-in-the-room/chords.html) · [Sing-along](https://bsudol.com/setlist/the-most-beautiful-girl-in-the-room/sing-along.html) | [Lesson and arrangement notes](the-most-beautiful-girl-in-the-room/README.md) |
| The Heart of Life (John Mayer), intro, verse, chorus and outro | [Chord guide](https://bsudol.com/setlist/heart-of-life/) · [Interactive tab](https://bsudol.com/setlist/heart-of-life/practice/) | [Lesson notes](heart-of-life/README.md) |
| Your Song (Elton John), intro and verse | [Chord guide](https://bsudol.com/setlist/your-song/) · [Interactive tab](https://bsudol.com/setlist/your-song/practice/) | [Lesson notes](your-song/README.md) |
| All The Small Things (Blink-182), intro to chorus | [Chord guide](https://bsudol.com/setlist/all-the-small-things/) | [Lesson notes](all-the-small-things/README.md) |
| Gild the Lily (Billy Strings), verse, chorus and bridge | [Chord guide](https://bsudol.com/setlist/gild-the-lily/) · [Interactive tab](https://bsudol.com/setlist/gild-the-lily/practice/) | [Chord guide notes](gild-the-lily/README.md) · [Tab notes](gild-the-lily/practice/README.md) |
| Thugz Mansion (Tupac Shakur), intro and three verse/chorus patterns | [Interactive tab](https://bsudol.com/setlist/thugz-mansion/) · [Chord shapes and fingering](https://bsudol.com/setlist/thugz-mansion/chords.html) | [Lesson notes](thugz-mansion/README.md) |
| Banana Pancakes (Jack Johnson), the whole song | [Lesson notes](https://bsudol.com/setlist/banana-pancakes/) | [Lesson notes](banana-pancakes/README.md) |
| Danny's Song (Loggins & Messina), the whole song | [Lesson notes](https://bsudol.com/setlist/dannys-song/) · [Chord shapes and progressions](https://bsudol.com/setlist/dannys-song/chords.html) · [Interactive tab](https://bsudol.com/setlist/dannys-song/practice/) | [Lesson notes](dannys-song/README.md) |

## Local preview

The site serves committed HTML. The song generators use the Python 3 standard library.
To start on a new machine, clone the repo and serve it locally.

```sh
git clone https://github.com/brendansudol/setlist.git
cd setlist
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [the local setlist](http://127.0.0.1:8000/) to follow the same relative links as the live site.
Use HTTP to test the embedded lesson player. Opening a sheet directly from disk can send
timestamp links straight to YouTube.

## Editing a song

Start with the song’s README for the source arrangement, practice adaptations and build command.
Run the generator from the repository root. For To Build a Home, one command rebuilds both
the tab and the playable chord guide.

```sh
python3 -B to-build-a-home/build.py
```

Some songs have a separate generator for the tab, such as `python3 -B your-song/practice/build.py`.
Edit the root [song list](index.html) and the [Heart of Life chord guide](heart-of-life/index.html)
directly. The Heart of Life [practice sheet has its own generator](heart-of-life/practice/build.py).

## Adding a song

Choose a starting point that matches the material you have.

| What you’re adding | Example to follow |
|---|---|
| Full tab with lyrics, ties or meter changes | [Blackbird](blackbird/build.py) |
| Picking examples, chords over lyrics and strumming patterns | [Shallow](shallow/build.py) |
| Tab with lesson timestamps and a playable chord guide | [To Build a Home](to-build-a-home/build.py) and its [fingerings](to-build-a-home/chords.py) |
| One set of chords with several picking or strumming patterns | [Danny’s Song](dannys-song/chords.py) |
| Video lesson with chord diagrams | [Your Song](your-song/README.md#process) or [Gild the Lily](gild-the-lily/build.py) for multiple videos |

1. Create a lowercase, hyphenated song folder. Check the source for tuning, capo, tempo, repeats
   and section boundaries. For a PDF, compare the rendered pages with the transcription to catch
   stacked notes, ties and chord placement. Record any inferred timing or fingering in the song’s README.
2. For playable tabs, keep the arrangement in `score.py` and use `build.py` to turn it into a standalone page.
   Add `lyrics.py`, `chords.py` or song-specific CSS as needed. Include the source credit and
   rebuild command. When the original PDF is part of the published sheet, link it as `tab.pdf`.
3. Add a card to [index.html](index.html) and a row to [Songs](#songs). Use relative folder links
   such as `shallow/` for the main page and explicit filenames such as `to-build-a-home/chords.html`
   for additional pages.

## Shared practice tools

The root [practice/](practice/) directory contains reusable code. A song’s own `practice/`
directory holds a separate sheet for that song.

- [notation.py](practice/notation.py) builds the tab and timing data. A quarter note is 24 ticks.
  Tab strings run from 1 (high E) to 6 (low E). [player.js](practice/player.js) reads the inline
  `score-data` and drives audio, highlighting and loops. Displayed bar numbers start at 1.
  Playback indices in `order` start at 0 and can repeat.
- [chordbox.py](practice/chordbox.py) draws shapes and [chordguide.py](practice/chordguide.py)
  makes them playable. Diagram arrays run from low E to high E. Use `None` for skipped strings,
  `0` for open strings and finger numbers 1–4 for index through pinky.
- [vocals.py](practice/vocals.py) places lyrics. [lesson.py](practice/lesson.py) and
  [lesson-player.js](practice/lesson-player.js) provide the docked video player.
  Older lesson guides embed their own player code.

## Checking and publishing

Generators inline shared code and styles into the HTML. Rebuild the pages affected by your change
and review `git diff --stat`. A full rebuild can pick up earlier shared changes on unrelated pages.

Open the sheet from the local setlist at desktop and phone widths. Check the notation against the
source, play a section, loop a phrase and test any chord or video links. Check print preview for
printable sheets. Commit the generated HTML with its source.

GitHub Pages serves the repository root from `main`. A push to `main` publishes the committed files.
After the [Pages deployment](https://github.com/brendansudol/setlist/actions) succeeds, follow the
song link from the [live setlist](https://bsudol.com/setlist/).

## Credit

Each song’s notes credit its sources. YouTube’s embedded player handles video playback.
The Flight of the Conchords sing-along pairs the supplied lyrics with a simplified guitar part.
The diagrams are original drawings.

Arrangements include [Acoustic Academy’s To Build a Home lesson](to-build-a-home/README.md),
[Zebechek’s Flight of the Conchords lesson](the-most-beautiful-girl-in-the-room/README.md),
[Six String Fingerpicking’s Heart of Life lessons](heart-of-life/README.md#interactive-practice-sheet),
[Chris Murrin’s Your Song arrangement](your-song/README.md#interactive-tab),
[B-RoM’s Gild the Lily arrangement](gild-the-lily/practice/README.md),
[Daniel Chavez’s Thugz Mansion patterns](thugz-mansion/README.md) and
[the Jerry’s Guitar Bar arrangement of Danny’s Song](dannys-song/README.md#interactive-practice-sheet).
