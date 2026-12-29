#!/usr/bin/env python3
"""Build the lesson's rhythm-strip player and companion chord guide."""
import json
import sys
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from practice.chordbox import chordbox
from practice.lesson import video_dock
from practice.notation import (ASSETS, LOOP_ICON, QUARTER, WHOLE, bar_button, passage_heading,
                               practice_controls, section_range, timeline)
from practice.vocals import lyric_underlay
import album
import video_fills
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
    return video_dock(VIDEO_ID, "Zebechek’s guitar lesson", jumps)


SONG_PAGES = {"Practice sheet": "./", "Full-song tab + lyrics": "album-tab.html",
              "Chord guide": "chords.html", "Sing-along": "sing-along.html"}


def page(kind, body, scripts="", dock=""):
    links = ['<a href="../">Setlist</a>']
    links.extend(f'<a href="{url}">{name}</a>' for name, url in SONG_PAGES.items() if name != kind)
    crumb = '<span aria-hidden="true"> / </span>'.join(links)
    styles = (ASSETS / 'songbook.css').read_text()
    if kind in ("Chord guide", "Sing-along"):
        styles += (HERE / 'diagrams.css').read_text()
    if kind == "Chord guide":
        styles += (HERE / 'guide.css').read_text() + (ASSETS / 'lesson-player.css').read_text()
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


def guitar_events(bar):
    events = timeline(bar, None, strummed=True)
    changes = {0, *(tick for tick, _ in bar.changes)}
    # Let a picked line over a chord keep its bass. A solo lead must release
    # the high e string when the last hammer-on pair moves to B.
    solo = len(bar.steps[0].notes) == 1
    if bar is video_fills.pickup:
        changes.add(events[-2]["at"])
    for index, (step, event) in enumerate(zip(bar.steps, events)):
        if step.tech == "slide":
            # Clear the thinner strings when the slide starts. Leave the open
            # A under the D-string descent and the open G under the B ascent.
            string, _ = step.notes[0]
            events[index - 1]["release"] = list(range(1, string + 1))
        if step.ties:
            event["release"] = []
        elif event["at"] in changes or (solo and len(step.notes) == 1):
            event["cut"] = True
    return events


INTRO_LOOPS = (
    (5, 5, "Hammer-ons"),
    (4, 6, "Lead into Dmaj7"),
    (8, 10, "Chords into Dmaj7"),
)
ROOM_LOOPS = (
    (18, 18, "First “room”"),
    (17, 18, "With lead-in"),
)


def fill_loops(drills):
    buttons = ''.join(
        f'<button type="button" class="section-loop" data-loop="{first}-{last}" '
        f'aria-label="Loop {name}, {section_range(first, last)}">'
        f'{LOOP_ICON}<span>{name}</span> {section_range(first, last)}</button>'
        for first, last, name in drills)
    return f'<div class="fill-loops" role="group" aria-label="Choose a practice loop, then press Play">{buttons}</div>'


def intro_fills():
    return f'''<details class="intro-fills">
<summary>Practice the two intro endings</summary>
<div id="intro-endings">
<p><strong>Lead · bars 5 and 13.</strong> Pick on <b>1 &amp; 2 &amp;</b> and hammer the second note of each pair. Use index and middle for 9h10, then index and ring for the wider pairs. Move across to B for the last pair, muting high e as you go.</p>
<p><strong>Chords · bar 9.</strong> Leave G open. Put index on D and ring on B at fret 7. Move both to fret 5 on beat 2. Both endings lead back to Dmaj7.</p>
{fill_loops(INTRO_LOOPS)}
<p class="note">Practice the <a href="./#bar-4">four hammer-ons in the lesson</a> or skip to the <a href="#bar-18">rising fill in verse 1</a>.</p>
</div></details>'''


def room_study(button):
    options = ''.join(f'<option value="{key}">{escape(label)}</option>'
                      for key, label, _ in album.ROOM_PARTS)
    return f'''<div class="room-study" id="bar-18">{button}
<aside class="room-fill" aria-label="Verse 1 guitar fill">
<div class="fill-head"><h3>Before “room”</h3>
<label>Bar 18 <select id="pattern">{options}</select></label></div>
<p data-for-pattern="fill lead">After “in the,” pick the high e string at frets <strong>5, 7, 9</strong> on <strong>1 e &amp;</strong>. Try index, middle and ring, moving toward the body. At each dot, ease off the fret to cut the note short. Hold 9 through “a.”</p>
<p data-for-pattern="fill">Strum <strong>Dmaj7</strong> on <strong>2</strong> as you sing “room.” Start from open D with middle on G6, ring on B7 and index on high e5.</p>
<p data-for-pattern="lead" hidden>Stop the high e string on <strong>2</strong> and leave space for “room.” Try <strong>With lead-in</strong> to practice coming out of Em/A.</p>
<p data-for-pattern="strum" hidden>Keep <strong>Dmaj7</strong> for both beats. Set middle on G6, ring on B7 and index on high e5. Start each downstroke on open D and brush just the top three strings on the way up.</p>
<p data-for-pattern="strum" hidden>Sing “room” on the downstroke on <strong>2</strong>. Switch to <strong>Fill + Dmaj7</strong> to hear the three single notes take the place of the first beat.</p>
</aside>
<div class="fill-actions">{fill_loops(ROOM_LOOPS)}
<p class="note"><a href="https://www.youtube.com/watch?v=am4K_aZRe4g&amp;t=14s">Edmond Brothers · 0:14 ↗</a>
<a href="https://www.youtube.com/watch?v=9jLDZjMF3tk&amp;t=26s">Flight of the Conchords · 0:26 ↗</a></p></div>
</div>'''


def video_guide():
    rows = []
    parts = {}
    for study in video_fills.STUDIES:
        examples = []
        for first, seconds, *bars in study.examples:
            last = first + len(bars) - 1
            for number, bar in enumerate(bars, first):
                assert number not in parts and number != 18
                parts[number] = bar
            label = section_range(first, last)
            minute, second = divmod(round(seconds, 1), 60)
            stamp = f'{int(minute)}:{second:04.1f}'
            examples.append(
                f'<span class="video-example"><button type="button" data-variation-loop="{first}-{last}" '
                f'aria-label="Loop {escape(study.name)}, {label}">{LOOP_ICON}{label}</button>'
                f'<a href="{video_fills.VIDEO}&amp;t={int(seconds - .5)}s" '
                f'aria-label="Hear {escape(study.name)} in the video at {stamp}">{stamp} ↗</a></span>')
        rows.append(f'<section><h3>{escape(study.name)}</h3><p>{escape(study.tip)}</p>'
                    f'<div class="video-examples">{"".join(examples)}</div></section>')
    guide = f'''<details class="video-guide" id="variation-guide">
<summary>Practice the video fills</summary>
<div id="video-fills">
<p class="note">Choose a bar to turn on <strong>Video fills</strong> and loop it, then press Play. Switch it off to compare the same bars. Use <strong>Sections → Video fills</strong> to return here. The times link to the music video.</p>
<p class="note">The video skips parts of the album. These one-guitar versions keep the album’s bar numbers and words. Bar 18 has its own selector.</p>
{"".join(rows)}
</div></details>'''
    return guide, parts


def build_album():
    total = sum(len(bars) for _, bars in album.PASSAGES)
    vocals = album.vocal_beats(total)
    scores, passages, sections = [], [], []
    patterns = {key: {} for key, _, _ in album.ROOM_PARTS}
    guide, extra_parts = video_guide()
    variations = {}
    for title, bars in album.PASSAGES:
        first = len(scores) + 1
        buttons = []
        for bar in bars:
            i = len(scores)
            assert sum(s.ticks for s in bar.steps) == album.BAR_TICKS
            events = guitar_events(bar)
            words = lyric_underlay(i, vocals[2*i:2*i+2])
            views = {}
            if bar is album.room_fill:
                assert i + 1 == 18
                for key, _, part in album.ROOM_PARTS:
                    assert sum(s.ticks for s in part.steps) == album.BAR_TICKS
                    attacks = events if part is bar else guitar_events(part)
                    views[key] = (part, attacks)
                    if part is not bar:
                        patterns[key][i] = attacks
            elif i + 1 in extra_parts:
                part = extra_parts[i + 1]
                assert sum(s.ticks for s in part.steps) == album.BAR_TICKS
                variations[i] = guitar_events(part)
                views = {"base": (bar, events), "variation": (part, variations[i])}
            button = bar_button(i, bar, events, sixteenths=True, lyrics=words, patterns=views)
            buttons.append(room_study(button) if bar is album.room_fill else button)
            scores.append(events)
        last = len(scores)
        sections.append((first, last, title))
        seconds = int((first - 1) * 120 / album.BPM + .32)
        passages.append(f'<section class="passage" aria-labelledby="section-{first}">'
                        f'{passage_heading(first, last, title)}'
                        f'<a class="album-time" href="{RECORDING}&amp;t={seconds}s" '
                        f'aria-label="Hear {escape(title)} on the album at {seconds//60}:{seconds%60:02}">'
                        f'{seconds//60}:{seconds%60:02} on the album ↗</a>'
                        f'{intro_fills() if first == 1 else ""}'
                        f'<div class="tab">{"".join(buttons)}</div></section>')
    assert len(variations) == len(extra_parts)
    controls = practice_controls(album.BPM, sections, "Whole song", drills=INTRO_LOOPS + ROOM_LOOPS,
                                 variation_label="Video fills")
    body = f'''<p class="reading-key">Count two slow beats per bar. A dash holds the last syllable. <a href="#bar-18">Practice the “room” fill</a></p>
<div class="practice album-score vocal-score" role="region" aria-label="Interactive guitar tab and lyrics">
{controls}{guide}{''.join(passages)}</div>
<footer class="source"><p>One-guitar practice arrangement of the <a href="{ALBUM}">2008 studio recording</a>. The player sounds the guitar part and leaves the vocal to you. The strums are simplified. <a href="sing-along.html">Lyrics and chord diagrams</a></p></footer>'''
    kind = "Full-song tab + lyrics"
    script = player_script(scores, hasLyrics=True, sustainBeats=6, patterns=patterns, variations=variations)
    (HERE / SONG_PAGES[kind]).write_text(page(kind, body, script))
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
            events = guitar_events(bar)
            buttons.append(bar_button(len(scores), bar, events))
            scores.append(events)
        last = len(scores)
        sections.append((first, last, name))
        compare = ('<span class="linkrow"><a href="album-tab.html#intro-endings">Intro endings</a>'
                   '<a href="album-tab.html#bar-18">First verse “room” fill</a>'
                   '<a href="album-tab.html#video-fills">Video fills</a></span>') if first == 1 else ""
        passages.append(f'''<section class="passage" aria-labelledby="section-{first}">
{passage_heading(first, last, name)}<div class="tab">{''.join(buttons)}</div>
<p class="lesson">{escape(note)} {lesson_link(seconds)}{compare}</p></section>''')
        links.append(f'<li><a href="./#section-{first}">{escape(name)} · bars {first}–{last}</a>'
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
<div class="shape-links"><a href="./#bar-{bar}">Loop bar {bar}</a>{lesson_link(grip.seconds, name)}</div></article>''')
    guide = f'''<section><h2>Shape by shape</h2>
<p>Start with Dmaj7, Amaj7 and Bm11/A. Strum each one once. Listen for the bass moving from open D to open A, then keep that A ringing as your fretting hand slides down two frets. <a href="./#section-1">Practice the opening</a>.</p>
<p>{lesson_link(0, "Zebechek’s lesson", "Watch the video lesson")} or choose the timestamp on a chord below.</p>
<p class="note">Read each box from low E to high e. The finger numbers are 1 for index, 2 for middle, 3 for ring and 4 for pinky. An open circle means play the open string. Skip strings marked ×.</p>
<div class="grips">{''.join(cards)}</div></section>
<section><h2>Practice the changes</h2><ul class="practice-links">{''.join(links)}</ul></section>
<footer class="source"><p>Shapes and lesson links follow <a href="{SOURCE}">Zebechek’s guitar lesson</a>. Fingerings include practice suggestions for the changes.</p></footer>'''
    video_script = f'<script>{(ASSETS / "lesson-player.js").read_text()}</script>'
    (HERE / 'chords.html').write_text(page("Chord guide", guide, video_script, lesson_dock()))
    (HERE / SONG_PAGES["Sing-along"]).write_text(page("Sing-along", singalong_body(STRINGS)))
    album_bars = build_album()
    print(f"Built {len(scores)} lesson bars, {len(cards)} chord diagrams, the sing-along and {album_bars} album bars.")


if __name__ == "__main__":
    build()
