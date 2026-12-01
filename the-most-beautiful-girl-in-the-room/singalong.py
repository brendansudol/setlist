"""A one-guitar vocal arrangement. Bracketed chords land on the next syllable."""
import re
from html import escape

from practice.chordbox import chordbox
from score import GRIPS


SECTIONS = (
    ("verse-1", "Verse 1", """[Dmaj7]Looking 'round the [Amaj7]room I can tell that [Bm7]you
Are the most [Amaj7]beautiful [A7]girl in the... [Dmaj7]room [Amaj7]
([Bm7]In the whole wide [Amaj7]room) [A7]

[Dmaj7]And when you're on the [Amaj7]street
Depending on the [Bm7]street
I bet you are [Amaj7]definitely [Stop]in the top three
[Dmaj7]Good looking girls on the [Amaj7]street
[Bm7]Depending on the [Amaj7]street [A7]

[Dmaj7]And when I saw you at my [Amaj7]mate's place
I thought, "[Bm7]What. is. she. doin'
[Stop]At my mate's [Dmaj7]place?"
[Amaj7]How did Dave get a [Bm7]hottie like that to a [Amaj7]party like [A7]this?
Good one [Dmaj7]Dave [Amaj7]
(You're a [Bm7]legend [Amaj7]Dave) [A7]

[Dmaj7]I ask Dave if he's [Amaj7]gonna make a move on you
[Bm7]He's not sure I said "[Amaj7]Dave do you [A7]mind if [Dmaj7]I do?"
He [Amaj7]says he doesn't mind
But I can [Bm7]tell he kinda minds
But I'm [Amaj7]gonna do it [A7]anyway

[Dmaj7]I see you standing [Amaj7]by the stereo
[Bm7]I dim the lights down to [Amaj7]very low [A7]here we go"""),
    ("chorus", "Chorus", """[Dmaj7]You're so [Amaj7]beautiful (beautiful)
[Bm7]You could be a [Amaj7]waitress [A7]
[Dmaj7]You're so [Amaj7]beautiful (beautiful)
[Bm7]You could be an [Amaj7]air ho[A7]stess in the [Dmaj7]60s
You're so [Amaj7]beautiful
[Bm7]You could be a [Amaj7]part [A7]time [Dmaj7]model [Amaj7]"""),
    ("post-chorus", "Post-chorus", """And then I [Bm7]seal the deal
I do my [Amaj7]moves
I do my [A7]dance moves
[Amaj7]Both of my dance [Dm]moves"""),
    ("bridge", "Bridge", """[Amaj7]It's twelve-oh-two
Just me and you
[Dm]And seven other dudes
Around you on the [Amaj7]dance-floor
I draw you near
Let's get out of here
[Dm]Let's get in a cab
I'll buy you a kebab"""),
    ("verse-2", "Verse 2", """[Dmaj7]And I can't be[Amaj7]lieve
That I'm [Bm7]sharing a kebab with the most [Amaj7]beautiful [A7]girl
I have [Dmaj7]ever seen... with a ke[Amaj7]bab [Bm7]

[Dmaj7]Why don't we [Amaj7]leave?
Let's [Bm7]go to my house and we can [Amaj7]feel each other [A7]up on the [Dmaj7]couch
Oh no, I [Amaj7]don't mind taking it [Bm7]slow"""),
    ("final-chorus", "Final chorus", """[Dmaj7]Because you're so [Amaj7]beautiful
Like a, [Bm7]tree [Amaj7] [A7]
Or a [Dmaj7]high class prostitute
You're so [Amaj7]beautiful
[Bm7]You could be a [Amaj7]part [A7]time [Bm7]model

But you'd [Dmaj7]probably still have to keep your normal job
A part time [Bm7]model
Spending [Dmaj7]part of your time modelling
And part of your time next to [Dmaj7]me"""),
    ("outro", "Outro", """[Amaj7]And the [Bm7]rest of your time doing your normal job
[Bm7]My [Amaj7]place is [A7]usually tidier than [Dmaj7]this [Amaj7] [Bm7] [A]"""),
)


def familiar(name):
    grip = GRIPS[name]
    return dict(name=name, frets=grip.frets, fingers=grip.fingers)


SHAPES = {
    chord["name"]: chord for chord in (
        familiar("Dmaj7"), familiar("Amaj7"),
        dict(name="Bm7", frets=(None, 2, 4, 2, 3, 2), fingers=(0, 1, 3, 1, 2, 1), barre=(1, 1, 5, 2)),
        dict(name="A7", frets=(None, 0, 5, 0, 5, 0), fingers=(0, 0, 1, 0, 3, 0)),
        dict(name="Dm", frets=(None, None, 0, 2, 3, 1), fingers=(0, 0, 0, 2, 3, 1)),
        familiar("A"),
        dict(name="A13", frets=(None, 0, 7, 0, 7, None), fingers=(0, 0, 1, 0, 3, 0)),
    )
}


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
                assert chord in SHAPES or chord == "Stop", chord
                cls = "change stop" if chord == "Stop" else "change"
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
        sections.append(f'<section class="vocal-section" id="{anchor}" aria-labelledby="{anchor}-title">'
                        f'<h2 id="{anchor}-title">{title}</h2><div>{"".join(stanzas)}</div></section>')
    diagrams = []
    for name, shape in SHAPES.items():
        frets = ''.join('x' if fret is None else str(fret) for fret in shape["frets"])
        diagrams.append(f'<figure><figcaption>{name}</figcaption>{chordbox(shape, strings, capo=False)}'
                        f'<samp>{frets}</samp></figure>')
    return f'''<div class="vocal-tools">
<p>Change chords on the word below each symbol. Keep strumming until the next change. <strong>Stop</strong> means mute the strings while you sing.</p>
<nav aria-label="Jump to a song section">{' '.join(jumps)}</nav>
<details><summary>Chord shapes</summary><p>1 index · 2 middle · 3 ring · 4 pinky. ○ open · × skip.</p><div class="vocal-shapes">{''.join(diagrams)}</div></details>
</div>
<section class="vocal-section pickup" aria-labelledby="intro-title"><h2 id="intro-title">Intro</h2>
<div><p class="intro-bars"><span>Dmaj7</span><span>Amaj7</span><span>Bm7</span><span>A13 · A7</span></p>
<p class="count">One bar each. In the last bar play A13 on 1 and A7 on 3.</p></div></section>
{''.join(sections)}
<footer class="source"><p>Words by Bret McKenzie and Jemaine Clement. This one-guitar chart uses the Amaj7 → A7 verse turnaround.
<a href="https://www.songsterr.com/a/wsa/flight-of-the-conchords-most-beautiful-girl-in-the-room-chords-s186190">TV-version chord chart</a> ·
<a href="https://strumfy.com/en/song/flight-of-the-conchords/the-most-beautiful-girl-in-the-room-22929">Album-version cues</a></p></footer>'''
