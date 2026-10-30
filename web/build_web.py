#!/usr/bin/env python3
"""Build the single-file web version of Mnemonic Drill.

Reads the verified desktop assets (26 pictures, 28 sounds) and embeds
them as data URIs into one self-contained HTML file that runs on a
phone browser with no server and no network. Progress is saved in the
browser's localStorage on the device that opens it.

When tools/make_web_assets.py has been run, the smaller web-optimized
copies in assets/images-web (WebP) and assets/sounds-web (MP3s) are
embedded instead, so the download stays small enough to reliably
finish on a phone. The desktop originals are untouched.
"""
import base64
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def _pick(*names):
    for name in names:
        path = os.path.join(ROOT, "assets", name)
        if os.path.isdir(path):
            return path
    return os.path.join(ROOT, "assets", names[-1])


IMG_DIR = _pick("images-web", "images")
SND_DIR = _pick("sounds-web", "sounds")
SND_EXT, SND_MIME = (("mp3", "audio/mpeg") if SND_DIR.endswith("sounds-web")
                      else ("wav", "audio/wav"))
OUT = os.path.join(HERE, "mnemonic-drill.html")

# (number, letter, noun, action) - David's corrected 0-25 foundation.
# 10 K is King, confirmed by David on 2026-10-27.
PEGS = [
    (0, "A", "Apple", "Asking"),
    (1, "B", "Bear", "Biting"),
    (2, "C", "Cat", "Climbing"),
    (3, "D", "Dragon", "Diving"),
    (4, "E", "Elephant", "Examining"),
    (5, "F", "Fox", "Flying"),
    (6, "G", "Gorilla", "Grabbing"),
    (7, "H", "Hammer", "Hitting"),
    (8, "I", "Igloo", "Igniting"),
    (9, "J", "Jester", "Juggling"),
    (10, "K", "King", "Kicking"),
    (11, "L", "Lion", "Leaping"),
    (12, "M", "Monkey", "Marching"),
    (13, "N", "Ninja", "Nailing"),
    (14, "O", "Owl", "Observing"),
    (15, "P", "Pirate", "Pushing"),
    (16, "Q", "Queen", "Questioning"),
    (17, "R", "Robot", "Running"),
    (18, "S", "Sword", "Slicing"),
    (19, "T", "Tiger", "Throwing"),
    (20, "U", "Umbrella", "Unfolding"),
    (21, "V", "Viking", "Vaulting"),
    (22, "W", "Wizard", "Weaving"),
    (23, "X", "Xylophone", "eXploding"),
    (24, "Y", "Yak", "Yelling"),
    (25, "Z", "Zebra", "Zooming"),
]


def data_uri(path, mime):
    with open(path, "rb") as fh:
        return "data:%s;base64,%s" % (mime, base64.b64encode(fh.read()).decode())


def main():
    images = {}
    for num, _letter, noun, _action in PEGS:
        matches = [f for f in os.listdir(IMG_DIR)
                   if f.startswith("%02d_" % num)
                   and (f.endswith(".png") or f.endswith(".webp"))]
        assert len(matches) == 1, (num, matches)
        mime = "image/webp" if matches[0].endswith(".webp") else "image/png"
        images[str(num)] = data_uri(os.path.join(IMG_DIR, matches[0]), mime)
    sounds = {}
    for num in range(26):
        path = os.path.join(SND_DIR, "%02d.%s" % (num, SND_EXT))
        assert os.path.exists(path), path
        sounds[str(num)] = data_uri(path, SND_MIME)
    for name in ("correct", "wrong"):
        path = os.path.join(SND_DIR, "%s.%s" % (name, SND_EXT))
        assert os.path.exists(path), path
        sounds[name] = data_uri(path, SND_MIME)

    html = TEMPLATE.replace("__PEGS_JSON__", json.dumps(PEGS))
    html = html.replace("__IMAGES_JSON__", json.dumps(images))
    html = html.replace("__SOUNDS_JSON__", json.dumps(sounds))
    with open(OUT, "w") as fh:
        fh.write(html)
    print("wrote %s (%d bytes, %d images, %d sounds)"
          % (OUT, len(html), len(images), len(sounds)))


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#04070d">
<title>Mnemonic Drill</title>
<style>
  :root {
    --bg: #04070d; --card: #0a1626; --text: #d7f6ff; --muted: #7fb3c8;
    --accent: #35e0ff; --accent-soft: #0b2a3a; --good: #4ade80;
    --good-soft: #0d2f1d; --bad: #ff6b6b; --bad-soft: #3a1010;
    --border: #1e4a5f; --shadow: none; --amber: #ffb454;
    --font-stack: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
    --font-scale: 1; --menu-scale: 1;
  }
  html { font-size: calc(16px * var(--font-scale, 1)); background: var(--bg); }
  * { box-sizing: border-box; }
  body {
    margin: 0; font-family: var(--font-stack); font-size: .9375rem;
    background: var(--bg); color: var(--text);
    background-image:
      radial-gradient(circle, rgba(53,224,255,.08) 1px, transparent 1.5px),
      linear-gradient(rgba(53,224,255,.05) 1px, transparent 1px),
      linear-gradient(90deg, rgba(53,224,255,.05) 1px, transparent 1px);
    background-size: 28px 28px, 28px 28px, 28px 28px;
    background-attachment: fixed;
    padding: max(12px, env(safe-area-inset-top)) 12px max(16px, env(safe-area-inset-bottom));
  }
  @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
  @keyframes fadeSlideIn { from { opacity: 0; transform: translateY(-4px); } to { opacity: 1; transform: none; } }
  main > div[id^="view-"] { animation: fadeIn .18s ease-out; }
  button, .toggle, .bigbtn, .choice, .mem-card, .ref-card, .board-cell {
    transition: background-color .15s ease-out, border-color .15s ease-out,
      box-shadow .15s ease-out, transform .15s ease-out, opacity .15s ease-out;
  }
  :focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
  @media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { animation: none !important; transition: none !important; }
  }
  main { max-width: 560px; margin: 0 auto; }
  h1 { font-size: 1.5rem; margin: 4px 0 2px; }
  .sub { color: var(--muted); margin: 0 0 12px; font-size: .95rem; }
  .stats {
    display: grid; grid-template-columns: repeat(5, 1fr); gap: 6px; margin-bottom: 12px;
  }
  .stat { background: var(--card); border: 1px solid var(--border); border-radius: 12px;
    padding: 8px 4px; text-align: center; box-shadow: var(--shadow); }
  .stat b { display: block; font-size: 1.15rem; }
  .stat span { font-size: .7rem; color: var(--muted); text-transform: uppercase; letter-spacing: .04em; }
  .bar { height: 10px; background: var(--border); border-radius: 6px; overflow: hidden; margin-bottom: 12px; }
  .bar i { display: block; height: 100%; background: var(--accent); width: 0%; transition: width .3s; }
  .controls { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 12px; }
  select, button, input[type="text"] { font-size: 1rem; }
  select {
    flex: 1 1 220px; min-height: 48px; border-radius: 12px; border: 1px solid var(--border);
    background: var(--card); color: var(--text); padding: 0 10px;
  }
  .toggle {
    min-height: 48px; border-radius: 12px; border: 1px solid var(--border);
    background: var(--card); color: var(--text); padding: 0 14px; cursor: pointer;
    touch-action: manipulation; -webkit-tap-highlight-color: transparent;
  }
  .toggle[aria-pressed="true"] { background: var(--accent-soft); border-color: var(--accent); font-weight: 600; }
  .card {
    background: var(--card); border: 1px solid var(--border); border-radius: 16px;
    padding: 16px; box-shadow: var(--shadow); text-align: center; margin-bottom: 12px;
  }
  .prompt { font-size: 1.7rem; font-weight: 700; margin: 4px 0 12px; }
  .prompt img { width: min(280px, 78vw); height: auto; aspect-ratio: 1; object-fit: contain; display: block; margin: 0 auto 8px; }
  .choices { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  .choice {
    min-height: 108px; border-radius: 14px; border: 2px solid var(--border);
    background: var(--card); color: var(--text); cursor: pointer; padding: 8px 6px;
    display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px;
    font-size: 1.05rem; font-weight: 600;
    touch-action: manipulation; -webkit-tap-highlight-color: transparent;
  }
  .choice img { width: 88px; height: 88px; object-fit: contain; }
  .choice.correct { background: var(--good-soft); border-color: var(--good); color: var(--good); }
  .choice.wrong { background: var(--bad-soft); border-color: var(--bad); color: var(--bad); }
  .choice:disabled { opacity: 1; }
  .feedback { margin-top: 12px; font-size: 1.05rem; }
  .feedback img { width: min(180px, 50vw); height: auto; aspect-ratio: 1; object-fit: contain; display: block; margin: 0 auto 6px; }
  .feedback .ok { color: var(--good); font-weight: 700; }
  .feedback .no { color: var(--bad); font-weight: 700; }
  .bigbtn {
    width: 100%; min-height: 56px; border-radius: 14px; border: none; cursor: pointer;
    background: var(--accent); color: #fff; font-size: 1.1rem; font-weight: 700; margin-top: 12px;
    touch-action: manipulation; -webkit-tap-highlight-color: transparent;
  }
  .bigbtn.secondary { background: var(--card); color: var(--text); border: 2px solid var(--border); }
  .recall-row { display: flex; gap: 10px; }
  .recall-row input {
    flex: 1; min-height: 56px; min-width: 0; border-radius: 14px; border: 2px solid var(--border);
    background: var(--card); color: var(--text); padding: 0 14px; font-size: 1.1rem;
  }
  .recall-row button {
    min-height: 56px; min-width: 96px; border-radius: 14px; border: none; cursor: pointer;
    background: var(--accent); color: #fff; font-size: 1.05rem; font-weight: 700;
    touch-action: manipulation;
  }
  .study { cursor: pointer; touch-action: manipulation; -webkit-tap-highlight-color: transparent; }
  .study .num { font-size: 4rem; font-weight: 800; }
  .study .letter { font-size: 2.6rem; font-weight: 700; color: var(--muted); }
  .study img { width: min(320px, 84vw); height: auto; aspect-ratio: 1; object-fit: contain; display: block; margin: 0 auto 8px; }
  .note { color: var(--muted); font-size: .9rem; text-align: center; margin: 4px 0 12px; }
  .foot { color: var(--muted); font-size: .85rem; text-align: center; margin-top: 16px; line-height: 1.5; }
  .foot button { background: none; border: none; color: var(--muted); text-decoration: underline; font-size: .85rem; padding: 0; cursor: pointer; }
  .menu-desc { color: var(--muted); font-size: .95rem; margin: 2px 0 14px; }
  .menu-btn { margin-top: 0; margin-bottom: 10px; }
  .small-row { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 12px; }
  .small-row label { font-size: .95rem; }
  .small-row select, .small-row input[type="number"], .small-row input[type="text"] {
    min-height: 48px; border-radius: 12px; border: 1px solid var(--border);
    background: var(--card); color: var(--text); padding: 0 10px;
  }
  .small-row input[type="number"] { width: 76px; }
  .small-row input[type="text"] { flex: 1 1 180px; }
  .small-row input[type="checkbox"] { width: 22px; height: 22px; accent-color: var(--accent); }
  /* Peg Board: battleship grid on dark water. */
  .board-wrap { background: #0b2a5b; border-radius: 16px; padding: 12px; margin-bottom: 12px; }
  .board-grid { display: grid; gap: 6px; margin: 0 auto; }
  .board-cell {
    position: relative; overflow: hidden;
    aspect-ratio: 1; border-radius: 8px; border: 2px solid #3b82f6;
    background: #123a7a; color: #dbeafe; cursor: pointer;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    font-weight: 700; font-size: .95rem; padding: 2px;
    touch-action: manipulation; -webkit-tap-highlight-color: transparent;
  }
  /* The picture and caption are overlaid inside the square, never in
     flow: placing a peg fills the cell without changing its size, so
     the board never shifts when a caption appears. The caption slot
     is in the same place on every cell, placed or not. */
  .board-cell img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain; }
  .board-cell .coord {
    position: absolute; left: 3px; right: 3px; bottom: 3px;
    font-size: .8rem; color: #93c5fd;
    background: rgba(4, 7, 13, .55); border-radius: 4px; padding: 1px 4px;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  }
  .board-cell.sea { background: transparent; border-color: transparent; cursor: default; }
  .board-cell.armed { outline: 3px solid #facc15; }
  .board-cell.start { border-color: #67e8f9; box-shadow: 0 0 0 2px rgba(103,232,249,.55), 0 0 14px rgba(103,232,249,.35); }
  .board-cell.flash-wrong { background: #7f1d1d; border-color: #f87171; }
  .board-cell.done { background: #14532d; border-color: #4ade80; }
  .prompt-chip {
    display: inline-flex; flex-direction: column; align-items: center; gap: 4px;
    background: var(--accent-soft); border: 3px solid var(--accent); border-radius: 16px;
    padding: 12px 18px; font-size: 1.4rem; font-weight: 700; cursor: grab;
    touch-action: manipulation; -webkit-tap-highlight-color: transparent;
  }
  .prompt-chip img { width: 160px; height: 160px; object-fit: contain; }
  .prompt-chip.armed { outline: 4px solid #facc15; }
  /* The prompt area keeps its full height whatever the prompt type:
     a picture chip is far taller than a text chip, so without this
     the grid below would jump every time the prompt changed. */
  #board-prompt-wrap { min-height: 236px; display: flex; align-items: center; justify-content: center; }
  #board-prompt-wrap .board-again { text-align: center; }
  /* Stats tab: theme-aware rows, bars, and peg strip. */
  .stats-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 10px; }
  .stats-title { font-family: Consolas, "Lucida Console", monospace; font-size: .8rem; letter-spacing: .16em; text-transform: uppercase; color: var(--accent); }
  .stats-section { margin-bottom: 14px; }
  .stats-section h4 { margin: 0 0 6px; font-family: Consolas, "Lucida Console", monospace; letter-spacing: .12em; text-transform: uppercase; color: var(--accent); font-size: .85rem; }
  .stats-row { display: flex; justify-content: space-between; gap: 8px; padding: 3px 0; border-bottom: 1px solid var(--border); font-size: .95rem; }
  .stats-row span { color: var(--muted); }
  .stats-row b { color: var(--text); }
  .stat-peg { display: inline-block; width: 22px; height: 22px; line-height: 22px; text-align: center; margin: 0 2px 4px 0; border: 1px solid var(--border); border-radius: 6px; font-size: .75rem; color: var(--muted); }
  .stat-peg.on { background: var(--good); border-color: var(--good); color: #fff; font-weight: 700; }
  /* The board breaks out of the compact column on wide displays so
     it can use the width available, while the other games stay
     compact. On narrow displays it is just the viewport width. */
  #view-board { width: min(94vw, 920px); margin-left: 50%; transform: translateX(-50%); }
  @media (min-width: 1000px) {
    main { max-width: 680px; }
  }
  /* Memory cards. */
  .cards-grid { display: grid; gap: 10px; margin-bottom: 12px; }
  .mem-card {
    aspect-ratio: 1; border-radius: 12px; border: 2px solid var(--border); cursor: pointer;
    background: var(--card); display: flex; align-items: center; justify-content: center;
    padding: 6px; overflow: hidden;
    touch-action: manipulation; -webkit-tap-highlight-color: transparent;
  }
  .mem-card img { width: 100%; height: 100%; object-fit: contain; }
  .mem-card.face-up { background: #ffffff; color: #1f2937; }
  .mem-card.matched { border-color: var(--good); }
  .mem-face-num { font-size: 2.4rem; font-weight: 800; }
  .mem-face-text { font-size: 1.25rem; font-weight: 700; text-align: center; }
  .num-list-scroll {
    max-height: 180px; overflow-y: auto; border: 1px solid var(--border);
    border-radius: 12px; padding: 8px 12px; margin-bottom: 12px; background: var(--card);
  }
  .num-list-scroll div { padding: 4px 0; font-size: 1.05rem; }
  .card-back {
    width: 100%; height: 100%; border-radius: 8px;
    background: repeating-linear-gradient(45deg, #4338ca 0 12px, #312e81 12px 24px);
    display: flex; align-items: center; justify-content: center;
    color: #fff; font-size: 2rem; font-weight: 800;
  }
  .card-back img { width: 100%; height: 100%; object-fit: cover; border-radius: 8px; }
  /* Number memorizer. */
  .num-row { display: flex; flex-wrap: wrap; gap: 6px; justify-content: center; align-items: flex-end; margin-bottom: 10px; }
  .num-cell { display: flex; flex-direction: column; align-items: center; gap: 2px; }
  .num-cell img { width: 52px; height: 52px; object-fit: contain; }
  .num-digit {
    min-width: 44px; min-height: 56px; border-radius: 10px; border: 2px solid var(--border);
    background: var(--card); display: flex; align-items: center; justify-content: center;
    font-size: 1.5rem; font-weight: 700;
  }
  .num-digit.ok { border-color: var(--good); color: var(--good); background: var(--good-soft); }
  .num-digit.bad { border-color: var(--bad); color: var(--bad); background: var(--bad-soft); }
  .num-cell input {
    width: 44px; height: 56px; border-radius: 10px; border: 2px solid var(--border);
    background: var(--card); color: var(--text); text-align: center; font-size: 1.5rem; font-weight: 700; padding: 0;
  }
  .num-sep { font-size: 1.5rem; font-weight: 700; padding-bottom: 10px; }
  .num-list { display: flex; flex-wrap: wrap; gap: 6px; justify-content: center; margin-bottom: 12px; }
  .num-chip {
    border: 1px solid var(--border); border-radius: 999px; padding: 4px 10px;
    font-size: .9rem; background: var(--card);
  }
  .num-chip.current { border-color: var(--accent); font-weight: 700; background: var(--accent-soft); }
  /* Angular console cuts on the main panels and buttons. */
  .card, .toggle, .bigbtn, .choice, .stat {
    clip-path: polygon(12px 0, 100% 0, 100% calc(100% - 12px), calc(100% - 12px) 100%, 0 100%, 0 12px);
  }
  .toggle, .bigbtn, .choice { border-radius: 0; }
  /* Command bar, Games menu, grab-bar, sliding Settings tray. */
  .topbar {
    position: sticky; top: 12px; z-index: 50;
    transition: transform .25s ease-out;
    width: 94%; margin: 12px auto 0;
    background: linear-gradient(180deg, var(--card), var(--bg));
    border: 1px solid var(--border); border-top: 3px solid var(--accent);
    border-radius: 14px;
    box-shadow: inset 0 0 24px rgba(53,224,255,.07);
    padding: 10px 10px 12px; margin-bottom: 0;
    font-size: calc(15px * var(--menu-scale, 1));
  }
  /* One line, always: buttons never wrap to a second row when Back
     and Reset Drill appear in a game. The brand and view name shrink
     with an ellipsis first; on the narrowest screens the row scrolls
     sideways instead of wrapping (the tray drops below the bar, so
     the scroll lives on the row, never on the bar itself). */
  .topbar-row { display: flex; align-items: center; flex-wrap: nowrap; gap: 8px; overflow-x: auto; scrollbar-width: none; }
  .topbar-row::-webkit-scrollbar { display: none; }
  .bar-btn, .games-wrap { flex-shrink: 0; }
  .brand {
    font-family: Consolas, "Lucida Console", monospace; font-weight: 700;
    letter-spacing: .12em; font-size: .95em; white-space: nowrap; color: var(--text);
    min-width: 0; overflow: hidden; text-overflow: ellipsis;
  }
  .brand span { color: var(--accent); }
  .view-name {
    font-family: Consolas, "Lucida Console", monospace; font-size: .75em;
    letter-spacing: .14em; text-transform: uppercase; color: var(--muted);
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis; min-width: 0;
  }
  .topbar-spacer { flex: 1; }
  .bar-btn {
    min-height: 44px; padding: 0 12px; border: 1px solid var(--border);
    background: var(--card); color: var(--text); cursor: pointer;
    font-family: Consolas, "Lucida Console", monospace; font-size: .85em;
    letter-spacing: .06em; text-transform: uppercase;
    clip-path: polygon(8px 0, 100% 0, 100% calc(100% - 8px), calc(100% - 8px) 100%, 0 100%, 0 8px);
    touch-action: manipulation; -webkit-tap-highlight-color: transparent;
  }
  .bar-btn[aria-pressed="true"] { background: var(--accent-soft); border-color: var(--accent); color: var(--accent); }
  .bar-btn.icon-btn { width: 44px; padding: 0; font-size: 1.25em; line-height: 1; text-transform: none; letter-spacing: 0; }
  #back-btn { width: 44px; padding: 0; font-size: 1.4em; line-height: 1; }
  .games-wrap { position: relative; }
  .games-drop {
    position: absolute; right: 0; top: calc(100% + 6px); z-index: 60;
    min-width: 230px; background: var(--card); border: 1px solid var(--accent);
    padding: 6px; display: flex; flex-direction: column; gap: 4px;
    box-shadow: 0 8px 24px rgba(0,0,0,.5);
    animation: fadeSlideIn .18s ease-out;
  }
  .games-drop[hidden] { display: none; }
  .games-drop button {
    min-height: 48px; margin: 0; text-align: left; background: transparent;
    border: 1px solid transparent; color: var(--text); font-size: 1rem;
    padding: 0 12px; cursor: pointer;
    touch-action: manipulation; -webkit-tap-highlight-color: transparent;
  }
  .games-drop button:hover { border-color: var(--border); background: var(--accent-soft); }
  .grab-bar {
    display: flex; align-items: center; justify-content: center; gap: 8px;
    width: 200px; min-height: 30px; margin: 10px auto 0;
    background: var(--card); border: 1px solid var(--border); border-bottom: none;
    color: var(--muted); cursor: pointer;
    font-family: Consolas, "Lucida Console", monospace; font-size: .75em;
    letter-spacing: .18em; text-transform: uppercase;
    clip-path: polygon(10px 0, calc(100% - 10px) 0, 100% 100%, 0 100%);
    touch-action: none; -webkit-tap-highlight-color: transparent;
  }
  .grab-bar .grip { width: 28px; height: 8px; border-top: 2px solid currentColor; border-bottom: 2px solid currentColor; }
  .grab-bar[aria-expanded="true"] { color: var(--accent); border-color: var(--accent); }
  .tray-wrap {
    position: absolute; top: calc(100% + 6px); left: 0; right: 0; z-index: 70;
    opacity: 0; transform: translateY(-6px); pointer-events: none;
    transition: opacity .18s ease-out, transform .18s ease-out;
  }
  .tray-wrap.open { opacity: 1; transform: none; pointer-events: auto; }
  /* Collapsible menu bar: the bar slides almost off the screen,
     leaving only a pull tab, so the game gets the room. Pulling
     the tab down slides the bar back into view over the game,
     like the Settings panel; Dock pins it back in place. */
  .bar-tab { display: none; }
  body.bar-freed .bar-tab {
    display: flex; align-items: center; justify-content: center; gap: 8px;
    width: 200px; height: 28px; margin: 0 auto;
    background: var(--card); border: 1px solid var(--border); border-top: none;
    color: var(--muted); cursor: pointer;
    font-family: Consolas, "Lucida Console", monospace; font-size: .75em;
    letter-spacing: .18em; text-transform: uppercase;
    clip-path: polygon(0 0, 100% 0, calc(100% - 10px) 100%, 10px 100%);
    touch-action: none; -webkit-tap-highlight-color: transparent;
  }
  body.bar-freed .topbar {
    position: fixed; top: 0; left: 0; right: 0; z-index: 80; margin-top: 0;
    transform: translateY(calc(-100% + 28px));
  }
  body.bar-freed.bar-shown .topbar { transform: translateY(0); }
  body.bar-freed main { padding-top: 28px; }
  .tray-inner { overflow: hidden; min-height: 0; }
  .tray {
    background: var(--card); border: 1px solid var(--border);
    padding: 0 12px 12px; margin-bottom: 12px;
    max-height: 70vh; overflow-y: auto;
  }
  .tray-tabs { display: flex; flex-wrap: wrap; gap: 4px; margin-bottom: 10px; }
  .tray-tab {
    min-height: 40px; padding: 0 14px; border: 1px solid var(--border);
    background: transparent; color: var(--muted); cursor: pointer;
    font-family: Consolas, "Lucida Console", monospace; font-size: .8rem;
    letter-spacing: .12em; text-transform: uppercase;
    touch-action: manipulation; -webkit-tap-highlight-color: transparent;
  }
  .tray-tab[aria-selected="true"] { color: var(--accent); border-color: var(--accent); font-weight: 700; }
  .tray-panel[hidden] { display: none; }
  .small-row input[type="range"] { width: 140px; accent-color: var(--accent); }
  .tray-title {
    font-family: Consolas, "Lucida Console", monospace; font-size: .8rem;
    letter-spacing: .16em; text-transform: uppercase; color: var(--accent);
    padding: 12px 0 8px; border-bottom: 1px solid var(--border); margin-bottom: 10px;
  }
  .tray-section .controls { margin-bottom: 0; }
  .tray-section .small-row:last-child { margin-bottom: 0; }
  /* Peg Reference: memory-card style, zoomable grid. */
  .ref-grid { display: grid; gap: 10px; grid-template-columns: repeat(auto-fill, minmax(120px, 1fr)); margin-bottom: 12px; }
  .ref-card {
    background: #ffffff; color: #1f2937; border: 2px solid var(--border);
    border-radius: 12px; padding: 10px 8px; cursor: pointer;
    display: flex; flex-direction: column; align-items: center; gap: 4px; text-align: center;
    transition: transform .15s, box-shadow .15s, border-color .15s;
    touch-action: manipulation; -webkit-tap-highlight-color: transparent;
  }
  .ref-card img { width: 100%; aspect-ratio: 1; object-fit: contain; }
  .ref-num { font-size: 1.6rem; font-weight: 800; }
  .ref-meta { font-size: .9rem; color: #475569; }
  .ref-card:hover, .ref-card:focus-visible { border-color: var(--accent); }
  .ref-card.selected { border-color: var(--accent); box-shadow: 0 0 0 2px var(--accent), 0 0 18px rgba(53,224,255,.35); transform: scale(1.02); }
  /* Classic drill: the result overlays the question area. */
  .qa-wrap { position: relative; }
  #feedback {
    position: absolute; inset: 0; z-index: 5; margin: 0; padding: 12px;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    background: var(--card); border: 2px solid var(--accent);
  }
  #feedback { animation: fadeIn .18s ease-out; }
  #feedback[hidden] { display: none; }
  #next-btn[hidden] { display: block; visibility: hidden; }
  .tray-note { color: var(--muted); font-size: .9rem; margin: 8px 0 0; }
  @media (max-width: 480px) {
    .view-name { display: none; }
    .brand { display: none; }
    .topbar { width: auto; margin: 8px 8px 0; padding: 8px 8px 10px; }
    .topbar-row { gap: 6px; }
    .bar-btn { padding: 0 8px; font-size: .8em; }
    .bar-btn.icon-btn, #back-btn { width: 40px; }
    /* Reset Drill becomes an icon button on phones so the row still
       fits on one line; its label survives in title and aria-label. */
    #game-reset-btn { width: 40px; padding: 0; font-size: 0; }
    #game-reset-btn::after { content: "\21ba"; font-size: 1.25rem; }
    .prompt { font-size: 1.25rem; }
    .card { padding: 12px; }
    .choices { gap: 8px; }
    .board-cell .coord { font-size: .65rem; }
    /* A smaller prompt chip on phones leaves room for the board
       itself, so the whole board fits the screen. */
    .prompt-chip img { width: 120px; height: 120px; }
    #board-prompt-wrap { min-height: 190px; }
  }
  /* Short landscape screens (a phone turned sideways): shrink the
     prompt further and let the board take what height is left. */
  @media (orientation: landscape) and (max-height: 500px) {
    #board-prompt-wrap { min-height: 140px; }
    .prompt-chip { padding: 8px 12px; font-size: 1.1rem; }
    .prompt-chip img { width: 96px; height: 96px; }
  }
</style>
</head>
<body>
<main>
  <header class="topbar" id="topbar">
    <div class="topbar-row" id="topbar-row">
      <button class="bar-btn" id="back-btn" hidden aria-label="Back to main menu" title="Back to menu">&larr;</button>
      <div class="brand">MNEMONIC <span>DRILL</span></div>
      <div class="view-name" id="view-name">Main Menu</div>
      <div class="topbar-spacer"></div>
      <button class="bar-btn" id="game-reset-btn" hidden aria-label="Reset current game" title="Reset current game">Reset Drill</button>
      <div class="topbar-spacer"></div>
      <div class="games-wrap">
        <button class="bar-btn" id="games-btn" aria-haspopup="true" aria-expanded="false">Games &#9662;</button>
        <div class="games-drop" id="games-drop" hidden>
          <button data-game="menu">Main Menu</button>
          <button data-game="drill">Peg Drill</button>
          <button data-game="board">Peg Board</button>
          <button data-game="cards">Cards</button>
          <button data-game="numbers">Numbers</button>
          <button data-game="reference">Peg Reference</button>
        </div>
      </div>
      <button class="bar-btn icon-btn" id="music-btn" aria-label="Toggle soundtrack" aria-pressed="false" title="Soundtrack">&#127925;</button>
      <button class="bar-btn icon-btn" id="sound-btn" aria-label="Toggle sound" aria-pressed="true" title="Sound">&#128266;</button>
      <button class="bar-btn icon-btn" id="fullscreen-btn" aria-label="Toggle fullscreen" aria-pressed="false" title="Fullscreen">&#9974;</button>
      <button class="bar-btn icon-btn" id="settings-btn" aria-label="Toggle settings" aria-pressed="false" title="Settings">&#9881;</button>
      <button class="bar-btn icon-btn" id="bar-collapse-btn" aria-label="Slide menu bar away" title="Slide menu bar away">&#9650;</button>
      <button class="bar-btn icon-btn" id="bar-dock-btn" hidden aria-label="Dock menu bar" title="Dock menu bar">&#128204;</button>
    </div>
    <button class="grab-bar" id="grab-bar" aria-expanded="false" aria-controls="tray" title="Settings">
      <span class="grip"></span><span>Settings</span><span id="grab-chev">&#9662;</span>
    </button>
    <button class="bar-tab" id="bar-tab" hidden aria-label="Show menu bar" title="Show menu bar"><span id="bar-tab-label">&#9660; Menu</span></button>
    <div class="tray-wrap" id="tray-wrap">
      <div class="tray-inner">
        <div class="tray" id="tray">
          <div class="tray-title" id="tray-title">App Settings</div>
          <div class="tray-section" id="tray-app">
            <div class="tray-tabs" role="tablist" aria-label="App settings">
              <button class="tray-tab" data-tab="general" aria-selected="true">General</button>
              <button class="tray-tab" data-tab="font">Font</button>
              <button class="tray-tab" data-tab="theme">Theme</button>
              <button class="tray-tab" data-tab="music">Music</button>
              <button class="tray-tab" data-tab="stats">Stats</button>
            </div>
            <div class="tray-panel" id="tray-tab-general">
              <div class="controls">
                <select id="pack" aria-label="Peg pack"><option value="builtin">Refined (0–25)</option></select>
                <button class="toggle" id="pack-import-btn">Import pack</button>
                <button class="toggle" id="pack-export-btn">Export pack</button>
                <button class="toggle" id="pack-delete-btn">Delete pack</button>
                <input type="file" id="pack-file" accept=".json,application/json" hidden>
              </div>
              <p class="tray-note">Pack changes apply to every game.</p>
            </div>
            <div class="tray-panel" id="tray-tab-font" hidden>
              <div class="small-row">
                <label>Font type
                  <select id="font-type" aria-label="Font type">
                    <option value="default">System default</option>
                    <option value="mono">Monospace</option>
                    <option value="serif">Serif</option>
                    <option value="verdana">Verdana</option>
                  </select>
                </label>
                <label>Font size
                  <input type="range" id="font-size" min="80" max="130" step="5" value="100" aria-label="Font size percent">
                  <span id="font-size-val">100%</span>
                </label>
                <label>Menu size
                  <input type="range" id="menu-size" min="80" max="130" step="5" value="100" aria-label="Menu size percent">
                  <span id="menu-size-val">100%</span>
                </label>
              </div>
              <p class="tray-note">Font size scales the app text; menu size scales the menu bar. Both save in this browser.</p>
            </div>
            <div class="tray-panel" id="tray-tab-theme" hidden>
              <div class="small-row">
                <label>Theme
                  <select id="theme-select" aria-label="Theme">
                    <option value="console">Console</option>
                    <option value="light">Light</option>
                  </select>
                </label>
                <button class="toggle" id="theme-import-btn">Import theme</button>
                <button class="toggle" id="theme-export-btn">Export theme</button>
                <button class="toggle" id="theme-delete-btn">Delete theme</button>
                <input type="file" id="theme-file" accept=".json,application/json" hidden>
              </div>
              <p class="tray-note" id="theme-note">Themes are JSON: an id, a name, and colors for background, card, text, muted, accent, good, bad, border, and amber. Imported themes save in this browser.</p>
            </div>
            <div class="tray-panel" id="tray-tab-music" hidden>
              <div class="small-row">
                <button class="toggle" data-soundtrack="smooth" aria-pressed="true">Smooth</button>
                <button class="toggle" data-soundtrack="intense" aria-pressed="false">Intense</button>
                <button class="toggle" data-soundtrack="arcade" aria-pressed="false">Classic arcade</button>
                <button class="toggle" data-soundtrack="suspense" aria-pressed="false">Suspense</button>
                <button class="toggle" data-soundtrack="classical" aria-pressed="false">Classical</button>
              </div>
              <div class="small-row">
                <label>Stream URL <input type="text" id="music-url" placeholder="https://example.com/audio.mp3" aria-label="Audio stream URL"></label>
                <button class="toggle" id="music-url-btn">Play URL</button>
                <label>Local file <input type="file" id="music-file" accept="audio/*" aria-label="Local audio file"></label>
              </div>
              <p class="tray-note">Use the music button on the menu bar to play or stop. Built-in soundtracks are synthesized in the browser. URL and file playback use MP3, WAV, or OGG; MIDI files are not playable that way.</p>
              <audio id="music-audio" loop></audio>
            </div>
            <div class="tray-panel" id="tray-tab-stats" hidden>
              <div class="stats-head">
                <span class="stats-title">Learning Stats</span>
                <button class="toggle" id="stats-reset-btn">Reset Stats</button>
              </div>
              <div id="stats-body"></div>
            </div>
          </div>
          <div class="tray-section" id="tray-drill" hidden>
            <div class="controls">
              <select id="mode" aria-label="Drill mode">
                <option value="num-pic">Number &rarr; Picture</option>
                <option value="pic-num">Picture &rarr; Number</option>
                <option value="letter-pic">Letter &rarr; Picture</option>
                <option value="num-action">Number &rarr; Action</option>
                <option value="recall">Type the picture</option>
                <option value="study">Study cards</option>
              </select>
              <button class="toggle" id="weak-btn" aria-pressed="false">Weak only</button>
            </div>
            <p class="note" id="pool-note" hidden>All pegs mastered &mdash; showing everything.</p>
          </div>
          <div class="tray-section" id="tray-board" hidden>
            <div class="small-row">
              <label>Shape
                <select id="board-shape">
                  <option value="rectangle">Rectangle</option>
                  <option value="triangle">Triangle</option>
                  <option value="reverse">Triangle (reverse)</option>
                  <option value="circle">Circle</option>
                  <option value="hcircle">Circle (hollow)</option>
                  <option value="hrect">Rectangle (hollow)</option>
                  <option value="htriangle">Triangle (hollow)</option>
                  <option value="hoval">Oval (hollow)</option>
                </select>
              </label>
              <label id="board-w-label">Width <input type="number" id="board-w" value="5" min="1" max="8"></label>
              <label id="board-h-label">Height <input type="number" id="board-h" value="4" min="1" max="8"></label>
              <label id="board-count-label" hidden>Peg Count <input type="number" id="board-count" value="20" min="1" max="25"></label>
            </div>
            <div class="small-row">
              <label>Play
                <select id="board-mode">
                  <option value="place">Place it (drag or tap)</option>
                  <option value="hide">Hidden pegs</option>
                </select>
              </label>
              <label>Prompt
                <select id="board-prompt">
                  <option value="random">Random</option>
                  <option value="picture">Picture</option>
                  <option value="number">Number</option>
                  <option value="name">Name</option>
                  <option value="action">Action</option>
                </select>
              </label>
            </div>
            <div class="small-row">
              <button class="toggle" id="board-new-btn">New board</button>
              <button class="toggle" id="board-peek-btn">Peek layout (3s)</button>
              <span id="board-score" class="menu-desc" style="margin:0"></span>
            </div>
          </div>
          <div class="tray-section" id="tray-cards" hidden>
            <div class="small-row">
              <label>Rows <input type="number" id="cards-rows" value="4" min="1" max="6"></label>
              <label>Columns <input type="number" id="cards-cols" value="4" min="2" max="6"></label>
              <button class="toggle" id="cards-new-btn">New game</button>
              <span id="cards-score" class="menu-desc" style="margin:0"></span>
            </div>
          </div>
          <div class="tray-section" id="tray-numbers" hidden>
            <div class="small-row">
              <label>Format <input type="text" id="num-format" value="###-###-####" placeholder="###-###-####"></label>
              <label>Max numbers <input type="number" id="num-max" value="5" min="1" max="20"></label>
              <label>Wins to unlock <input type="number" id="num-need" value="3" min="1" max="10"></label>
            </div>
            <div class="small-row">
              <label><input type="checkbox" id="num-above" checked> Peg pictures above</label>
              <label><input type="checkbox" id="num-below" checked> Peg pictures below guesses</label>
              <button class="toggle" id="num-new-btn">New set</button>
            </div>
          </div>
          <div class="tray-section" id="tray-reference" hidden>
            <div class="small-row">
              <button class="toggle" id="ref-zoom-out">Zoom out</button>
              <span class="menu-desc" id="ref-zoom-val" style="margin:0">100%</span>
              <button class="toggle" id="ref-zoom-in">Zoom in</button>
              <button class="toggle" id="ref-zoom-reset">Reset zoom</button>
              <button class="toggle" id="ref-clear-btn">Clear highlights</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </header>

  <div id="view-menu">
    <div class="card">
      <h2 style="margin-top:0">Pick a game</h2>
      <p class="menu-desc">Your 0&ndash;25 foundation. All games use the active peg pack; open Settings from the menu bar to change it.</p>
      <button class="bigbtn menu-btn" data-game="drill">Peg Drill</button>
      <p class="menu-desc">Number, picture, letter and action questions, plus study cards.</p>
      <button class="bigbtn menu-btn secondary" data-game="board">Peg Board</button>
      <p class="menu-desc">Learn where each peg lives on a battleship-style board. Drag the prompt, or tap its spot.</p>
      <button class="bigbtn menu-btn secondary" data-game="cards">Cards</button>
      <p class="menu-desc">Classic concentration: flip two cards. Two cards match when they show different attributes of the same peg.</p>
      <button class="bigbtn menu-btn secondary" data-game="numbers">Numbers</button>
      <p class="menu-desc">Memorize phone-style numbers with peg pictures above and below each digit.</p>
      <p class="note">Keyboard: 0 menu, 1&ndash;5 games, T settings, S sound, U music, F fullscreen, N new or next, Esc back. In the drill, 1&ndash;4 answer and Space or Enter moves on.</p>
    </div>
  </div>

  <div id="view-drill" hidden>
  <div class="stats">
    <div class="stat"><b id="st-score">0</b><span>Score</span></div>
    <div class="stat"><b id="st-streak">0</b><span>Streak</span></div>
    <div class="stat"><b id="st-best">0</b><span>Best</span></div>
    <div class="stat"><b id="st-acc">-</b><span>Accuracy</span></div>
    <div class="stat"><b id="st-mastered">0/26</b><span>Mastered</span></div>
  </div>
  <div class="bar"><i id="master-bar"></i></div>

  <div class="card" id="game-card">
    <div class="qa-wrap" id="qa-wrap">
      <div class="prompt" id="prompt"></div>
      <div class="choices" id="choices"></div>
      <form class="recall-row" id="recall-form" hidden>
        <input type="text" id="recall-input" autocomplete="off" autocapitalize="off"
               placeholder="Type the picture's name" aria-label="Picture name">
        <button type="submit">Check</button>
      </form>
      <div class="feedback" id="feedback" hidden></div>
    </div>
    <button class="bigbtn" id="next-btn" hidden>Next</button>
  </div>

  <div class="card study" id="study-card" hidden>
    <div id="study-front">
      <div class="num" id="study-num"></div>
      <div class="letter" id="study-letter"></div>
      <p class="note">Tap the card to flip it.</p>
    </div>
    <div id="study-back" hidden>
      <img id="study-img" alt="">
      <div class="prompt" id="study-summary"></div>
      <p class="note">Tap the card to flip it back.</p>
    </div>
    <button class="bigbtn" id="study-next-btn">Next card</button>
  </div>
  </div><!-- /view-drill -->

  <div id="view-board" hidden>
    <div class="card">
      <h2 style="margin-top:0">Peg Board</h2>
      <p class="menu-desc">Each peg lives in one square, always in number order, starting at peg 1. Fox (5) always lands in the same square on the same board, so you memorize places, not just pegs. On filled boards, squares are labeled with 1-based columns (A1, B1, …) and run left to right, top to bottom. Hollow shapes run clockwise from the left side instead, for memory-palace routes; their squares are blank, and the first square glows so you know where to start. Board setup lives in Settings, on the menu bar.</p>
      <div id="board-prompt-wrap" style="margin:10px 0"></div>
      <div class="board-wrap"><div class="board-grid" id="board-grid"></div></div>
      <div class="feedback" id="board-feedback"></div>
      <p class="note" id="board-note"></p>
    </div>
  </div>

  <div id="view-cards" hidden>
    <div class="card">
      <h2 style="margin-top:0">Cards</h2>
      <p class="menu-desc">Flip two cards. They match when they show different attributes of the same peg: picture, number, letter, name, or action. Card backs come from the active peg pack when it has one. Game setup lives in Settings, on the menu bar.</p>
      <div class="cards-grid" id="cards-grid"></div>
      <div class="feedback" id="cards-feedback"></div>
      <p class="note" id="cards-note"></p>
    </div>
  </div>

  <div id="view-numbers" hidden>
    <div class="card">
      <h2 style="margin-top:0">Numbers</h2>
      <p class="menu-desc">Study a number, then type it from memory. Peg pictures fade away as each digit gets solid. Number setup lives in Settings, on the menu bar.</p>
      <div class="num-list" id="num-list"></div>
      <div class="small-row" style="justify-content:center">
        <button class="toggle" id="num-show-btn" aria-pressed="false">Show numbers</button>
      </div>
      <div id="num-list-numbers" class="num-list-scroll" hidden></div>
      <div id="num-stage"></div>
      <div class="feedback" id="num-feedback"></div>
      <p class="note" id="num-note"></p>
    </div>
  </div>

  <div id="view-reference" hidden>
    <div class="card">
      <h2 style="margin-top:0">Peg Reference</h2>
      <p class="menu-desc">Every peg in the active pack, in number order, in the memory-card style. Tap a card to highlight it; tap again to clear it. More than one card can stay highlighted. Zoom lives in Settings, on the menu bar.</p>
      <div class="ref-grid" id="ref-grid"></div>
      <p class="note" id="ref-note">Tap a card to highlight it.</p>
    </div>
  </div>

  <p class="foot">
    Pictures and sounds are built into this file, so it works offline once downloaded.<br>
    Tip: in Chrome, tap the menu and choose <b>Add to Home screen</b> for an app icon.<br>
    Progress is saved in this phone's browser, separately from the desktop game.<br>
    <button id="reset-btn">Reset progress</button>
  </p>
</main>
<script>
"use strict";
var PEGS = __PEGS_JSON__;
var IMAGES = __IMAGES_JSON__;
var SOUNDS = __SOUNDS_JSON__;
var STORE_KEY = "mnemonic-drill-web-v1";
var MASTERY = 3;
var ADVANCE_MS = 1600;

var BUILTIN_PACK = { id: "builtin", name: "Refined (0\u201325)",
  pegs: PEGS, images: IMAGES, sounds: SOUNDS };
var S = {
  mode: "num-pic", weakOnly: false, soundOn: true,
  score: 0, streak: 0, best: 0, correct: 0, answered: 0,
  perPeg: {}, current: null, token: 0, studyPeg: null, studyFlipped: false,
  pack: BUILTIN_PACK, packList: [BUILTIN_PACK]
};
function pegs() { return S.pack.pegs; }
function resetPerPeg() {
  S.perPeg = {};
  pegs().forEach(function (p) { S.perPeg[p[0]] = { streak: 0, mastered: false }; });
}

function packKey() { return STORE_KEY + ":" + S.pack.id; }
function save() {
  try {
    localStorage.setItem(packKey(), JSON.stringify({
      mode: S.mode, weakOnly: S.weakOnly, soundOn: S.soundOn,
      score: S.score, streak: S.streak, best: S.best,
      correct: S.correct, answered: S.answered, perPeg: S.perPeg
    }));
    localStorage.setItem(STORE_KEY + ":active-pack", S.pack.id);
  } catch (e) { /* storage unavailable: game still works this session */ }
}
function load() {
  try {
    var raw = localStorage.getItem(packKey());
    if (!raw && S.pack.id === "builtin")
      raw = localStorage.getItem(STORE_KEY); // pre-pack save migration
    if (!raw) return;
    var d = JSON.parse(raw);
    ["mode", "weakOnly", "soundOn", "score", "streak", "best",
     "correct", "answered"].forEach(function (k) {
      if (d[k] !== undefined) S[k] = d[k];
    });
    if (d.perPeg) Object.keys(d.perPeg).forEach(function (k) {
      if (S.perPeg[k]) S.perPeg[k] = d.perPeg[k];
    });
  } catch (e) { /* corrupted storage: start fresh */ }
}
// Cumulative learning stats across games (drill progress itself lives
// in the per-pack save). Persisted separately so a pack switch does
// not erase board, cards, and numbers totals.
var STATS = { boardsCompleted: 0, placements: 0,
  cardsCompleted: 0, pairsFound: 0, numbersBest: 0 };
function statsKey() { return STORE_KEY + ":stats"; }
function saveStats() {
  try { localStorage.setItem(statsKey(), JSON.stringify(STATS)); } catch (e) {}
}
function loadStats() {
  try {
    var d = JSON.parse(localStorage.getItem(statsKey()) || "null");
    if (d) ["boardsCompleted", "placements", "cardsCompleted",
      "pairsFound", "numbersBest"].forEach(function (k) {
        if (d[k] !== undefined) STATS[k] = d[k];
      });
  } catch (e) {}
}
loadStats();
function renderStats() {
  var body = el("stats-body");
  if (!body) return;
  var acc = S.answered ? Math.round(100 * S.correct / S.answered) + "%" : "-";
  var m = masteredCount();
  var weak = pegs().filter(function (p) { return !S.perPeg[p[0]].mastered; })
    .sort(function (a, b) { return S.perPeg[a[0]].streak - S.perPeg[b[0]].streak; })
    .slice(0, 5);
  var strip = pegs().map(function (p) {
    return '<span class="stat-peg' + (S.perPeg[p[0]].mastered ? " on" : "")
      + '" title="' + p[0] + " " + p[2] + '">' + p[0] + "</span>";
  }).join("");
  var boardTotal = B.pegs.length;
  var boardPct = boardTotal ? Math.round(100 * B.placed / boardTotal) : 0;
  var cardPairs = C.deck.length / 2;
  var cardAcc = C.moves ? Math.round(100 * C.matches / C.moves) + "%" : "-";
  body.innerHTML =
    '<div class="stats-section"><h4>Peg Drill</h4>'
    + '<div class="stats-row"><span>Score</span><b>' + S.score + "</b></div>"
    + '<div class="stats-row"><span>Best streak</span><b>' + S.best + "</b></div>"
    + '<div class="stats-row"><span>Accuracy</span><b>' + acc + "</b></div>"
    + '<div class="stats-row"><span>Mastered</span><b>' + m + "/" + pegs().length + "</b></div>"
    + '<div class="bar"><i style="width:' + (100 * m / pegs().length) + '%"></i></div>'
    + '<div>' + strip + "</div>"
    + '<div class="stats-row"><span>Weakest next</span><b>' + (weak.length
      ? weak.map(function (p) { return p[0] + " " + p[2]; }).join(", ")
      : "All mastered!") + "</b></div></div>"
    + '<div class="stats-section"><h4>Peg Board</h4>'
    + '<div class="stats-row"><span>Boards completed</span><b>' + STATS.boardsCompleted + "</b></div>"
    + '<div class="stats-row"><span>Total placements</span><b>' + STATS.placements + "</b></div>"
    + '<div class="stats-row"><span>This board</span><b>' + B.placed + "/" + boardTotal + "</b></div>"
    + '<div class="bar"><i style="width:' + boardPct + '%"></i></div></div>'
    + '<div class="stats-section"><h4>Cards</h4>'
    + '<div class="stats-row"><span>Games completed</span><b>' + STATS.cardsCompleted + "</b></div>"
    + '<div class="stats-row"><span>Pairs found</span><b>' + STATS.pairsFound + "</b></div>"
    + '<div class="stats-row"><span>This game</span><b>' + C.matches + "/" + cardPairs + " pairs, " + C.moves + " moves</b></div>"
    + '<div class="stats-row"><span>This game accuracy</span><b>' + cardAcc + "</b></div></div>"
    + '<div class="stats-section"><h4>Numbers</h4>'
    + '<div class="stats-row"><span>Longest list</span><b>' + STATS.numbersBest + "</b></div>"
    + '<div class="stats-row"><span>Current list</span><b>' + N.list.length + "</b></div>"
    + '<div class="stats-row"><span>Current streak</span><b>' + N.streak + "</b></div></div>";
}
function resetStats() {
  if (!window.confirm("Reset all stats? Scores, mastered pegs, and game totals will be cleared.")) return;
  try { localStorage.removeItem(packKey()); } catch (e) {}
  S.score = 0; S.streak = 0; S.best = 0; S.correct = 0; S.answered = 0;
  pegs().forEach(function (p) { S.perPeg[p[0]] = { streak: 0, mastered: false }; });
  STATS.boardsCompleted = 0; STATS.placements = 0;
  STATS.cardsCompleted = 0; STATS.pairsFound = 0; STATS.numbersBest = 0;
  saveStats();
  updateStats();
  renderStats();
  if (S.mode === "study") nextStudy(); else newQuestion();
}
function el(id) { return document.getElementById(id); }
function shuffle(a) {
  for (var i = a.length - 1; i > 0; i--) {
    var j = Math.floor(Math.random() * (i + 1));
    var t = a[i]; a[i] = a[j]; a[j] = t;
  }
  return a;
}
function sample(a, n, exclude) {
  var pool = a.filter(function (x) { return x !== exclude; });
  return shuffle(pool.slice()).slice(0, n);
}
function masteredCount() {
  return pegs().filter(function (p) { return S.perPeg[p[0]].mastered; }).length;
}
function pool() {
  if (!S.weakOnly) return pegs().slice();
  var weak = pegs().filter(function (p) { return !S.perPeg[p[0]].mastered; });
  return weak.length ? weak : pegs().slice();
}
function playSound(key) {
  if (!S.soundOn) return;
  try {
    var a = new Audio(S.pack.sounds[key]);
    a.play();
  } catch (e) { /* audio unavailable: stay silent */ }
}
function updateStats() {
  el("st-score").textContent = S.score;
  el("st-streak").textContent = S.streak;
  el("st-best").textContent = S.best;
  el("st-acc").textContent = S.answered
    ? Math.round(100 * S.correct / S.answered) + "%" : "-";
  var m = masteredCount();
  el("st-mastered").textContent = m + "/" + pegs().length;
  el("master-bar").style.width = (100 * m / pegs().length) + "%";
  el("pool-note").hidden = !(S.weakOnly && m === pegs().length);
}
function clear(el_) { el_.innerHTML = ""; }
function choiceButton(html, value) {
  var b = document.createElement("button");
  b.type = "button";
  b.className = "choice";
  b.innerHTML = html;
  b.addEventListener("click", function () { answer(value); });
  return b;
}
function imgTag(num) {
  return '<img src="' + S.pack.images[num] + '" alt="">';
}
function pegLabel(p) { return p[0] + " " + p[1]; }
function pegSummary(p) { return p[0] + " " + p[1] + " " + p[2] + " " + p[3]; }

function newQuestion() {
  S.token++;
  var p = pool()[Math.floor(Math.random() * pool().length)];
  var mode = S.mode;
  var choices = [], correct = null;
  if (mode === "num-pic" || mode === "letter-pic") {
    correct = p;
    choices = shuffle([p].concat(sample(pegs(), 3, p)));
  } else if (mode === "pic-num") {
    correct = p[0];
    choices = shuffle([p[0]].concat(sample(pegs().map(function (q) { return q[0]; }), 3, p[0])));
  } else if (mode === "num-action") {
    correct = p[3];
    choices = shuffle([p[3]].concat(sample(pegs().map(function (q) { return q[3]; }), 3, p[3])));
  }
  S.current = { peg: p, choices: choices, correct: correct, answered: false };
  renderQuestion();
}
function renderQuestion() {
  var c = S.current, p = c.peg;
  var prompt = el("prompt"), choices = el("choices");
  clear(prompt); clear(choices);
  el("feedback").hidden = true;
  el("next-btn").hidden = true;
  el("recall-form").hidden = true;
  if (S.mode === "num-pic") {
    prompt.textContent = "Which picture is " + pegLabel(p) + "?";
    c.choices.forEach(function (q) {
      choices.appendChild(choiceButton(imgTag(q[0]) + "<span>" + q[2] + "</span>", q));
    });
  } else if (S.mode === "letter-pic") {
    prompt.textContent = "Which picture is " + p[1] + "?";
    c.choices.forEach(function (q) {
      choices.appendChild(choiceButton(imgTag(q[0]) + "<span>" + q[2] + "</span>", q));
    });
  } else if (S.mode === "pic-num") {
    prompt.innerHTML = imgTag(p[0]) + "<div>" + p[2] + "</div>";
    c.choices.forEach(function (n) {
      choices.appendChild(choiceButton("<span>" + n + "</span>", n));
    });
  } else if (S.mode === "num-action") {
    prompt.textContent = "What does " + pegLabel(p) + " do?";
    c.choices.forEach(function (a) {
      choices.appendChild(choiceButton("<span>" + a + "</span>", a));
    });
  } else if (S.mode === "recall") {
    prompt.textContent = pegLabel(p) + " \u2014 type the picture's name.";
    el("recall-form").hidden = false;
    el("recall-input").value = "";
    el("recall-input").focus();
  }
}
function gradeAnswer(ok, peg) {
  S.answered++;
  var entry = S.perPeg[peg[0]];
  if (ok) {
    S.score++;
    S.streak++;
    if (S.streak > S.best) S.best = S.streak;
    S.correct++;
    entry.streak++;
    if (!entry.mastered && entry.streak >= MASTERY) {
      entry.mastered = true;
      var tok = S.token;
      setTimeout(function () {
        if (tok === S.token) playSound("correct");
      }, 900);
    }
    playSound(String(peg[0]));
  } else {
    S.streak = 0;
    entry.streak = 0;
    playSound("wrong");
  }
  save();
  updateStats();
}
function showFeedback(ok, peg) {
  var fb = el("feedback");
  fb.hidden = false;
  fb.innerHTML = imgTag(peg[0]) + "<div>" +
    (ok ? '<span class="ok">Correct!</span> '
        : '<span class="no">Not quite.</span> ') +
    pegSummary(peg) + "</div>";
  el("next-btn").hidden = false;
  var tok = S.token;
  setTimeout(function () {
    if (tok === S.token && S.current && S.current.answered) nextQuestion();
  }, ADVANCE_MS);
}
function markChoices(isCorrect) {
  var btns = el("choices").querySelectorAll("button");
  btns.forEach(function (b, i) {
    b.disabled = true;
    var v = S.current.choices[i];
    if (v === undefined) return;
    if (isCorrect(v)) b.classList.add("correct");
    else if (v === S.current._picked) b.classList.add("wrong");
  });
}
function answer(value) {
  var c = S.current;
  if (!c || c.answered) return;
  c.answered = true;
  c._picked = value;
  var ok = (value === c.correct);
  gradeAnswer(ok, c.peg);
  if (S.mode === "num-pic" || S.mode === "letter-pic") {
    markChoices(function (v) { return v[0] === c.correct[0]; });
  } else {
    markChoices(function (v) { return v === c.correct; });
  }
  showFeedback(ok, c.peg);
}
function gradeRecall() {
  var c = S.current;
  if (!c || c.answered) return;
  c.answered = true;
  var typed = el("recall-input").value.trim().toLowerCase();
  var ok = typed === c.peg[2].toLowerCase();
  gradeAnswer(ok, c.peg);
  showFeedback(ok, c.peg);
}
function nextQuestion() {
  if (S.mode === "study") { nextStudy(); return; }
  newQuestion();
}
function showStudy() {
  var p = S.studyPeg;
  el("study-num").textContent = p[0];
  el("study-letter").textContent = p[1];
  el("study-img").src = S.pack.images[p[0]];
  el("study-summary").textContent = pegSummary(p);
  el("study-front").hidden = S.studyFlipped;
  el("study-back").hidden = !S.studyFlipped;
}
function nextStudy() {
  var next = pegs()[Math.floor(Math.random() * pegs().length)];
  if (pegs().length > 1 && S.studyPeg && next[0] === S.studyPeg[0]) {
    next = pegs()[(next[0] + 1) % pegs().length];
  }
  S.studyPeg = next;
  S.studyFlipped = false;
  showStudy();
}
function setMode(mode) {
  S.mode = mode;
  el("mode").value = mode;
  var study = mode === "study";
  el("game-card").hidden = study;
  el("study-card").hidden = !study;
  if (study) { if (!S.studyPeg) nextStudy(); else showStudy(); }
  else newQuestion();
  save();
}
// --- Peg packs: importable, swappable, deletable sets of pegs +
// pictures + sounds. Same single-file JSON format as the desktop app:
// {format: "mnemonic-drill-pack", version: 1, id, name,
//  pegs: [{number, letter, noun, action} x 26],
//  images: {"0": "data:image/png;base64,..."},
//  sounds: {"0": "data:audio/wav;base64,...", correct, wrong}}.
// Imported packs live in IndexedDB (localStorage is too small for pictures);
// progress stays per pack in localStorage. The built-in pack can't be deleted.
var packStore = {
  mem: {}, useMem: false, db: null,
  open: function () {
    var self = this;
    return new Promise(function (resolve) {
      if (self.db || self.useMem) return resolve();
      if (!window.indexedDB) { self.useMem = true; return resolve(); }
      var req;
      try { req = window.indexedDB.open("mnemonic-drill", 1); }
      catch (e) { self.useMem = true; return resolve(); }
      req.onupgradeneeded = function () {
        if (!req.result.objectStoreNames.contains("packs"))
          req.result.createObjectStore("packs", { keyPath: "id" });
      };
      req.onsuccess = function () { self.db = req.result; resolve(); };
      req.onerror = function () { self.useMem = true; resolve(); };
    });
  },
  all: function () {
    var self = this;
    return new Promise(function (resolve) {
      if (self.useMem || !self.db) {
        return resolve(Object.keys(self.mem).map(function (k) { return self.mem[k]; }));
      }
      var req;
      try { req = self.db.transaction("packs", "readonly").objectStore("packs").getAll(); }
      catch (e) { return resolve([]); }
      req.onsuccess = function () { resolve(req.result || []); };
      req.onerror = function () { resolve([]); };
    });
  },
  put: function (pack) {
    var self = this;
    return new Promise(function (resolve) {
      if (self.useMem || !self.db) { self.mem[pack.id] = pack; return resolve(); }
      var tx = self.db.transaction("packs", "readwrite").objectStore("packs").put(pack);
      tx.onsuccess = function () { resolve(); };
      tx.onerror = function () { resolve(); };
    });
  },
  del: function (id) {
    var self = this;
    return new Promise(function (resolve) {
      if (self.useMem || !self.db) { delete self.mem[id]; return resolve(); }
      var tx = self.db.transaction("packs", "readwrite").objectStore("packs").delete(id);
      tx.onsuccess = function () { resolve(); };
      tx.onerror = function () { resolve(); };
    });
  }
};
function validatePackData(d) {
  var errors = [];
  if (!d || typeof d !== "object") return ["pack is not a JSON object"];
  if (d.format !== "mnemonic-drill-pack") errors.push("format must be mnemonic-drill-pack");
  if (d.version !== 1) errors.push("version must be 1");
  if (typeof d.id !== "string" || !/^[a-z0-9][a-z0-9_-]*$/.test(d.id))
    errors.push("id must be lowercase letters, digits, - or _");
  if (typeof d.name !== "string" || !d.name.trim()) errors.push("name must be non-empty");
  if (!Array.isArray(d.pegs) || d.pegs.length !== 26) {
    errors.push("pegs must be exactly 26 entries");
    return errors;
  }
  var seen = {};
  d.pegs.forEach(function (e) {
    if (!e || typeof e !== "object") { errors.push("each peg must be an object"); return; }
    if (typeof e.number !== "number" || e.number < 0 || e.number > 25 || seen[e.number])
      errors.push("bad or duplicate peg number " + e.number);
    seen[e.number] = true;
    ["letter", "noun", "action"].forEach(function (k) {
      if (typeof e[k] !== "string" || !e[k].trim())
        errors.push("peg " + e.number + ": " + k + " must be non-empty");
    });
  });
  if (Object.keys(seen).length !== 26) errors.push("pegs must cover 0-25 exactly once");
  return errors;
}
function packFromData(d) {
  return { id: d.id, name: d.name,
    // Canonical order: pegs sorted by number, so every game that lays
    // pegs out (notably the Peg Board) sees 0-25 in the same order.
    pegs: d.pegs.map(function (e) {
      return [e.number, e.letter, e.noun, e.action];
    }).sort(function (a, b) { return a[0] - b[0]; }),
    images: d.images || {}, sounds: d.sounds || {} };
}
function exportPackJSON(pack) {
  return { format: "mnemonic-drill-pack", version: 1, id: pack.id,
    name: pack.name,
    pegs: pack.pegs.map(function (p) {
      return { number: p[0], letter: p[1], noun: p[2], action: p[3] };
    }),
    images: pack.images, sounds: pack.sounds };
}
function refreshPackSelect() {
  var sel = el("pack");
  sel.innerHTML = "";
  S.packList.forEach(function (p) {
    var opt = document.createElement("option");
    opt.value = p.id;
    opt.textContent = p.name;
    sel.appendChild(opt);
  });
  sel.value = S.pack.id;
}
function setPack(pack) {
  S.pack = pack;
  resetPerPeg();
  S.score = 0; S.streak = 0; S.best = 0; S.correct = 0; S.answered = 0;
  S.current = null; S.studyPeg = null; S.studyFlipped = false;
  load();
  refreshPackSelect();
  save();
  updateStats();
  if (S.mode === "study") nextStudy(); else newQuestion();
}
function importPackData(d) {
  var errors = validatePackData(d);
  if (errors.length) return Promise.reject(new Error(errors.join("; ")));
  if (S.packList.some(function (p) { return p.id === d.id; }))
    return Promise.reject(new Error("a pack with id " + d.id + " already exists"));
  var pack = packFromData(d);
  return packStore.put(pack).then(function () {
    S.packList.push(pack);
    setPack(pack);
    return pack;
  });
}
function deletePackById(id) {
  if (id === "builtin") return Promise.reject(new Error("builtin pack can't be deleted"));
  return packStore.del(id).then(function () {
    S.packList = S.packList.filter(function (p) { return p.id !== id; });
    if (S.pack.id === id) setPack(BUILTIN_PACK);
    else refreshPackSelect();
  });
}

// --- Menu and new games (Peg Board, Memory Cards, Number Memorizer) ---
var currentView = "menu";
var trayOpen = false;
var trayMouseOpened = false;
var VIEW_NAMES = { menu: "Main Menu", drill: "Peg Drill", board: "Peg Board",
  cards: "Cards", numbers: "Numbers", reference: "Reference" };
var TRAY_TITLES = { menu: "App Settings", drill: "Peg Drill Settings",
  board: "Peg Board Settings", cards: "Cards Settings",
  numbers: "Numbers Settings", reference: "Reference Settings" };
function showView(v) {
  currentView = v;
  ["menu", "drill", "board", "cards", "numbers", "reference"].forEach(function (k) {
    el("view-" + k).hidden = (k !== v);
  });
  el("view-name").textContent = VIEW_NAMES[v] || v;
  el("back-btn").hidden = (v === "menu");
  el("game-reset-btn").hidden = !(v === "drill" || v === "board" || v === "cards" || v === "numbers");
  ["app", "drill", "board", "cards", "numbers", "reference"].forEach(function (k) {
    el("tray-" + k).hidden = ((v === "menu" ? "app" : v) !== k);
  });
  el("tray-title").textContent = TRAY_TITLES[v] || "Settings";
  closeTray();
  el("games-drop").hidden = true;
  el("games-btn").setAttribute("aria-expanded", "false");
}
// Reset Drill: restart the game on screen from its initial state,
// keeping the current game settings (drill mode, board shape/size,
// cards grid, number format). Drill session counters reset; the
// best streak and per-peg mastery are records, so they are kept.
function resetCurrentGame() {
  if (currentView === "drill") {
    S.score = 0; S.streak = 0; S.correct = 0; S.answered = 0;
    if (S.mode === "study") { S.studyPeg = null; nextStudy(); }
    else newQuestion();
    updateStats();
    save();
  }
  else if (currentView === "board") startBoard();
  else if (currentView === "cards") startCards();
  else if (currentView === "numbers") startNumbers();
}
// Filled rectangle keeps Width and Height. Hollow rectangle keeps
// Width and takes Peg Count, its height chosen automatically. Every
// other shape takes Peg Count only.
function syncBoardSizeInputs() {
  var v = el("board-shape").value;
  el("board-w-label").hidden = (v !== "rectangle" && v !== "hrect");
  el("board-h-label").hidden = (v !== "rectangle");
  el("board-count-label").hidden = (v === "rectangle");
}
function openTray() {
  trayOpen = true;
  el("tray-wrap").classList.add("open");
  el("grab-bar").setAttribute("aria-expanded", "true");
  el("grab-chev").textContent = "▴";
  el("settings-btn").setAttribute("aria-pressed", "true");
  renderStats();
}
function closeTray() {
  trayOpen = false;
  trayMouseOpened = false;
  el("tray-wrap").classList.remove("open");
  el("grab-bar").setAttribute("aria-expanded", "false");
  el("grab-chev").textContent = "▾";
  el("settings-btn").setAttribute("aria-pressed", "false");
}
function toggleTray() { if (trayOpen) closeTray(); else openTray(); }

// Pure helpers, unit-testable through window.MnemonicDrill.
function shapeCells(shape, w, h) {
  var cells = [];
  for (var r = 0; r < h; r++) {
    for (var c = 0; c < w; c++) {
      var ok = true;
      if (shape === "triangle") ok = (c <= r);
      if (shape === "reverse") ok = (c + r <= w - 1);
      if (shape === "circle") {
        var dx = (c - (w - 1) / 2) / (w / 2);
        var dy = (r - (h - 1) / 2) / (h / 2);
        ok = (dx * dx + dy * dy <= 1.0001);
      }
      if (ok) cells.push({ r: r, c: c, label: String.fromCharCode(65 + r) + (c + 1) });
    }
  }
  return cells;
}
function boardCells(shape, w, h) {
  return shapeCells(shape, w, h).slice(0, 25);
}
function cellLabel(r, c) { return String.fromCharCode(65 + r) + (c + 1); }
// Hollow shapes: the outline of a filled shape, ordered clockwise
// from the left side, so peg 1 always starts on the left and the
// rest follow the palace route around the outside.
function hollowSet(baseShape, w, h) {
  var filled = {};
  shapeCells(baseShape, w, h).forEach(function (cell) { filled[cell.r + ":" + cell.c] = true; });
  var out = {};
  for (var r = 0; r < h; r++) for (var c = 0; c < w; c++) {
    if (!filled[r + ":" + c]) continue;
    if (r === 0 || r === h - 1 || c === 0 || c === w - 1 ||
        !filled[(r - 1) + ":" + c] || !filled[(r + 1) + ":" + c] ||
        !filled[r + ":" + (c - 1)] || !filled[r + ":" + (c + 1)]) {
      out[r + ":" + c] = true;
    }
  }
  return out;
}
function rectPerimeterOrder(set, w, h) {
  // Clockwise from the left side: start at the left column just
  // above the middle, go up to the top, across the top, down the
  // right side, across the bottom, and back up the left side to the
  // start. Peg 1 is always on the left. A one-cell-wide board is
  // just a line.
  var cells = [];
  function take(r, c) { if (set[r + ":" + c]) cells.push({ r: r, c: c, label: cellLabel(r, c) }); }
  if (w <= 1 || h <= 1) {
    for (var r = 0; r < h; r++) for (var c = 0; c < w; c++) take(r, c);
    return cells;
  }
  var sr = Math.floor((h - 1) / 2);
  for (var r = sr; r >= 0; r--) take(r, 0);
  for (var c = 1; c < w; c++) take(0, c);
  for (var r = 1; r < h; r++) take(r, w - 1);
  for (var c = w - 2; c >= 0; c--) take(h - 1, c);
  for (var r = h - 2; r > sr; r--) take(r, 0);
  return cells;
}
function trianglePerimeterOrder(set, w, h) {
  // Clockwise from the left side: start at the left edge just above
  // the middle, go up to the top vertex, down the diagonal, left
  // along the base, and back up the left edge to the start. Peg 1
  // is always on the left. (The step from the top vertex onto the
  // diagonal is diagonal on the grid; every other step is
  // orthogonal.)
  var cells = [];
  function take(r, c) { if (set[r + ":" + c]) cells.push({ r: r, c: c, label: cellLabel(r, c) }); }
  var sr = Math.floor((h - 1) / 2);
  for (var r = sr; r >= 0; r--) take(r, 0);
  for (var d = 1; d < h; d++) take(d, d);
  for (var c = h - 2; c >= 0; c--) take(h - 1, c);
  for (var r = h - 2; r > sr; r--) take(r, 0);
  return cells;
}
function angleOrder(set, w, h) {
  // Clockwise from the leftmost point: polar angle around the center,
  // math angle descending, so west comes first, then over the top.
  var cr = (h - 1) / 2, cc = (w - 1) / 2;
  var cells = [];
  for (var r = 0; r < h; r++) for (var c = 0; c < w; c++)
    if (set[r + ":" + c]) cells.push({ r: r, c: c, label: cellLabel(r, c) });
  cells.sort(function (a, b) {
    var aa = Math.atan2(cr - a.r, a.c - cc);
    var ab = Math.atan2(cr - b.r, b.c - cc);
    if (ab !== aa) return ab - aa;
    var da = (a.c - cc) * (a.c - cc) + (a.r - cr) * (a.r - cr);
    var db = (b.c - cc) * (b.c - cc) + (b.r - cr) * (b.r - cr);
    return da - db;
  });
  return cells;
}
function hollowCells(baseShape, w, h, orderFn) {
  return orderFn(hollowSet(baseShape, w, h), w, h);
}
function scoreLess(a, b) {
  for (var i = 0; i < a.length; i++) if (a[i] !== b[i]) return a[i] < b[i];
  return false;
}
function genNumber(fmt, rnd) {
  rnd = rnd || Math.random;
  var out = "";
  for (var i = 0; i < fmt.length; i++)
    out += (fmt[i] === "#") ? String(Math.floor(rnd() * 10)) : fmt[i];
  return out;
}
function digitsOf(s) { return s.replace(/[^0-9]/g, "").split(""); }
function weightedPick(list, rnd) {
  rnd = rnd || Math.random;
  var weights = list.map(function (it) { return (it.fail + 1) / (it.ok + 1) + 0.25; });
  var total = 0;
  weights.forEach(function (w) { total += w; });
  var x = rnd() * total;
  for (var i = 0; i < list.length; i++) {
    x -= weights[i];
    if (x <= 0) return list[i];
  }
  return list[list.length - 1];
}

// --- Peg Board ---
var B = { shape: "rectangle", w: 5, h: 4, mode: "place", promptType: "random", hollow: false,
  cells: [], pegs: [], remaining: [], current: null, score: 0, placed: 0,
  armed: false, peekUntil: 0 };
function boardPromptHTML(p, type) {
  if (type === "picture") return imgTag(p[0]);
  if (type === "number") return "<span>" + p[0] + "</span>";
  if (type === "name") return "<span>" + p[2] + "</span>";
  return "<span>" + p[3] + "</span>";
}
function boardPromptType() {
  if (B.promptType !== "random") return B.promptType;
  var types = ["picture", "number", "name", "action"];
  return types[Math.floor(Math.random() * types.length)];
}
function startBoard() {
  B.shape = el("board-shape").value;
  B.hollow = (B.shape.charAt(0) === "h");
  B.mode = el("board-mode").value;
  B.promptType = el("board-prompt").value;
  // A board holds at most 25 pegs (peg 0 is never placed: counting
  // trains actual objects, starting at 1).
  var shapeNote = "";
  if (B.shape === "rectangle") {
    B.w = Math.max(1, Math.min(8, parseInt(el("board-w").value, 10) || 5));
    B.h = Math.max(1, Math.min(8, parseInt(el("board-h").value, 10) || 4));
    // Trim the height (then width) so no square is left blank, and
    // show the trimmed size in the inputs.
    var trimmed = false;
    while (B.w * B.h > 25) {
      if (B.h > 1) B.h--;
      else B.w--;
      trimmed = true;
    }
    B.cells = boardCells(B.shape, B.w, B.h);
    if (trimmed) shapeNote = "Board trimmed to fit 25 pegs.";
    el("board-w").value = String(B.w);
    el("board-h").value = String(B.h);
  } else if (B.shape === "hrect") {
    // Hollow rectangle: Width is set, Height is not. The height is
    // the tallest one whose outline the requested pegs can fill, so
    // the shape always completes with no more stations than pegs.
    // (A wide board alone can force more stations than requested;
    // then height 1 is the closest the shape can get.)
    var want = Math.max(1, Math.min(25, parseInt(el("board-count").value, 10) || 20));
    B.w = Math.max(1, Math.min(8, parseInt(el("board-w").value, 10) || 5));
    var bestH = 1;
    var bestCells = hollowCells("rectangle", B.w, 1, rectPerimeterOrder);
    for (var h = 2; h <= 8; h++) {
      var cells = hollowCells("rectangle", B.w, h, rectPerimeterOrder);
      if (cells.length > want) break;
      bestH = h; bestCells = cells;
    }
    B.h = bestH; B.cells = bestCells;
    el("board-w").value = String(B.w);
    el("board-count").value = String(B.cells.length);
    shapeNote = "Hollow rectangle " + B.w + " wide × " + B.h + " high holds "
      + B.cells.length + " pegs."
      + (B.cells.length > want ? " Width alone needs " + B.cells.length + "." : "");
  } else {
    // Every other shape is sized by peg count, not width and height:
    // Peg Count is a hard ceiling, so the board takes the largest
    // shape at or under the requested count, never more stations
    // than pegs. A triangle keeps 1 peg on top and the most on the
    // bottom row, its reverse keeps 1 on the bottom and the most on
    // top, and a circle stays round. Hollow shapes run clockwise
    // from the left side. The actual count is written back.
    var want = Math.max(1, Math.min(25, parseInt(el("board-count").value, 10) || 20));
    var names = { triangle: "Triangle", reverse: "Triangle (reverse)", circle: "Circle",
      htriangle: "Hollow triangle", hcircle: "Hollow circle", hoval: "Hollow oval" };
    if (B.shape === "htriangle" || B.shape === "hcircle") {
      var best = 1, bestCount = 0;
      for (var s = 1; s <= 8; s++) {
        var cells = (B.shape === "htriangle")
          ? hollowCells("triangle", s, s, trianglePerimeterOrder)
          : hollowCells("circle", s, s, angleOrder);
        if (cells.length > want || cells.length === 0) continue;
        if (cells.length > bestCount) { bestCount = cells.length; best = s; B.cells = cells; }
      }
      B.w = best; B.h = best;
    } else if (B.shape === "hoval") {
      // An oval needs width and height, so search every landscape
      // and portrait pair: largest count at or under the request
      // wins, then the most square-like shape, then landscape.
      var bestScore = null;
      for (var w = 1; w <= 8; w++) for (var h = 1; h <= 8; h++) {
        if (w === h) continue;
        var cells = hollowCells("circle", w, h, angleOrder);
        if (cells.length > want || cells.length === 0) continue;
        var score = [-cells.length, Math.abs(w - h), w < h ? 1 : 0, w * h, w];
        if (!bestScore || scoreLess(score, bestScore)) {
          bestScore = score; B.w = w; B.h = h; B.cells = cells;
        }
      }
    } else {
      var best = 1, bestFull = 0;
      for (var s = 1; s <= 8; s++) {
        var full = shapeCells(B.shape, s, s).length;
        if (full > want) continue;
        if (full > bestFull) { bestFull = full; best = s; }
      }
      B.w = best; B.h = best;
      B.cells = shapeCells(B.shape, B.w, B.h);
    }
    el("board-count").value = String(B.cells.length);
    if (B.cells.length !== want) {
      shapeNote = "Largest " + (names[B.shape] || B.shape) + " within " + want
        + " pegs holds " + B.cells.length + " pegs.";
    }
  }
  // Fixed placement, never shuffled: pegs 1 to 25 sit in the board's
  // cell order (row-major for filled boards, clockwise from the left
  // for hollow ones), so a peg always lands in the same square on
  // the same board. Bear (1) is always the first square and Fox (5)
  // is always the 5th square of a 5-wide rectangle board, wherever
  // that board is opened. Peg 0 is excluded on purpose: the board
  // trains counting real objects, starting at 1. Hollow boards show
  // blank squares, and the first square glows so the start is visible.
  B.pegs = pegs().slice().sort(function (a, b) { return a[0] - b[0]; })
    .filter(function (p) { return p[0] > 0; })
    .slice(0, B.cells.length);
  B.remaining = B.pegs.slice();
  B.score = 0; B.placed = 0; B.armed = false; B.peekUntil = 0;
  el("board-note").textContent = shapeNote;
  el("board-feedback").innerHTML = "";
  nextBoardPrompt();
  renderBoard();
  updateBoardScore();
  fitBoard();
}
function nextBoardPrompt() {
  // Prompts come only from pegs that have a square on this board:
  // B.pegs is sliced to B.cells.length at board start, and this filter
  // keeps that promise even if state ever desyncs, so a prompt can
  // never ask for a peg with nowhere to go.
  var pool = B.remaining.filter(function (p) { return boardCellIndexForPeg(p) >= 0; });
  if (!pool.length) { B.current = null; renderBoardPrompt(); return; }
  B.current = pool[Math.floor(Math.random() * pool.length)];
  B.armed = false;
  renderBoardPrompt();
}
function renderBoardPrompt() {
  var wrap = el("board-prompt-wrap");
  wrap.innerHTML = "";
  if (!B.current) {
    wrap.innerHTML = '<div class="board-again"><div class="feedback"><span class="ok">Board complete!</span> '
      + B.score + ' pegs placed.</div><button type="button" class="bigbtn" id="board-again-btn">Again!</button></div>';
    el("board-again-btn").addEventListener("click", startBoard);
    return;
  }
  var chip = document.createElement("div");
  chip.className = "prompt-chip";
  chip.setAttribute("draggable", "true");
  chip.innerHTML = boardPromptHTML(B.current, boardPromptType())
    + '<span style="font-size:.9rem;font-weight:600">Place this peg on the board</span>';
  chip.addEventListener("click", function () {
    B.armed = !B.armed;
    chip.classList.toggle("armed", B.armed);
  });
  chip.addEventListener("dragstart", function (e) {
    try { e.dataTransfer.setData("text/plain", String(B.current[0])); } catch (err) {}
  });
  wrap.appendChild(chip);
}
function boardCellIndexForPeg(peg) {
  for (var i = 0; i < B.pegs.length; i++) if (B.pegs[i][0] === peg[0]) return i;
  return -1;
}
function boardAttempt(cellIdx) {
  if (!B.current) return;
  var grid = el("board-grid");
  var cellEl = grid.querySelector('[data-cell="' + cellIdx + '"]');
  if (boardCellIndexForPeg(B.current) === cellIdx) {
    var placedPeg = B.current;
    var placedLabel = B.hollow ? ("square " + (cellIdx + 1)) : B.cells[cellIdx].label;
    B.score++; B.placed++;
    STATS.placements++; saveStats();
    B.remaining = B.remaining.filter(function (p) { return p[0] !== B.current[0]; });
    playSound(String(B.current[0]));
    el("board-feedback").innerHTML = '<span class="ok">Placed: ' + placedPeg[2]
      + " (" + placedPeg[0] + ") on " + placedLabel + ".</span>";
    nextBoardPrompt();
    renderBoard();
    updateBoardScore();
    if (!B.current) { STATS.boardsCompleted++; saveStats(); playSound("correct"); }
  } else {
    playSound("wrong");
    if (cellEl) {
      cellEl.classList.add("flash-wrong");
      setTimeout(function () { cellEl.classList.remove("flash-wrong"); }, 700);
    }
  }
}
function renderBoard() {
  var grid = el("board-grid");
  grid.style.gridTemplateColumns = "repeat(" + B.w + ", 1fr)";
  grid.innerHTML = "";
  var byKey = {};
  B.cells.forEach(function (cell, i) { byKey[cell.r + ":" + cell.c] = i; });
  var peeking = (Date.now() < B.peekUntil);
  for (var r = 0; r < B.h; r++) {
    for (var c = 0; c < B.w; c++) {
      var idx = byKey[r + ":" + c];
      var d = document.createElement("div");
      if (idx === undefined) { d.className = "board-cell sea"; grid.appendChild(d); continue; }
      var peg = B.pegs[idx];
      var revealed = peeking || B.remaining.every(function (p) { return p[0] !== peg[0]; });
      d.className = "board-cell" + (revealed ? " done" : "") + ((B.hollow && idx === 0) ? " start" : "");
      d.setAttribute("data-cell", String(idx));
      if (revealed) {
        var cap = B.hollow ? ("#" + peg[0] + " " + peg[2])
          : ("#" + peg[0] + " " + B.cells[idx].label + " " + peg[2]);
        d.innerHTML = imgTag(peg[0]) + '<span class="coord" title="' + cap + '">' + cap + "</span>";
      } else if (B.mode === "hide") {
        d.innerHTML = "<span>?</span>";
      } else if (B.hollow) {
        d.innerHTML = "";
      } else {
        d.innerHTML = '<span class="coord">' + B.cells[idx].label + "</span>";
      }
      (function (i) {
        d.addEventListener("click", function () { boardAttempt(i); });
        d.addEventListener("dragover", function (e) { e.preventDefault(); });
        d.addEventListener("drop", function (e) { e.preventDefault(); boardAttempt(i); });
      })(idx);
      grid.appendChild(d);
    }
  }
}
function updateBoardScore() {
  el("board-score").textContent = "Placed " + B.placed + "/" + B.pegs.length + " - score " + B.score;
}
// Peg Board sizing: the whole board fits the screen, portrait or
// landscape, so every station is reachable without scrolling or
// zooming. The board takes the smaller of the width available and
// the width that fits the height left after the bar, the prompt,
// the feedback line, and the note; the heading and description
// above scroll off if needed. Runs on board start, on resize and
// orientation change, and whenever the menu bar slides.
function fitBoard() {
  if (!B.cells || !B.cells.length || !B.w || !B.h) return;
  var vw = window.innerWidth || 0;
  var vh = window.innerHeight || 0;
  if (!vw || !vh) return;
  var grid = el("board-grid");
  var view = el("view-board");
  var availW = ((view && view.clientWidth) || Math.floor(vw * 0.94)) - 64;
  if (availW < 120) availW = 120;
  var body = document.body;
  var freed = !!(body && body.classList && body.classList.contains("bar-freed"));
  var shown = !!(body && body.classList && body.classList.contains("bar-shown"));
  var headerH = (freed && !shown) ? 28
    : ((el("topbar") && el("topbar").offsetHeight) || 70);
  var promptH = (el("board-prompt-wrap") && el("board-prompt-wrap").offsetHeight) || 236;
  var feedH = (el("board-feedback") && el("board-feedback").offsetHeight) || 0;
  var noteH = (el("board-note") && el("board-note").offsetHeight) || 20;
  var availH = vh - headerH - promptH - feedH - noteH - 48;
  if (availH < 120) availH = 120;
  var w = Math.min(availW, Math.floor(availH * B.w / B.h));
  grid.style.width = w + "px";
  grid.style.height = Math.floor(w * B.h / B.w) + "px";
}
// Collapsible menu bar: collapseBar slides the bar almost off the
// screen, leaving only its pull tab; showBar slides it back down
// over the game, like the Settings panel; dockBar pins it back in
// its normal place. The tray closes on collapse so it never hangs
// off-screen, and the board refits to the freed space.
function collapseBar() {
  closeTray();
  el("games-drop").hidden = true;
  el("games-btn").setAttribute("aria-expanded", "false");
  document.body.classList.add("bar-freed");
  document.body.classList.remove("bar-shown");
  el("bar-dock-btn").hidden = false;
  el("bar-tab").hidden = false;
  el("bar-tab-label").innerHTML = "&#9660; Menu";
  fitBoard();
  setTimeout(fitBoard, 300);
}
function showBar() {
  document.body.classList.add("bar-freed");
  document.body.classList.add("bar-shown");
  el("bar-tab-label").innerHTML = "&#9650; Menu";
  fitBoard();
  setTimeout(fitBoard, 300);
}
function dockBar() {
  closeTray();
  document.body.classList.remove("bar-freed");
  document.body.classList.remove("bar-shown");
  el("bar-dock-btn").hidden = true;
  el("bar-tab").hidden = true;
  fitBoard();
  setTimeout(fitBoard, 300);
}

// --- Memory Cards ---
var C = { rows: 4, cols: 4, deck: [], first: -1, lock: false, matches: 0, moves: 0 };
function cardBackHTML() {
  if (S.pack.images && S.pack.images.back)
    return '<div class="card-back"><img src="' + S.pack.images.back + '" alt=""></div>';
  return '<div class="card-back">?</div>';
}
function attrFaceHTML(peg, attr) {
  if (attr === "picture") return imgTag(peg[0]);
  if (attr === "number") return '<span class="mem-face-num">' + peg[0] + "</span>";
  if (attr === "letter") return '<span class="mem-face-num">' + peg[1] + "</span>";
  if (attr === "name") return '<span class="mem-face-text">' + peg[2] + "</span>";
  return '<span class="mem-face-text">' + peg[3] + "</span>";
}
var CARD_ATTRS = ["picture", "number", "letter", "name", "action"];
function startCards() {
  C.rows = Math.max(1, Math.min(6, parseInt(el("cards-rows").value, 10) || 4));
  C.cols = Math.max(2, Math.min(6, parseInt(el("cards-cols").value, 10) || 4));
  var total = C.rows * C.cols;
  if (total % 2 !== 0) {
    el("cards-note").textContent = "Rows x columns must be even, so every card has a pair.";
    return;
  }
  el("cards-note").textContent = "";
  el("cards-feedback").innerHTML = "";
  var pairs = Math.min(total / 2, pegs().length);
  var chosen = shuffle(pegs().slice()).slice(0, pairs);
  var cards = [];
  chosen.forEach(function (p) {
    // Each pair is TWO DIFFERENT attributes of the same peg, so a match
    // means recognizing the peg across its representations, not spotting
    // an identical picture twice.
    var attrs = shuffle(CARD_ATTRS.slice()).slice(0, 2);
    cards.push({ peg: p, attr: attrs[0], up: false, matched: false });
    cards.push({ peg: p, attr: attrs[1], up: false, matched: false });
  });
  C.deck = shuffle(cards);
  C.first = -1; C.lock = false; C.matches = 0; C.moves = 0;
  renderCards();
  updateCardsScore();
}
function renderCards() {
  var grid = el("cards-grid");
  grid.style.gridTemplateColumns = "repeat(" + C.cols + ", 1fr)";
  grid.innerHTML = "";
  C.deck.forEach(function (card, i) {
    var d = document.createElement("button");
    d.type = "button";
    d.className = "mem-card" + ((card.up || card.matched) ? " face-up" : "") + (card.matched ? " matched" : "");
    d.innerHTML = (card.up || card.matched) ? attrFaceHTML(card.peg, card.attr) : cardBackHTML();
    (function (idx) {
      d.addEventListener("click", function () { flipCard(idx); });
    })(i);
    grid.appendChild(d);
  });
}
function updateCardsScore() {
  el("cards-score").textContent = "Pairs " + C.matches + "/" + (C.deck.length / 2) + " - moves " + C.moves;
}
function flipCard(i) {
  var card = C.deck[i];
  if (C.lock || card.up || card.matched) return;
  card.up = true;
  if (C.first < 0) { C.first = i; renderCards(); return; }
  C.moves++;
  var prev = C.deck[C.first];
  if (prev.peg[0] === card.peg[0]) {
    prev.matched = true; card.matched = true; C.matches++;
    STATS.pairsFound++;
    playSound(String(card.peg[0]));
    C.first = -1;
    renderCards();
    updateCardsScore();
    if (C.matches === C.deck.length / 2) {
      STATS.cardsCompleted++;
      playSound("correct");
      el("cards-feedback").innerHTML = '<span class="ok">You found every pair!</span> Tap New game to play again.';
    }
    saveStats();
  } else {
    playSound("wrong");
    C.lock = true;
    var a = C.first, b = i;
    C.first = -1;
    renderCards();
    updateCardsScore();
    setTimeout(function () {
      C.deck[a].up = false; C.deck[b].up = false; C.lock = false;
      renderCards();
    }, 900);
  }
}

// --- Number Memorizer ---
var N = { format: "###-###-####", maxList: 5, need: 3, list: [],
  current: null, phase: "study", streak: 0, showAbove: true, showBelow: true,
  showList: false };
var CHEERS = ["Nice!", "Peg perfect!", "On fire!", "Locked in!", "Beautiful recall!"];
function numAdd() {
  N.list.push({ text: genNumber(N.format), ok: 0, fail: 0, last: [] });
  if (N.list.length > STATS.numbersBest) { STATS.numbersBest = N.list.length; saveStats(); }
}
function startNumbers() {
  N.format = el("num-format").value || "###-###-####";
  if (N.format.indexOf("#") < 0) {
    el("num-note").textContent = "Format needs at least one # for a digit.";
    return;
  }
  el("num-note").textContent = "";
  N.maxList = Math.max(1, Math.min(20, parseInt(el("num-max").value, 10) || 5));
  N.need = Math.max(1, Math.min(10, parseInt(el("num-need").value, 10) || 3));
  N.showAbove = el("num-above").checked;
  N.showBelow = el("num-below").checked;
  N.list = []; N.streak = 0;
  numAdd();
  newNumberRound();
}
function newNumberRound() {
  var candidates = N.list.filter(function (it) { return it !== N.current; });
  N.current = weightedPick(candidates.length ? candidates : N.list);
  N.phase = "study";
  el("num-feedback").innerHTML = "";
  renderNumbers();
}
function numRowHTML(kind) {
  // One aligned row walking the format: digit cells and literal separators.
  var fmt = N.current.text, digits = digitsOf(fmt), out = "", di = 0;
  for (var i = 0; i < fmt.length; i++) {
    var ch = fmt[i];
    if (ch >= "0" && ch <= "9") {
      var d = parseInt(ch, 10);
      if (kind === "above") {
        var show = N.showAbove && !(N.current.last[di]);
        out += '<div class="num-cell" data-pos="' + di + '">' +
          (show ? imgTag(d) : '<div style="width:52px;height:52px"></div>') + "</div>";
      } else if (kind === "below") {
        out += '<div class="num-cell" data-pos="' + di + '"></div>';
      } else if (kind === "digits") {
        out += '<div class="num-cell"><div class="num-digit">' + ch + "</div></div>";
      } else if (kind === "review") {
        var cls = N.current.last[di] ? " ok" : " bad";
        out += '<div class="num-cell"><div class="num-digit' + cls + '">' + ch + "</div></div>";
      } else if (kind === "input") {
        out += '<div class="num-cell"><input data-pos="' + di + '" inputmode="numeric" maxlength="1" autocomplete="off" aria-label="Digit ' + (di + 1) + '"></div>';
      }
      di++;
    } else {
      out += '<div class="num-sep">' + ch + "</div>";
    }
  }
  return out;
}
function renderNumbers() {
  var listEl = el("num-list");
  listEl.innerHTML = "";
  N.list.forEach(function (it, idx) {
    var chip = document.createElement("span");
    chip.className = "num-chip" + (it === N.current ? " current" : "");
    chip.textContent = "Number " + (idx + 1) + " (" + it.ok + " wins)"
      + (it === N.current ? " - current" : "");
    listEl.appendChild(chip);
  });
  // The actual numbers stay hidden until the user asks to see them, so
  // the list itself can't give the answers away.
  var scrollEl = el("num-list-numbers");
  scrollEl.hidden = !N.showList;
  if (N.showList) {
    scrollEl.innerHTML = "";
    N.list.forEach(function (it, idx) {
      var row = document.createElement("div");
      row.textContent = "Number " + (idx + 1) + ": " + it.text + " (" + it.ok + " wins)";
      scrollEl.appendChild(row);
    });
  }
  var stage = el("num-stage");
  var html = "";
  if (N.phase === "study") {
    html += '<div class="num-row" id="num-above-row">' + numRowHTML("above") + "</div>";
    html += '<div class="num-row">' + numRowHTML("digits") + "</div>";
    html += '<button class="bigbtn" id="num-test-btn">Test me</button>';
  } else if (N.phase === "test") {
    if (N.showAbove)
      html += '<div class="num-row" id="num-above-row">' + numRowHTML("above") + "</div>";
    html += '<div class="num-row">' + numRowHTML("input") + "</div>";
    if (N.showBelow)
      html += '<div class="num-row" id="num-below-row">' + numRowHTML("below") + "</div>";
    html += '<button class="bigbtn" id="num-check-btn">Check</button>';
  } else {
    html += '<div class="num-row">' + numRowHTML("review") + "</div>";
    html += '<button class="bigbtn" id="num-next-btn">Next number</button>';
  }
  html += '<p class="note">Streak: ' + N.streak + " - memorizing " + N.list.length + " number(s)</p>";
  stage.innerHTML = html;
  var testBtn = el("num-test-btn");
  if (testBtn) testBtn.addEventListener("click", function () {
    N.phase = "test";
    renderNumbers();
    var first = stage.querySelector("input[data-pos]");
    if (first) first.focus();
  });
  var checkBtn = el("num-check-btn");
  if (checkBtn) checkBtn.addEventListener("click", gradeNumbers);
  var nextBtn = el("num-next-btn");
  if (nextBtn) nextBtn.addEventListener("click", newNumberRound);
  if (N.phase === "test") {
    var inputs = stage.querySelectorAll("input[data-pos]");
    inputs.forEach(function (inp) {
      inp.addEventListener("input", function () {
        inp.value = inp.value.replace(/[^0-9]/g, "").slice(0, 1);
        if (N.showBelow) {
          var below = stage.querySelector('#num-below-row [data-pos="' + inp.getAttribute("data-pos") + '"]');
          if (below) below.innerHTML = inp.value ? imgTag(parseInt(inp.value, 10)) : "";
        }
        if (inp.value) {
          var next = stage.querySelector('input[data-pos="' + (parseInt(inp.getAttribute("data-pos"), 10) + 1) + '"]');
          if (next) next.focus();
        }
      });
      inp.addEventListener("keydown", function (e) {
        if (e.key === "Enter") { e.preventDefault(); gradeNumbers(); }
      });
    });
  }
}
function gradeNumbers() {
  if (N.phase !== "test") return;
  var stage = el("num-stage");
  var digits = digitsOf(N.current.text);
  var allOk = true, last = [];
  var inputs = stage.querySelectorAll("input[data-pos]");
  inputs.forEach(function (inp) {
    var i = parseInt(inp.getAttribute("data-pos"), 10);
    var ok = inp.value === digits[i];
    last[i] = ok;
    if (!ok) allOk = false;
  });
  N.current.last = last;
  var fb = el("num-feedback");
  if (allOk) {
    N.current.ok++; N.streak++;
    playSound("correct");
    var cheer = CHEERS[Math.floor(Math.random() * CHEERS.length)];
    fb.innerHTML = '<span class="ok">' + cheer + "</span> You got " + N.current.text + " right.";
    if (N.list.length < N.maxList) {
      numAdd();
      fb.innerHTML += " New number added to your list.";
    } else if (N.list.every(function (it) { return it.ok >= N.need; })) {
      numAdd();
      fb.innerHTML += " Every number hit " + N.need + " wins, so a new number joins the list.";
    }
  } else {
    N.current.fail++; N.streak = 0;
    playSound("wrong");
    fb.innerHTML = '<span class="no">Not quite.</span> The number was ' + N.current.text
      + ". Digits you got right lose their picture above next time.";
  }
  N.phase = "review";
  renderNumbers();
}

// --- Peg Reference ---
var R = { zoom: 1, selected: {} };
try {
  var savedZoom = parseFloat(localStorage.getItem("mnemonic-drill-ref-zoom"));
  if (savedZoom >= 0.5 && savedZoom <= 2) R.zoom = savedZoom;
} catch (err) {}
function refCardHTML(p) {
  return '<button type="button" class="ref-card" data-peg="' + p[0] + '">'
    + imgTag(p[0])
    + '<span class="ref-num">' + p[0] + '</span>'
    + '<span class="ref-meta">' + p[1] + " · " + p[2] + '</span>'
    + '<span class="ref-meta">' + p[3] + '</span></button>';
}
function applyRefZoom() {
  var size = Math.round(120 * R.zoom);
  el("ref-grid").style.gridTemplateColumns = "repeat(auto-fill, minmax(" + size + "px, 1fr))";
  el("ref-zoom-val").textContent = Math.round(R.zoom * 100) + "%";
  try { localStorage.setItem("mnemonic-drill-ref-zoom", String(R.zoom)); } catch (err) {}
}
function updateRefNote() {
  var n = Object.keys(R.selected).length;
  el("ref-note").textContent = n
    ? n + (n === 1 ? " card" : " cards") + " highlighted. Tap a highlighted card to clear it."
    : "Tap a card to highlight it.";
}
function renderReference() {
  var grid = el("ref-grid");
  grid.innerHTML = pegs().slice().sort(function (a, b) { return a[0] - b[0]; })
    .map(function (p) {
      var html = refCardHTML(p);
      if (R.selected[p[0]]) html = html.replace('class="ref-card"', 'class="ref-card selected"');
      return html;
    }).join("");
  applyRefZoom();
  updateRefNote();
}

// Wire the menu and the new games (script runs after the DOM above).
document.querySelectorAll("[data-game]").forEach(function (b) {
  b.addEventListener("click", function () {
    var g = b.getAttribute("data-game");
    showView(g);
    if (g === "board") startBoard();
    else if (g === "cards") startCards();
    else if (g === "numbers") startNumbers();
    else if (g === "reference") renderReference();
    else if (g === "drill") { if (S.mode === "study") nextStudy(); else newQuestion(); }
  });
});
el("ref-grid").addEventListener("click", function (e) {
  var t = e.target, card = null;
  try { card = t.closest ? t.closest(".ref-card") : null; } catch (err) { card = null; }
  if (!card) return;
  var n = parseInt(card.getAttribute("data-peg"), 10);
  if (R.selected[n]) delete R.selected[n]; else R.selected[n] = true;
  card.classList.toggle("selected", !!R.selected[n]);
  updateRefNote();
});
el("ref-zoom-out").addEventListener("click", function () {
  R.zoom = Math.max(0.5, Math.round((R.zoom - 0.25) * 4) / 4); applyRefZoom();
});
el("ref-zoom-in").addEventListener("click", function () {
  R.zoom = Math.min(2, Math.round((R.zoom + 0.25) * 4) / 4); applyRefZoom();
});
el("ref-zoom-reset").addEventListener("click", function () { R.zoom = 1; applyRefZoom(); });
el("ref-clear-btn").addEventListener("click", function () { R.selected = {}; renderReference(); });
el("board-shape").addEventListener("change", syncBoardSizeInputs);
syncBoardSizeInputs();
el("board-new-btn").addEventListener("click", startBoard);
el("board-peek-btn").addEventListener("click", function () {
  B.peekUntil = Date.now() + 3000;
  renderBoard();
  setTimeout(renderBoard, 3000);
});
el("cards-new-btn").addEventListener("click", startCards);
el("num-new-btn").addEventListener("click", startNumbers);
el("num-show-btn").addEventListener("click", function () {
  N.showList = !N.showList;
  var btn = el("num-show-btn");
  btn.setAttribute("aria-pressed", N.showList ? "true" : "false");
  btn.textContent = N.showList ? "Hide numbers" : "Show numbers";
  renderNumbers();
});
el("back-btn").addEventListener("click", function () { showView("menu"); });
el("game-reset-btn").addEventListener("click", resetCurrentGame);
el("games-btn").addEventListener("click", function () {
  var drop = el("games-drop");
  var willOpen = drop.hidden;
  drop.hidden = !willOpen;
  el("games-btn").setAttribute("aria-expanded", willOpen ? "true" : "false");
});
document.addEventListener("click", function (e) {
  var t = e.target;
  var inside = false;
  try { inside = !!(t && t.closest && t.closest(".games-wrap")); } catch (err) { inside = false; }
  if (!inside) {
    el("games-drop").hidden = true;
    el("games-btn").setAttribute("aria-expanded", "false");
  }
});
(function () {
  var grab = el("grab-bar");
  var startY = 0, dragged = false, suppressClick = false;
  var hoverTimer = null;
  grab.addEventListener("pointerdown", function (e) {
    startY = e.clientY; dragged = false;
    trayMouseOpened = (e.pointerType === "mouse");
    try { grab.setPointerCapture(e.pointerId); } catch (err) {}
  });
  grab.addEventListener("pointermove", function (e) {
    var dy = e.clientY - startY;
    if (dy > 28) { dragged = true; openTray(); }
    else if (dy < -28) { dragged = true; closeTray(); }
  });
  // Tap fallback: some phone browsers swallow the click after a
  // pointer-captured tap, so toggle on pointerup when the pointer
  // did not drag, and let the click handler stand down afterwards.
  // Every tap still toggles exactly once, whether or not its click
  // arrives; drags keep their drag behavior and suppress the click.
  grab.addEventListener("pointerup", function () {
    if (dragged) { suppressClick = true; return; }
    suppressClick = true;
    toggleTray();
  });
  grab.addEventListener("click", function () {
    if (suppressClick) { suppressClick = false; return; }
    toggleTray();
  });
  // A mouse-opened tray slides away once the mouse leaves the panel:
  // leaving the grab-bar gives a short grace period to reach the
  // panel, and leaving the panel itself closes at once. Touch and
  // keyboard opens are unaffected (no hover to lose).
  grab.addEventListener("mouseleave", function () {
    if (!trayOpen || !trayMouseOpened) return;
    if (hoverTimer) clearTimeout(hoverTimer);
    hoverTimer = setTimeout(function () {
      if (trayOpen && trayMouseOpened) closeTray();
    }, 300);
  });
  var trayWrap = el("tray-wrap");
  trayWrap.addEventListener("mouseenter", function () {
    if (hoverTimer) { clearTimeout(hoverTimer); hoverTimer = null; }
  });
  trayWrap.addEventListener("mouseleave", function () {
    if (hoverTimer) { clearTimeout(hoverTimer); hoverTimer = null; }
    if (trayOpen && trayMouseOpened) closeTray();
  });
})();
// The menu bar's pull tab: tap toggles the bar, dragging it down
// slides the bar into view and dragging it up slides it away,
// mirroring the Settings grab-bar.
(function () {
  var tab = el("bar-tab");
  var startY = 0, dragged = false, suppressClick = false;
  tab.addEventListener("pointerdown", function (e) {
    startY = e.clientY; dragged = false;
    try { tab.setPointerCapture(e.pointerId); } catch (err) {}
  });
  tab.addEventListener("pointermove", function (e) {
    var dy = e.clientY - startY;
    if (dy > 28) { dragged = true; showBar(); }
    else if (dy < -28) { dragged = true; collapseBar(); }
  });
  tab.addEventListener("pointerup", function () {
    if (dragged) suppressClick = true;
  });
  tab.addEventListener("click", function () {
    if (suppressClick) { suppressClick = false; return; }
    if (document.body.classList.contains("bar-shown")) collapseBar();
    else showBar();
  });
})();
// Dragging the bar itself upward slides it away (buttons are
// excluded, so taps still work). Touch scrolling keeps working
// because the row never captures the pointer.
(function () {
  var row = el("topbar-row");
  var startY = 0;
  row.addEventListener("pointerdown", function (e) {
    if (e.target && e.target.closest && e.target.closest("button")) return;
    startY = e.clientY;
  });
  row.addEventListener("pointermove", function (e) {
    if (!startY) return;
    if (e.clientY - startY < -28) { collapseBar(); startY = 0; }
  });
  row.addEventListener("pointerup", function () { startY = 0; });
})();
// A click or tap anywhere outside the Settings panel (and its
// grab-bar, which toggles it) slides the panel away.
document.addEventListener("click", function (e) {
  if (!trayOpen) return;
  var t = e.target;
  var inside = false, onGrab = false;
  try {
    inside = !!(t && t.closest && t.closest("#tray"));
    onGrab = !!(t && t.closest && t.closest("#grab-bar"));
  } catch (err) {}
  if (!inside && !onGrab) closeTray();
});

function init() {
  // The controls below live inside init, so the top-level public
  // object cannot name them; attach them here instead (init always
  // runs after that object exists, and function declarations hoist).
  window.MnemonicDrill.toggleSound = toggleSound;
  window.MnemonicDrill.toggleMusic = toggleMusic;
  window.MnemonicDrill.toggleFullscreen = toggleFullscreen;
  window.MnemonicDrill.handleKey = handleKey;
  window.MnemonicDrill.applyTheme = applyTheme;
  window.MnemonicDrill.themeId = themeId;
  window.MnemonicDrill.applyFontPrefs = applyFontPrefs;
  window.MnemonicDrill.fontPrefs = fontPrefs;
  window.MnemonicDrill.setSoundtrack = setSoundtrack;
  window.MnemonicDrill.musicPlaying = function () { return MUS.playing; };
  window.MnemonicDrill.musicSource = function () { return MUS.source; };
  window.MnemonicDrill.fitBoard = fitBoard;
  window.MnemonicDrill.collapseBar = collapseBar;
  window.MnemonicDrill.showBar = showBar;
  window.MnemonicDrill.dockBar = dockBar;
  el("bar-collapse-btn").addEventListener("click", collapseBar);
  el("settings-btn").addEventListener("click", toggleTray);
  el("bar-dock-btn").addEventListener("click", dockBar);
  if (window.addEventListener) {
    var refitBoard = function () { if (currentView === "board") fitBoard(); };
    window.addEventListener("resize", refitBoard);
    window.addEventListener("orientationchange", refitBoard);
  }
  el("mode").addEventListener("change", function (e) { setMode(e.target.value); });
  el("weak-btn").addEventListener("click", function () {
    S.weakOnly = !S.weakOnly;
    el("weak-btn").setAttribute("aria-pressed", S.weakOnly ? "true" : "false");
    el("weak-btn").textContent = S.weakOnly ? "Weak only: on" : "Weak only";
    save(); updateStats(); newQuestion();
  });
  function syncSoundBtn() {
    el("sound-btn").setAttribute("aria-pressed", S.soundOn ? "true" : "false");
    el("sound-btn").textContent = S.soundOn ? "\uD83D\uDD0A" : "\uD83D\uDD07";
  }
  function toggleSound() { S.soundOn = !S.soundOn; syncSoundBtn(); save(); }
  el("sound-btn").addEventListener("click", toggleSound);

  // --- Fullscreen icon button (right of Sound) ---
  function syncFullscreenBtn() {
    el("fullscreen-btn").setAttribute("aria-pressed",
      document.fullscreenElement ? "true" : "false");
  }
  function toggleFullscreen() {
    try {
      if (document.fullscreenElement) {
        if (document.exitFullscreen) document.exitFullscreen();
      } else if (document.documentElement && document.documentElement.requestFullscreen) {
        document.documentElement.requestFullscreen();
      }
    } catch (err) {}
    syncFullscreenBtn();
  }
  document.addEventListener("fullscreenchange", syncFullscreenBtn);
  el("fullscreen-btn").addEventListener("click", toggleFullscreen);

  // --- Soundtracks, synthesized in the browser (WebAudio) ---
  // Short, original step loops, one per mood, kept quiet under the
  // peg sounds. The music button (left of Sound) plays or stops the
  // selected soundtrack; URL and file playback use the audio element.
  var MUS = { ctx: null, master: null, timer: null, step: 0, drone: null,
    source: "smooth", playing: false };
  function midiFreq(m) { return 440 * Math.pow(2, (m - 69) / 12); }
  function musicCtx() {
    if (!MUS.ctx) {
      var AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return null;
      MUS.ctx = new AC();
      MUS.master = MUS.ctx.createGain();
      MUS.master.gain.value = 0.8;
      MUS.master.connect(MUS.ctx.destination);
    }
    if (MUS.ctx.state === "suspended") MUS.ctx.resume();
    return MUS.ctx;
  }
  function musicNote(midi, dur, type, vol) {
    var ctx = MUS.ctx; if (!ctx) return;
    var osc = ctx.createOscillator(), g = ctx.createGain();
    osc.type = type; osc.frequency.value = midiFreq(midi);
    var t = ctx.currentTime;
    g.gain.setValueAtTime(0, t);
    g.gain.linearRampToValueAtTime(vol, t + 0.02);
    g.gain.exponentialRampToValueAtTime(0.001, t + dur);
    osc.connect(g); g.connect(MUS.master);
    osc.start(t); osc.stop(t + dur + 0.05);
  }
  var MUSIC_STEPS = {
    smooth: { ms: 500, len: 8, play: function (s) {
      var chords = [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 67]];
      if (s % 2 === 0) chords[Math.floor(s / 2) % 4].forEach(function (m) { musicNote(m, 1.8, "sine", 0.05); });
    } },
    intense: { ms: 170, len: 8, play: function (s) {
      var bass = [45, 0, 45, 0, 48, 0, 45, 0];
      if (bass[s]) musicNote(bass[s], 0.16, "square", 0.05);
      if (s % 4 === 0) musicNote(69, 0.12, "square", 0.03);
    } },
    arcade: { ms: 180, len: 16, play: function (s) {
      var mel = [72, 76, 79, 76, 69, 72, 76, 72, 65, 69, 72, 69, 67, 71, 74, 71];
      var bass = [48, 45, 41, 43];
      musicNote(mel[s], 0.16, "square", 0.045);
      if (s % 4 === 0) musicNote(bass[Math.floor(s / 4)], 0.5, "triangle", 0.05);
    } },
    suspense: { ms: 600, len: 8, play: function (s) {
      if (s === 0) { musicNote(70, 0.5, "sine", 0.04); musicNote(71, 0.5, "sine", 0.04); }
    } },
    classical: { ms: 300, len: 24, play: function (s) {
      var chords = [[60, 64, 67], [59, 62, 65], [57, 60, 64], [59, 62, 64],
                    [53, 57, 60], [60, 64, 67], [53, 57, 60], [59, 62, 65]];
      var chord = chords[Math.floor(s / 3) % 8];
      musicNote(chord[s % 3], 0.28, "triangle", 0.06);
    } }
  };
  function musicTick() {
    var track = MUSIC_STEPS[MUS.source];
    if (!track) return;
    track.play(MUS.step % track.len);
    MUS.step++;
  }
  function syncMusicBtn() {
    el("music-btn").setAttribute("aria-pressed", MUS.playing ? "true" : "false");
    el("music-btn").textContent = MUS.playing ? "\uD83C\uDFB6" : "\uD83C\uDFB5";
  }
  function syncMoodButtons() {
    var btns = document.querySelectorAll("[data-soundtrack]");
    for (var i = 0; i < btns.length; i++)
      btns[i].setAttribute("aria-pressed",
        btns[i].getAttribute("data-soundtrack") === MUS.source ? "true" : "false");
  }
  function stopMusicPlayback(updateBtn) {
    if (MUS.timer) { clearInterval(MUS.timer); MUS.timer = null; }
    if (MUS.drone) { try { MUS.drone.stop(); } catch (e) {} MUS.drone = null; }
    var audio = el("music-audio");
    if (audio && audio.pause) { try { audio.pause(); } catch (e) {} }
    MUS.playing = false;
    if (updateBtn !== false) syncMusicBtn();
  }
  function startSynth() {
    var ctx = musicCtx(); if (!ctx) return;
    stopMusicPlayback(false);
    MUS.step = 0;
    if (MUS.source === "suspense") {
      var osc = ctx.createOscillator(), g = ctx.createGain();
      osc.type = "sine"; osc.frequency.value = midiFreq(33);
      g.gain.value = 0.05;
      osc.connect(g); g.connect(MUS.master);
      osc.start(); MUS.drone = osc;
    }
    var track = MUSIC_STEPS[MUS.source];
    if (track) MUS.timer = setInterval(musicTick, track.ms);
    MUS.playing = true; syncMusicBtn();
  }
  function saveMusicPrefs() {
    try {
      localStorage.setItem("mnemonic-drill-music", JSON.stringify(
        { source: MUS.source, url: el("music-url").value || "" }));
    } catch (e) {}
  }
  function loadMusicPrefs() {
    try {
      var d = JSON.parse(localStorage.getItem("mnemonic-drill-music") || "null");
      if (!d) return;
      if (MUSIC_STEPS[d.source] || d.source === "url" || d.source === "file") MUS.source = d.source;
      if (d.url) { el("music-url").value = d.url; el("music-audio").src = d.url; }
    } catch (e) {}
    syncMoodButtons();
  }
  function setSoundtrack(id) {
    if (!MUSIC_STEPS[id]) return;
    MUS.source = id; saveMusicPrefs(); syncMoodButtons();
    if (MUS.playing) startSynth();
  }
  function toggleMusic() {
    if (MUS.playing) { stopMusicPlayback(true); return; }
    if (MUS.source === "url" || MUS.source === "file") {
      var audio = el("music-audio");
      if (audio && audio.src) {
        try { audio.play(); } catch (e) {}
        MUS.playing = true; syncMusicBtn();
      }
    } else {
      startSynth();
    }
  }
  el("music-btn").addEventListener("click", toggleMusic);
  (function () {
    var btns = document.querySelectorAll("[data-soundtrack]");
    for (var i = 0; i < btns.length; i++)
      btns[i].addEventListener("click", (function (b) {
        return function () { setSoundtrack(b.getAttribute("data-soundtrack")); };
      })(btns[i]));
  })();
  el("music-url-btn").addEventListener("click", function () {
    var url = el("music-url").value;
    if (!url) return;
    var audio = el("music-audio");
    stopMusicPlayback(false);
    audio.src = url;
    MUS.source = "url"; saveMusicPrefs(); syncMoodButtons();
    try { audio.play(); } catch (e) {}
    MUS.playing = true; syncMusicBtn();
  });
  el("music-file").addEventListener("change", function (e) {
    var file = e.target.files && e.target.files[0];
    if (!file) return;
    var audio = el("music-audio");
    stopMusicPlayback(false);
    try { audio.src = URL.createObjectURL(file); } catch (err) { return; }
    MUS.source = "file"; saveMusicPrefs(); syncMoodButtons();
    try { audio.play(); } catch (e) {}
    MUS.playing = true; syncMusicBtn();
  });
  el("music-audio").addEventListener("error", function () {
    MUS.playing = false; syncMusicBtn();
  });

  // --- Themes: built-in palettes plus imported JSON themes ---
  // A theme sets the CSS variables the whole app reads, so the dock,
  // tray, games, and background all follow it.
  var BUILTIN_THEMES = { console: true, light: true };
  var THEMES = {
    console: { name: "Console", colors: {
      "--bg": "#04070d", "--card": "#0a1626", "--text": "#d7f6ff",
      "--muted": "#7fb3c8", "--accent": "#35e0ff", "--accent-soft": "#0b2a3a",
      "--good": "#4ade80", "--good-soft": "#0d2f1d", "--bad": "#ff6b6b",
      "--bad-soft": "#3a1010", "--border": "#1e4a5f", "--amber": "#ffb454" } },
    light: { name: "Light", colors: {
      "--bg": "#eef4f8", "--card": "#ffffff", "--text": "#1f2937",
      "--muted": "#5a6c7d", "--accent": "#0e7490", "--accent-soft": "#e0f2f7",
      "--good": "#15803d", "--good-soft": "#dcfce7", "--bad": "#dc2626",
      "--bad-soft": "#fee2e2", "--border": "#cbd5e1", "--amber": "#b45309" } }
  };
  var activeThemeId = "console";
  function themeId() { return activeThemeId; }
  function customThemes() {
    try {
      var raw = localStorage.getItem("mnemonic-drill-themes");
      return raw ? JSON.parse(raw) : {};
    } catch (e) { return {}; }
  }
  function saveCustomThemes(map) {
    try { localStorage.setItem("mnemonic-drill-themes", JSON.stringify(map)); } catch (e) {}
  }
  function loadCustomThemes() {
    var map = customThemes();
    Object.keys(map).forEach(function (id) {
      if (!THEMES[id]) {
        THEMES[id] = map[id];
        var opt = document.createElement("option");
        opt.value = id; opt.textContent = map[id].name;
        el("theme-select").appendChild(opt);
      }
    });
  }
  function applyTheme(id) {
    var t = THEMES[id];
    if (!t) return;
    activeThemeId = id;
    var root = document.documentElement;
    if (root && root.style) {
      Object.keys(t.colors).forEach(function (k) { root.style.setProperty(k, t.colors[k]); });
    }
    try { localStorage.setItem("mnemonic-drill-theme", id); } catch (e) {}
    el("theme-select").value = id;
    el("theme-delete-btn").disabled = !!BUILTIN_THEMES[id];
  }
  el("theme-select").addEventListener("change", function (e) { applyTheme(e.target.value); });
  el("theme-import-btn").addEventListener("click", function () { el("theme-file").click(); });
  el("theme-file").addEventListener("change", function (e) {
    var file = e.target.files && e.target.files[0];
    if (!file) return;
    var reader = new FileReader();
    reader.onload = function () {
      try {
        var d = JSON.parse(reader.result);
        if (d.format !== "mnemonic-drill-theme" || d.version !== 1
            || typeof d.id !== "string" || !/^[a-z0-9][a-z0-9_-]*$/.test(d.id)
            || typeof d.name !== "string" || !d.colors || typeof d.colors !== "object")
          throw new Error("bad theme");
        var base = THEMES.console.colors, colors = {};
        Object.keys(base).forEach(function (k) { colors[k] = d.colors[k] || base[k]; });
        var map = customThemes();
        map[d.id] = { name: d.name, colors: colors };
        saveCustomThemes(map);
        if (!THEMES[d.id]) {
          var opt = document.createElement("option");
          opt.value = d.id; opt.textContent = d.name;
          el("theme-select").appendChild(opt);
        }
        THEMES[d.id] = map[d.id];
        applyTheme(d.id);
        el("theme-note").textContent = "Imported theme: " + d.name + ".";
      } catch (err) {
        el("theme-note").textContent = "That file is not a valid drill theme.";
      }
    };
    reader.readAsText(file);
  });
  el("theme-export-btn").addEventListener("click", function () {
    var t = THEMES[activeThemeId];
    if (!t) return;
    var data = { format: "mnemonic-drill-theme", version: 1, id: activeThemeId,
      name: t.name, colors: t.colors };
    try {
      var blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "mnemonic-drill-theme-" + activeThemeId + ".json";
      document.body.appendChild(a); a.click(); document.body.removeChild(a);
      el("theme-note").textContent = "Exported theme: " + t.name + ".";
    } catch (err) {
      el("theme-note").textContent = "Export is not available in this browser.";
    }
  });
  el("theme-delete-btn").addEventListener("click", function () {
    if (BUILTIN_THEMES[activeThemeId]) return;
    var map = customThemes();
    delete map[activeThemeId];
    saveCustomThemes(map);
    delete THEMES[activeThemeId];
    var sel = el("theme-select");
    if (sel.options) {
      for (var i = 0; i < sel.options.length; i++)
        if (sel.options[i].value === activeThemeId) { sel.remove(i); break; }
    }
    applyTheme("console");
    el("theme-note").textContent = "Theme deleted; back to Console.";
  });

  // --- Font type and size percentages ---
  var FONT_STACKS = {
    "default": "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif",
    "mono": "Consolas, 'Courier New', monospace",
    "serif": "Georgia, 'Times New Roman', serif",
    "verdana": "Verdana, Geneva, sans-serif"
  };
  var FONT_PREFS = { type: "default", size: 100, menu: 100 };
  function fontPrefs() { return FONT_PREFS; }
  function applyFontPrefs(type, size, menu) {
    if (FONT_STACKS[type]) FONT_PREFS.type = type;
    FONT_PREFS.size = Math.max(80, Math.min(130, parseInt(size, 10) || 100));
    FONT_PREFS.menu = Math.max(80, Math.min(130, parseInt(menu, 10) || 100));
    var root = document.documentElement;
    if (root && root.style) {
      root.style.setProperty("--font-stack", FONT_STACKS[FONT_PREFS.type]);
      root.style.setProperty("--font-scale", String(FONT_PREFS.size / 100));
      root.style.setProperty("--menu-scale", String(FONT_PREFS.menu / 100));
    }
    el("font-type").value = FONT_PREFS.type;
    el("font-size").value = String(FONT_PREFS.size);
    el("menu-size").value = String(FONT_PREFS.menu);
    el("font-size-val").textContent = FONT_PREFS.size + "%";
    el("menu-size-val").textContent = FONT_PREFS.menu + "%";
    try { localStorage.setItem("mnemonic-drill-font", JSON.stringify(FONT_PREFS)); } catch (e) {}
  }
  function loadFontPrefs() {
    try {
      var d = JSON.parse(localStorage.getItem("mnemonic-drill-font") || "null");
      if (d) applyFontPrefs(d.type, d.size, d.menu);
    } catch (e) {}
  }
  el("font-type").addEventListener("change", function (e) {
    applyFontPrefs(e.target.value, FONT_PREFS.size, FONT_PREFS.menu);
  });
  el("font-size").addEventListener("input", function (e) {
    applyFontPrefs(FONT_PREFS.type, e.target.value, FONT_PREFS.menu);
  });
  el("menu-size").addEventListener("input", function (e) {
    applyFontPrefs(FONT_PREFS.type, FONT_PREFS.size, e.target.value);
  });

  // --- Main-menu Settings tabs: General, Font, Theme, Music ---
  function showTrayTab(name) {
    var tabs = document.querySelectorAll(".tray-tab");
    for (var i = 0; i < tabs.length; i++)
      tabs[i].setAttribute("aria-selected",
        tabs[i].getAttribute("data-tab") === name ? "true" : "false");
    ["general", "font", "theme", "music", "stats"].forEach(function (n) {
      el("tray-tab-" + n).hidden = (n !== name);
    });
    if (name === "stats") renderStats();
  }
  (function () {
    var tabs = document.querySelectorAll(".tray-tab");
    for (var i = 0; i < tabs.length; i++)
      tabs[i].addEventListener("click", (function (t) {
        return function () { showTrayTab(t.getAttribute("data-tab")); };
      })(tabs[i]));
  })();
  el("next-btn").addEventListener("click", nextQuestion);
  el("recall-form").addEventListener("submit", function (e) {
    e.preventDefault();
    gradeRecall();
  });
  el("study-card").addEventListener("click", function (e) {
    if (e.target.closest && e.target.closest("button")) return;
    S.studyFlipped = !S.studyFlipped;
    showStudy();
  });
  el("study-next-btn").addEventListener("click", nextStudy);
  el("stats-reset-btn").addEventListener("click", resetStats);
  window.MnemonicDrill.showTrayTab = showTrayTab;
  el("reset-btn").addEventListener("click", function () {
    if (!window.confirm("Reset all progress? Scores and mastered pegs will be cleared.")) return;
    try { localStorage.removeItem(packKey()); } catch (e) {}
    S.score = 0; S.streak = 0; S.best = 0; S.correct = 0; S.answered = 0;
    pegs().forEach(function (p) { S.perPeg[p[0]] = { streak: 0, mastered: false }; });
    updateStats();
    if (S.mode === "study") nextStudy(); else newQuestion();
  });
  // Keyboard: drill answers keep their keys; everywhere else, single
  // keys switch views and controls. Typing in a field is never
  // hijacked, except Escape, which backs out of layers.
  function handleKey(key, targetTag) {
    if ((targetTag === "INPUT" || targetTag === "TEXTAREA" || targetTag === "SELECT")
        && key !== "Escape") return;
    if (key === "Escape") {
      if (trayOpen) { closeTray(); return; }
      if (!el("games-drop").hidden) {
        el("games-drop").hidden = true;
        el("games-btn").setAttribute("aria-expanded", "false");
        return;
      }
      if (currentView !== "menu") showView("menu");
      return;
    }
    if (currentView === "drill") {
      if (S.mode === "study" || S.mode === "recall") {
        if ((key === " " || key === "Enter") && S.mode === "study") {
          S.studyFlipped = !S.studyFlipped; showStudy();
        }
        if (key !== "t" && key !== "T" && key !== "s" && key !== "S"
            && key !== "u" && key !== "U" && key !== "f" && key !== "F") return;
      } else {
        var c = S.current;
        if (c && !c.answered && ["1", "2", "3", "4"].indexOf(key) >= 0) {
          var i = parseInt(key, 10) - 1;
          if (c.choices[i] !== undefined) { answer(c.choices[i]); return; }
        } else if (c && c.answered && (key === " " || key === "Enter")) {
          nextQuestion(); return;
        }
        if (["1", "2", "3", "4"].indexOf(key) >= 0) return;
      }
    }
    if (key === "t" || key === "T") { toggleTray(); return; }
    if (key === "s" || key === "S") { toggleSound(); return; }
    if (key === "u" || key === "U") { toggleMusic(); return; }
    if (key === "f" || key === "F") { toggleFullscreen(); return; }
    if (key === "n" || key === "N") {
      if (currentView === "drill") { if (!el("next-btn").hidden) nextQuestion(); }
      else if (currentView === "board") startBoard();
      else if (currentView === "cards") startCards();
      else if (currentView === "numbers") startNumbers();
      return;
    }
    var games = { "0": "menu", "1": "drill", "2": "board", "3": "cards", "4": "numbers", "5": "reference" };
    if (games[key]) {
      var g = games[key];
      if (g === "menu") showView("menu");
      else if (g === "drill") { showView("drill"); if (S.mode === "study") nextStudy(); else newQuestion(); }
      else if (g === "board") { showView("board"); startBoard(); }
      else if (g === "cards") { showView("cards"); startCards(); }
      else if (g === "numbers") { showView("numbers"); startNumbers(); }
      else if (g === "reference") { showView("reference"); renderReference(); }
    }
  }
  document.addEventListener("keydown", function (e) {
    var tag = e.target && e.target.tagName;
    if (currentView === "drill" && (e.key === " " || e.key === "Enter")
        && tag !== "INPUT" && tag !== "TEXTAREA" && tag !== "SELECT") e.preventDefault();
    handleKey(e.key, tag);
  });
  el("pack").addEventListener("change", function (e) {
    var found = null;
    S.packList.forEach(function (p) { if (p.id === e.target.value) found = p; });
    if (found && found.id !== S.pack.id) setPack(found);
  });
  el("pack-import-btn").addEventListener("click", function () { el("pack-file").click(); });
  el("pack-file").addEventListener("change", function (e) {
    var file = e.target.files && e.target.files[0];
    if (!file) return;
    var reader = new FileReader();
    reader.onload = function () {
      try {
        importPackData(JSON.parse(reader.result)).catch(function (err) {
          window.alert("Could not import this pack: " + err.message);
        });
      } catch (err) {
        window.alert("Could not import this pack: file is not valid JSON.");
      }
      e.target.value = "";
    };
    reader.readAsText(file);
  });
  el("pack-export-btn").addEventListener("click", function () {
    try {
      var blob = new Blob([JSON.stringify(exportPackJSON(S.pack), null, 2)],
        { type: "application/json" });
      if (typeof URL === "undefined" || !URL.createObjectURL) return;
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = S.pack.id + ".json";
      a.click();
    } catch (err) { /* download unavailable: pack stays in the app */ }
  });
  el("pack-delete-btn").addEventListener("click", function () {
    if (S.pack.id === "builtin") {
      window.alert("The built-in pack can't be deleted.");
      return;
    }
    if (!window.confirm("Delete the pack \"" + S.pack.name + "\" and its pictures and sounds? This can't be undone."))
      return;
    deletePackById(S.pack.id).catch(function () {});
  });
  // Packs load first: the active pack decides the first question.
  packStore.open().then(function () { return packStore.all(); }).then(function (stored) {
    stored.forEach(function (d) {
      if (!S.packList.some(function (p) { return p.id === d.id; }))
        S.packList.push(d);
    });
    var activeId = null;
    try { activeId = localStorage.getItem(STORE_KEY + ":active-pack"); } catch (e) {}
    var target = BUILTIN_PACK;
    S.packList.forEach(function (p) { if (p.id === activeId) target = p; });
    el("mode").value = S.mode;
    el("weak-btn").setAttribute("aria-pressed", S.weakOnly ? "true" : "false");
    el("weak-btn").textContent = S.weakOnly ? "Weak only: on" : "Weak only";
    syncSoundBtn();
    loadFontPrefs();
    loadCustomThemes();
    var savedTheme = null;
    try { savedTheme = localStorage.getItem("mnemonic-drill-theme"); } catch (e) {}
    applyTheme(THEMES[savedTheme] ? savedTheme : "console");
    loadMusicPrefs();
    syncMusicBtn();
    syncFullscreenBtn();
    setPack(target);
    setMode(S.mode);
    showView("menu");
  }).catch(function () {
    // Storage failed (e.g. a local file on a phone): the game still
    // starts with the built-in pack instead of stalling on a blank menu.
    loadFontPrefs();
    loadCustomThemes();
    applyTheme("console");
    loadMusicPrefs();
    syncMusicBtn();
    syncFullscreenBtn();
    setPack(BUILTIN_PACK);
    setMode(S.mode);
    showView("menu");
  });
}
window.MnemonicDrill = {
  S: S, PEGS: PEGS, IMAGES: IMAGES, SOUNDS: SOUNDS,
  newQuestion: newQuestion, answer: answer, gradeRecall: gradeRecall,
  nextStudy: nextStudy, setMode: setMode, pool: pool,
  masteredCount: masteredCount, updateStats: updateStats,
  setPack: setPack, validatePackData: validatePackData,
  importPackData: importPackData, deletePackById: deletePackById,
  packStore: packStore, BUILTIN_PACK: BUILTIN_PACK,
  showView: showView, toggleTray: toggleTray,
  resetCurrentGame: resetCurrentGame,
  trayOpen: function () { return trayOpen; },
  view: function () { return currentView; },
  boardCells: boardCells, genNumber: genNumber,
  digitsOf: digitsOf, weightedPick: weightedPick,
  startBoard: startBoard, startCards: startCards, startNumbers: startNumbers,
  shapeCells: shapeCells, hollowCells: hollowCells, syncBoardSizeInputs: syncBoardSizeInputs,
  STATS: STATS, renderStats: renderStats, resetStats: resetStats,
  boardAttempt: boardAttempt, flipCard: flipCard, gradeNumbers: gradeNumbers,
  renderReference: renderReference,
  B: B, C: C, N: N, R: R
};
if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", init);
} else {
  init();
}
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
