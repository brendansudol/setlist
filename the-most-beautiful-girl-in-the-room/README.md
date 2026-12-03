# The Most Beautiful Girl (in the Room)

[Full-song tab with lyrics](album-tab.html) · [Lesson practice sheet](index.html) · [Chord guide](chords.html) · [Sing-along](sing-along.html) · [Zebechek’s guitar lesson](https://www.youtube.com/watch?v=ubFQbLjjdoc)

The 27-bar practice arrangement follows the shapes and fills in the linked lesson, in standard tuning without a capo. The frets were checked against the instructor’s descriptions, fretting hand and played pitches. The chord symbols name the sounding voicings, including the open strings.

| Practice bars | What to listen for | Lesson |
|---|---|---|
| 1–4 | High Dmaj7, the two movable minor shapes and the four hammer-ons | [First shape](https://www.youtube.com/watch?v=ubFQbLjjdoc&t=19s) · [Lick breakdown](https://www.youtube.com/watch?v=ubFQbLjjdoc&t=96s) · [Played together](https://www.youtube.com/watch?v=ubFQbLjjdoc&t=111s) |
| 5–8 | A6 to Amaj7 in place of the lick | [Turnaround](https://www.youtube.com/watch?v=ubFQbLjjdoc&t=148s) |
| 9–12 | Moving the Amaj7 grip up one fret over the open A and e strings | [Dance break](https://www.youtube.com/watch?v=ubFQbLjjdoc&t=234s) |
| 13–22 | Bm barre, second-position Dmaj7 and open E | [Bm fingering](https://www.youtube.com/watch?v=ubFQbLjjdoc&t=291s) · [Played together](https://www.youtube.com/watch?v=ubFQbLjjdoc&t=336s) |
| 23–27 | Return to the verse and finish on open A | [Closing passage](https://www.youtube.com/watch?v=ubFQbLjjdoc&t=359s) |

The instructor leaves strumming to the player. The tab supplies a repeatable eighth-note pattern and a 100 bpm starting tempo. The dance break and final verse return are written once each for looping. The guide distinguishes the two Dmaj7 fingerings and links each diagram to its first practice bar.

On the hosted chord guide, choose **Watch the video lesson** or any **Lesson at** timestamp to open the video beside the diagrams on a wide screen or above them on a phone. The speed button cycles through 1×, 0.75× and 0.5×. Use **Loop from here** and **Loop to here** to repeat part of the video. Tap the time range to clear it. When the guide is opened directly from disk, the timestamps open on YouTube.

The sing-along follows the [2008 album recording](https://flightoftheconchords.bandcamp.com/track/the-most-beautiful-girl-in-the-room) at roughly 72 bpm. Its intro, vocal pickups, dance interlude and ending follow that performance. Timing was estimated by aligning the supplied words to the vocal and comparing them with guitar and bass attacks in the mix and separated stems. Gradual decays and changes under sustained vowels are approximate. Chord diagrams give simplified one-guitar voicings.

In `singalong.py`, attach a bracketed chord to the syllable where the change lands. Put it on a separate token for a change in a gap or under a held note. The sheet renders a dash in that position. Section timestamps open the album track just before each entrance.

The full-song tab lays out the album from the opening lick to the last ringing Amaj7 in 145 two-beat practice bars. Both the tab and the sing-along use the A6 → Em/A turnaround from [Lukey’s cover](https://www.youtube.com/watch?v=GNIgoZ0kfBM&t=61s). Play `x07670` for one beat, then slide the three fretted notes two frets toward the nut to `x05450` for the next beat. The displayed guitar part and synthesized playback share the same score. Words come from the sing-along. In `album-vocal-ticks.txt`, each word has a start and end in ticks from the first pickup (24 ticks per beat). A slash separates the parts of a word that straddles a marked change. These cues follow the playback tempo and the selected loop.

Run `python3 -B the-most-beautiful-girl-in-the-room/build.py` from the repository root to regenerate all four standalone pages.
