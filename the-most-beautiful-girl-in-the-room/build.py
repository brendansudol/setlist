#!/usr/bin/env python3
"""Build the lesson's rhythm-strip player and companion chord guide."""
import json
import sys
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from practice.chordbox import chordbox
from practice.notation import ASSETS, QUARTER, WHOLE, bar_button, passage_heading, practice_controls, timeline
from practice.vocals import lyric_underlay
import album
from score import BPM, GRIPS, PASSAGES, SOURCE, VIDEO_ID
from singalong import ALBUM, RECORDING, singalong_body

TITLE = "The Most Beautiful Girl (in the Room)"
ARTIST = "Flight of the Conchords"
STRINGS = ("E", "A", "D", "G", "B", "e")


def lesson_link(seconds, part=None, label=None):
    attrs = f' data-t="{seconds}" data-part="{escape(part)}"' if part else ""
    text = label or f"Lesson at {seconds // 60}:{seconds % 60:02d}"
    return f'<a href="{SOURCE}&amp;t={seconds}s"{attrs}>{escape(text)}</a>'


def lesson_dock():
    jumps = [lesson_link(19, "Chord shapes", "Shapes"), lesson_link(96, "Hammer-ons", "Hammer-ons")]
    jumps.extend(lesson_link(seconds, name, name) for name, seconds, _, _ in PASSAGES[1:])
    return f'''<aside class="player" id="player" data-video="{VIDEO_ID}" aria-label="Lesson video" hidden>
<div class="player-in"><div class="player-frame">
<div id="player-video"></div>
<div class="player-msg" id="player-msg" hidden><span id="player-msg-text" role="status"></span>
<a id="player-msg-link" href="{SOURCE}">Open this part on YouTube</a></div></div>
<div class="player-bar"><p class="player-title" id="player-title" aria-live="polite"></p>
<nav class="player-jumps" aria-label="Jump within the lesson">{''.join(jumps)}</nav>
<button type="button" class="pbtn" id="player-speed" aria-label="Playback speed 1×. Change speed." disabled>1×</button>
<button type="button" class="pbtn" id="player-loop" aria-pressed="false" disabled>Loop from here</button>
<button type="button" class="pbtn pbtn-x" id="player-close" aria-label="Close the video">×</button>
</div></div></aside>'''


SONG_PAGES = {"Practice sheet": "index.html", "Full-song tab + lyrics": "album-tab.html",
              "Chord guide": "chords.html", "Sing-along": "sing-along.html"}


def page(kind, body, scripts="", dock=""):
    links = ['<a href="../index.html">Setlist</a>']
    links.extend(f'<a href="{url}">{name}</a>' for name, url in SONG_PAGES.items() if name != kind)
    crumb = '<span aria-hidden="true"> / </span>'.join(links)
    styles = (ASSETS / 'songbook.css').read_text()
    if kind in ("Chord guide", "Sing-along"):
        styles += (HERE / 'diagrams.css').read_text()
    if kind == "Chord guide":
        styles += (HERE / 'guide.css').read_text()
    if kind == "Sing-along":
        styles += (HERE / 'singalong.css').read_text()
    if kind == "Full-song tab + lyrics":
        styles += (HERE / 'album.css').read_text() + (ASSETS / 'vocals.css').read_text()
    return f'''<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE} · {kind}</title>
<style>{styles}</style>
</head><body>{dock}
<nav class="breadcrumb" aria-label="Song navigation">{crumb}</nav>
<main><header class="top"><div><p class="artist">{ARTIST}</p><h1 style="text-wrap: balance">{TITLE}</h1></div>
<p class="meta">{kind} · Standard tuning · No capo</p></header>
{body}
</main>{scripts}
</body></html>
'''


def player_script(scores, **options):
    payload = json.dumps(dict(beat=QUARTER, bars=scores, ringBars=len(scores), **options), separators=(",", ":"))
    return f'<script id="score-data" type="application/json">{payload}</script>\n<script>{(ASSETS / "player.js").read_text()}</script>'


def build_album():
    total = sum(len(bars) for _, bars in album.PASSAGES)
    vocals = album.vocal_beats(total)
    scores, passages, sections = [], [], []
    for title, bars in album.PASSAGES:
        first = len(scores) + 1
        buttons = []
        for bar in bars:
            i = len(scores)
            assert sum(s.ticks for s in bar.steps) == album.BAR_TICKS
            events = timeline(bar, None, strummed=True)
            changes = {0, *(tick for tick, _ in bar.changes)}
            for step, event in zip(bar.steps, events):
                if step.ties:
                    event["release"] = []
                elif event["at"] in changes:
                    event["cut"] = True
            words = lyric_underlay(i, vocals[2*i:2*i+2])
            buttons.append(bar_button(i, bar, events, sixteenths=True, lyrics=words))
            scores.append(events)
        last = len(scores)
        sections.append((first, last, title))
        seconds = int((first - 1) * 120 / album.BPM + .32)
        passages.append(f'<section class="passage" aria-labelledby="section-{first}">'
                        f'{passage_heading(first, last, title)}'
                        f'<a class="album-time" href="{RECORDING}&amp;t={seconds}s" '
                        f'aria-label="Hear {escape(title)} on the album at {seconds//60}:{seconds%60:02}">'
                        f'{seconds//60}:{seconds%60:02} on the album ↗</a>'
                        f'<div class="tab">{"".join(buttons)}</div></section>')
    body = f'''<p class="reading-key">Count two slow beats per bar. Sing the words under each beat as they light up. A dash holds the last syllable.</p>
<div class="practice album-score vocal-score" role="region" aria-label="Interactive guitar tab and lyrics">
{practice_controls(album.BPM, sections, "Whole song")}{''.join(passages)}</div>
<footer class="source"><p>One-guitar practice arrangement of the <a href="{ALBUM}">2008 studio recording</a>. The player sounds the guitar part and leaves the vocal to you. The strums are simplified. <a href="sing-along.html">Lyrics and chord diagrams</a></p></footer>'''
    kind = "Full-song tab + lyrics"
    (HERE / SONG_PAGES[kind]).write_text(page(kind, body, player_script(scores, hasLyrics=True, sustainBeats=6)))
    return total


def build():
    scores, sections, passages, links, first_use = [], [], [], [], {}
    for name, seconds, note, measures in PASSAGES:
        first = len(scores) + 1
        buttons = []
        for bar in measures:
            number = len(scores) + 1
            assert sum(step.ticks for step in bar.steps) == WHOLE
            assert all(len(dict(step.notes)) == len(step.notes) for step in bar.steps)
            assert all(1 <= s <= 6 and (f == "x" or 0 <= f <= 24)
                       for step in bar.steps for s, f in step.notes)
            for chord in [bar.chord, *(ch for _, ch in bar.changes)]:
                if chord in GRIPS:
                    first_use.setdefault(chord, number)
            events = timeline(bar, None, strummed=True)
            boundaries = {0, *(t for t, _ in bar.changes)}
            for event in events:
                if event["at"] in boundaries:
                    event["cut"] = True
            buttons.append(bar_button(len(scores), bar, events))
            scores.append(events)
        last = len(scores)
        sections.append((first, last, name))
        passages.append(f'''<section class="passage" aria-labelledby="section-{first}">
{passage_heading(first, last, name)}<div class="tab">{''.join(buttons)}</div>
<p class="lesson">{escape(note)} {lesson_link(seconds)}</p></section>''')
        links.append(f'<li><a href="index.html#section-{first}">{escape(name)} · bars {first}–{last}</a>'
                     f'{lesson_link(seconds, name)}</li>')

    scripts = player_script(scores)
    practice = f'''<div class="practice" role="region" aria-label="Interactive tablature">
{practice_controls(BPM, sections, "Whole practice sheet")}{''.join(passages)}</div>
<section><h2>Playing the groove</h2><p>The instructor leaves the strum up to you. This sheet uses a downstroke on each beat and light upstrokes on the “&amp;” after 2 and 3. Π marks a downstroke and V an upstroke. Follow the blocks below the count to see how long each stroke lasts.</p>
<p>For the opening fill, pick on the beat and hammer on the “&amp;”. <a href="{SOURCE}&amp;t=96s">Watch the four hammer-ons at 1:36</a>.</p></section>
<footer class="source"><p>Practice arrangement from <a href="{SOURCE}">Zebechek’s video lesson</a>. The examples use a steady 4/4 count at {BPM} bpm. Loop a section to repeat it as long as you need. <a href="chords.html">Chord shapes and fingering</a></p></footer>'''
    (HERE / 'index.html').write_text(page("Practice sheet", practice, scripts))

    cards = []
    assert set(first_use) == set(GRIPS)
    for name, grip in GRIPS.items():
        assert len(grip.frets) == len(grip.fingers) == 6
        assert all(bool(fret) == bool(finger) for fret, finger in zip(grip.frets, grip.fingers))
        chord = dict(name=name, frets=grip.frets, fingers=grip.fingers)
        if grip.barre:
            chord["barre"] = grip.barre
        frets = ' '.join('×' if f is None else str(f) for f in grip.frets)
        bar = first_use[name]
        cards.append(f'''<article class="grip">
<header><h3>{escape(name)}</h3><span class="frets" aria-label="Frets from low E to high e">{frets}</span></header>
<div class="shape-body">{chordbox(chord, STRINGS, capo=False)}<p>{escape(grip.tip)}</p></div>
<div class="shape-links"><a href="index.html#bar-{bar}">Loop bar {bar}</a>{lesson_link(grip.seconds, name)}</div></article>''')
    guide = f'''<section><h2>Shape by shape</h2>
<p>Start with Dmaj7, Amaj7 and Bm11/A. Strum each one once. Listen for the bass moving from open D to open A, then keep that A ringing as your fretting hand slides down two frets. <a href="index.html#section-1">Practice the opening</a>.</p>
<p>{lesson_link(0, "Zebechek’s lesson", "Watch the video lesson")} or choose the timestamp on a chord below.</p>
<p class="note">Read each box from low E to high e. The finger numbers are 1 for index, 2 for middle, 3 for ring and 4 for pinky. An open circle means play the open string. Skip strings marked ×.</p>
<div class="grips">{''.join(cards)}</div></section>
<section><h2>Practice the changes</h2><ul class="practice-links">{''.join(links)}</ul></section>
<footer class="source"><p>Shapes and lesson links follow <a href="{SOURCE}">Zebechek’s guitar lesson</a>. Fingerings include practice suggestions for the changes.</p></footer>'''
    video_script = f'<script>{(HERE / "lesson-player.js").read_text()}</script>'
    (HERE / 'chords.html').write_text(page("Chord guide", guide, video_script, lesson_dock()))
    (HERE / SONG_PAGES["Sing-along"]).write_text(page("Sing-along", singalong_body(STRINGS)))
    album_bars = build_album()
    print(f"Built {len(scores)} lesson bars, {len(cards)} chord diagrams, the sing-along and {album_bars} album bars.")


if __name__ == "__main__":
    build()
