# Mnemonic Drill

A drill game for a 0-25 mnemonic peg system, built on the Method of Loci
(Magnetic Memory Method). Each number maps to a letter, a picture noun,
and an action. Drill the pegs until recall is reflexive, then use them to
encode anything: verses, schedules, names, lists.

The game is one self-contained HTML file. No server, no network, no
account. Once downloaded, it works offline. Progress is saved in the
browser on the device that opens it (localStorage per pack; imported
packs live in IndexedDB).

This repo holds the web version only. The earlier desktop (Qt) version
was dropped.

## Play

Open `web/mnemonic-drill.html` in any modern browser.

- Desktop: open the file directly, or download it from the repo and open it.
- Android: download the file, then open it in Chrome or Brave.
  - Chrome does not offer "Add to Home screen" for local files. Bookmark
    the file (menu, then the star) or reopen it from Downloads.
  - If buttons do not respond at all, check the downloaded file size
    first: a truncated download is the usual cause. The current file is
    about 1.50 MB.

## Install

See [INSTALL.md](INSTALL.md) for Android, Linux (openSUSE Tumbleweed),
Windows, iOS, and Chromebook. Linux and Windows installer scripts are
included: `install.sh` and `Install.ps1`.

## Interface

A dock-like command bar sits centered at the top of the page: a Back
button (inside a game), a Games menu, and icon buttons for soundtrack,
sound, and fullscreen. Below the bar, a grab-bar opens the Settings
tray: press it, or drag it down, to drop the tray over the content
below; drag it up (or press again) to close it. The tray shows settings
for the game on screen; on the main menu it holds app-wide settings in
tabs: General (peg pack selection and management), Font (font type and
text and menu size percentages), Theme (built-in themes plus imported
theme files), and Music (built-in synthesized soundtracks, or an audio
stream URL or local file). The look is a dark console in the style of
the computer interfaces in Ender's Game, with a second built-in Light
theme. The Games menu's last item opens Peg Reference. Keyboard: 0
menu, 1-5 games, T settings, S sound, U music, F fullscreen, N new or
next, Esc back; in the drill, 1-4 answer and Space or Enter moves on.

## Games

- **Classic drill.** Six modes: Number to Picture, Picture to Number,
  Letter to Picture, Number to Action, typed recall, and study cards.
  Mastery is 3 correct in a row; weak items get extra focus. After
  answering, the result overlays the question area, covering the other
  options, with Next below it; Next's space is reserved, so answering
  never shifts the layout.
- **Peg Board.** Place pegs 1 to 25 on a grid in number order, left to
  right, then top to bottom. Peg 0 is never placed: the board trains
  counting real objects, starting at 1. Squares are labeled with
  1-based columns (A1, B1, ...) so the first square holds the first
  object. Prompts only ever ask for pegs that have a square on the
  current board. Cells keep their size when a peg is placed: the picture
  and caption overlay inside the square, so the board never shifts, and
  the prompt area keeps its height across prompt types. On wide displays
  the board widens up to 920px while the other games stay compact.
  Two modes: Place (pictures shown) and Hide (squares show "?"
  until matched).
- **Memory Cards.** Concentration. Each pair is two different attributes
  of the same peg, for example an Umbrella picture matching 20, or King
  matching Kicking. Flipped cards have a white background, so the words
  stay readable against the dark theme.
- **Number Memorizer.** Enter a number format (for example
  `###-###-####`), study it with a peg picture above each digit, then
  type it back from memory with a peg picture under each digit you type.
- **Peg Reference.** Every peg in the active pack, in number order, in
  the memory-card style. Tap a card to highlight it; tap again to clear
  it. More than one card can stay highlighted. Zoom from Settings.

A sound toggle and a peg-pack picker sit in the header on every screen.

## The 0-25 pegs

| # | Letter | Picture | Action |
|---|--------|---------|--------|
| 0 | A | Apple | Asking |
| 1 | B | Bear | Biting |
| 2 | C | Cat | Climbing |
| 3 | D | Dragon | Diving |
| 4 | E | Elephant | Examining |
| 5 | F | Fox | Flying |
| 6 | G | Gorilla | Grabbing |
| 7 | H | Hammer | Hitting |
| 8 | I | Igloo | Igniting |
| 9 | J | Jester | Juggling |
| 10 | K | King | Kicking |
| 11 | L | Lion | Leaping |
| 12 | M | Monkey | Marching |
| 13 | N | Ninja | Nailing |
| 14 | O | Owl | Observing |
| 15 | P | Pirate | Pushing |
| 16 | Q | Queen | Questioning |
| 17 | R | Robot | Running |
| 18 | S | Sword | Slicing |
| 19 | T | Tiger | Throwing |
| 20 | U | Umbrella | Unfolding |
| 21 | V | Viking | Vaulting |
| 22 | W | Wizard | Weaving |
| 23 | X | Xylophone | eXploding |
| 24 | Y | Yak | Yelling |
| 25 | Z | Zebra | Zooming |

This is a personal peg list, not Anthony Metivier's published list. The
pictures in the built-in pack show each peg's action.

## Peg packs

The built-in pack is the Refined set (mature illustrations, WebP
pictures, MP3 sounds). The `packs/` folder holds importable packs:

- `refined-pack.json`: the Refined set, as a pack file.
- `cartoon-pack.json`: the earlier cartoon set.

Import a pack in the app with the pack picker (Import Pack). A pack is
one JSON file: an id, a name, 26 pegs (number, letter, noun, action),
and pictures and sounds as data URIs. Packs are sorted by peg number on
import, so board layouts stay consistent.

## Rebuild the HTML file

The playable file is generated from the web assets:

```sh
python3 web/build_web.py
```

This embeds `assets/images-web/` (WebP) and `assets/sounds-web/` (MP3)
into `web/mnemonic-drill.html`. If the web asset folders are absent, the
builder falls back to `assets/images/` (PNG) and `assets/sounds/` (WAV),
which are not shipped in this repo.

To regenerate the web assets from source art (PNG pictures, WAV sounds):

```sh
python3 tools/make_web_assets.py [source-images-dir] [output-dir]
```

See the script header for details. The shipped WebP/MP3 files are the
build inputs; the source art is not included.

## Test

```sh
node web/test-web-games.js
```

A Node harness that stubs a minimal DOM, loads the built file's script,
and checks the board, cards, and number games plus the shared helpers.

## License

MIT. See `LICENSE`.
