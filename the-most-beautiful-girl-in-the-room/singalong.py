"""A one-guitar vocal arrangement. Bracketed chords land on the next syllable."""
import re
from html import escape

from practice.chordbox import chordbox
from score import GRIPS


SECTIONS = (
    ("verse-1", "Verse 1", """[Dmaj7] Looking 'round the [Amaj7]room I can tell that [Bm7]you
Are the most [A6]beautiful [Em/A]girl in the... [Dmaj7]room [Amaj7]
[Bm7] (In the whole wide [A6]room) [Em/A]

[Dmaj7] And when you're on the [Amaj7]street
Depending on the [Bm7]street
I bet you are [Amaj7]defi[Stop]nitely in the top three [Lick]
[Dmaj7]Good looking girls on the [Amaj7]street
[Bm7] Depending on the [A6]street [Em/A]

[Dmaj7] And when I saw you at my [Amaj7]mate's place
I thought, "[A6]What. is. she. doin' [Stop]
At my [Dmaj7]mate's place?"
[Amaj7]How did Dave get a [Bm7]hottie like that to a [A6]party like [Em/A]this?
Good one [Dmaj7]Dave [Amaj7]
(You're a [Bm7]legend Dave) [A6] [Em/A]

[Dmaj7] I ask Dave if he's [Amaj7]gonna make a move on you
[Bm7] He's not sure I said "[A6]Dave do you [Em/A]mind if [Dmaj7]I do?"
He [Amaj7]says he doesn't mind
But I can [Bm7]tell he kinda minds
But I'm [A6]gonna do it [Em/A]anyway

[Dmaj7] I see you standing all a[Amaj7]lone by the stereo
[Bm7] I dim the lights down to [A6]very low [Em/A]here we go"""),
    ("chorus", "Chorus", """[Dmaj7] You're so [Amaj7]beautiful (beautiful)
[Bm7] You could be a [A6]wait[Em/A]ress
[Dmaj7] You're so [Amaj7]beautiful (beautiful)
[Bm7] You could be an [A6]air ho[Em/A]stess in the six[Dmaj7]ties
You're so [Amaj7]beautiful
[Bm7] You could be a [A6]part [Em/A]time [Dmaj7]model [Amaj7]"""),
    ("post-chorus", "Post-chorus", """And then I [Bm7]seal the deal
I do my [A6]moves
I do my [Em/A]dance moves [Amaj7]
Both of my [Dm]dance moves

[Amaj7] [Dm]"""),
    ("bridge", "Bridge", """[Amaj7] It's twelve-oh-two
Just me and you
[Dm] And seven other dudes
Around you on the [Amaj7]dance-floor
I draw you near
Let's get out of here
[Dm] Let's get in a cab
I'll buy you a kebab"""),
    ("verse-2", "Verse 2", """[Dmaj7] And I can't be[Amaj7]lieve
That I'm [Bm7]sharing a kebab with the most [A6]beautiful [Em/A]girl
I have [Dmaj7]ever seen... with a ke[Amaj7]bab [Bm7] [A6] [Em/A]

[Dmaj7] Why don't we [Amaj7]leave?
Let's [Bm7]go to my house and we can [A6]feel each other [Em/A]up on the [Dmaj7]couch
Oh no, I [Amaj7]don't mind taking it [Bm7]slow [A6] [Em/A]"""),
    ("final-chorus", "Final chorus", """[Dmaj7] Because you're so beautiful
Like a, tree
Or a high class prostitute
You're so beautiful
You could be a part time [Bm7]model

But you'd [Dmaj7]probably still have to keep your normal job
A part time [Bm7]model
Spending [Dmaj7]part of your time modelling
And part of your time next to me [Dmaj7]"""),
    ("outro", "Outro", """[Amaj7] [Bm7] [Lick] [Dmaj7]

[Amaj7] And the [Bm7]rest of your time doing your [A6]normal job [Em/A] [Dmaj7] [Amaj7]
[Bm7] My place is [A6]usually ti[Em/A]dier than this [Dmaj7]

[Amaj7] [Bm7] [A6] [Em/A]
[Dmaj7] [Amaj7] [Bm7] [Amaj7]"""),
)


def familiar(name):
    grip = GRIPS[name]
    return dict(name=name, frets=grip.frets, fingers=grip.fingers)


SHAPES = {
    chord["name"]: chord for chord in (
        familiar("Dmaj7"), familiar("Amaj7"),
        dict(name="Bm7", frets=(None, 2, 4, 2, 3, 2), fingers=(0, 1, 3, 1, 2, 1), barre=(1, 1, 5, 2)),
        familiar("A6"),
        dict(name="Em/A", frets=(None, 0, 5, 4, 5, 0), fingers=(0, 0, 2, 1, 3, 0)),
        dict(name="Dm", frets=(None, None, 0, 2, 3, 1), fingers=(0, 0, 0, 2, 3, 1)),
        dict(name="A13", frets=(None, 0, 7, 0, 7, None), fingers=(0, 0, 1, 0, 3, 0)),
        dict(name="A7", frets=(None, 0, 5, 0, 5, 0), fingers=(0, 0, 1, 0, 3, 0)),
    )
}

ALBUM = "https://flightoftheconchords.bandcamp.com/track/the-most-beautiful-girl-in-the-room"
RECORDING = "https://www.youtube.com/watch?v=X3T1SDMzAb8"

# Seek just before the first relevant attack so the player can hear the entrance.
SECTION_CUES = {
    "verse-1": (21, "Play Dmaj7, count one slow beat, then start singing."),
    "chorus": (95, "Let the guitar lead. Leave one slow beat between the opening Dmaj7 and the first word. Do the same on Bm7 before each reply."),
    "post-chorus": (117, "After the last sung line, play the two chords on dashes for four slow beats each."),
    "bridge": (135, "Keep the four-beat changes going through the vocal pickups."),
    "verse-2": (148, "Keep counting through the gaps after the kebab line and the last held note."),
    "final-chorus": (175, "Hit Dmaj7 and let it ring. Leave room for the bass and voice until the strummed Bm7 on “model”. Near the end, let “time” hang. Come back in on the held “me”."),
    "outro": (206, "Count two slow beats per chord through the opening fill. In the last two lines of chords, play A6 and Em/A for one beat each. Let the final Amaj7 ring."),
}


def album_heading(anchor, title, seconds):
    stamp = f"{seconds // 60}:{seconds % 60:02}"
    return (f'<header><h2 id="{anchor}-title">{title}</h2>'
            f'<a class="album-seek" href="{RECORDING}&amp;t={seconds}s" '
            f'aria-label="Hear {title} on the album at {stamp}">{stamp} ↗</a></header>')


def vocal_line(line):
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
                assert chord in SHAPES or chord in ("Stop", "Lick"), chord
                cls = "change cue" if chord in ("Stop", "Lick") else "change"
                label = f'<b class="{cls}">{escape(chord)}</b>'
            pieces.append(f'<span class="syllable">{label}<span class="sung">{escape(lyric)}</span></span>')
        words.append('<span class="word">' + ''.join(pieces) + '</span>')
    return '<p class="vocal-line">' + ' '.join(words) + '</p>'


def singalong_body(strings):
    jumps = []
    sections = []
    for anchor, title, text in SECTIONS:
        jumps.append(f'<a href="#{anchor}">{title}</a>')
        stanzas = []
        for stanza in text.split("\n\n"):
            lines = ''.join(vocal_line(line) for line in stanza.splitlines())
            stanzas.append(f'<div class="stanza">{lines}</div>')
        seconds, cue = SECTION_CUES[anchor]
        sections.append(f'<section class="vocal-section" id="{anchor}" aria-labelledby="{anchor}-title">'
                        f'{album_heading(anchor, title, seconds)}<div><p class="section-cue">{escape(cue)}</p>'
                        f'{"".join(stanzas)}</div></section>')
    diagrams = []
    for name, shape in SHAPES.items():
        frets = ''.join('x' if fret is None else str(fret) for fret in shape["frets"])
        diagrams.append(f'<figure><figcaption>{name}</figcaption>{chordbox(shape, strings, capo=False)}'
                        f'<samp>{frets}</samp></figure>')
    return f'''<div class="vocal-tools">
<p>Play each chord on the syllable beneath it. A dash (–) marks a change between words or while a note is held. <strong>Stop</strong> means mute the strings. <strong>Lick</strong> means play the opening guitar fill.</p>
<p>Follow the <a href="{ALBUM}">2008 album recording</a> at about <strong>72 bpm</strong>. Tap a section time to hear its entrance.</p>
<nav aria-label="Jump to a song section">{' '.join(jumps)}</nav>
<details><summary>Chord shapes</summary><p>1 index · 2 middle · 3 ring · 4 pinky. ○ open · × skip.</p><p>For A6 → Em/A, slide the three fretted notes two frets toward the nut. Keep the open A and high e ringing.</p><div class="vocal-shapes">{''.join(diagrams)}</div></details>
</div>
<section class="vocal-section pickup" aria-labelledby="intro-title">{album_heading("intro", "Intro", 0)}
<div><p class="section-cue">Start with the <a href="index.html#bar-4">opening lick</a>. Then play these three shapes three times, giving each shape two slow beats.</p>
<p class="intro-bars"><span>Dmaj7</span><span>Amaj7</span><span>Bm7</span></p>
<p class="count">End passes 1 and 3 with the lick. End pass 2 with A13 → A7, one slow beat each.</p></div></section>
{''.join(sections)}
<footer class="source"><p>Words by Bret McKenzie and Jemaine Clement. Chord symbols give playable one-guitar shapes. Timing follows the guitar, bass and vocal on the <a href="{ALBUM}">2008 studio recording</a>.</p></footer>'''
