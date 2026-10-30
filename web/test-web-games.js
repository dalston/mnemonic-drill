// Node harness for the web app's new games. Stubs a minimal DOM, evals the
// built HTML's script, and exercises the pure helpers plus game state.
// Run: node web/test-web-games.js
const fs = require("fs");
const path = require("path");

function makeEl(id) {
  const el = {
    id: id || "", hidden: false, innerHTML: "", textContent: "",
    value: "", checked: false, style: {}, children: [],
    classList: { _s: new Set(),
      add(c) { this._s.add(c); }, remove(c) { this._s.delete(c); },
      toggle(c, f) { if (f) this._s.add(c); else this._s.delete(c); },
      contains(c) { return this._s.has(c); } },
    setAttribute(k, v) { this["_" + k] = v; },
    getAttribute(k) { return this["_" + k]; },
    addEventListener() {}, removeEventListener() {},
    appendChild(ch) { this.children.push(ch); return ch; },
    querySelector() { return makeEl("q"); },
    querySelectorAll() { return []; },
    closest() { return null; },
    focus() {}, click() {},
  };
  return el;
}
const byId = new Map();
function getEl(id) {
  if (!byId.has(id)) byId.set(id, makeEl(id));
  return byId.get(id);
}
global.document = {
  readyState: "complete",
  getElementById: getEl,
  createElement: (tag) => makeEl(tag),
  querySelectorAll: () => [],
  addEventListener() {},
  body: makeEl("body"),
};
const store = {};
global.localStorage = {
  getItem: (k) => (k in store ? store[k] : null),
  setItem: (k, v) => { store[k] = v; },
  removeItem: (k) => { delete store[k]; },
};
global.window = { indexedDB: undefined, confirm: () => true, alert: () => {} };
global.Audio = class { constructor() {} play() {} };

const html = fs.readFileSync(path.join(__dirname, "mnemonic-drill.html"), "utf8");
const script = html.slice(html.indexOf("<script>") + 8, html.lastIndexOf("</script>"));
eval(script);

let failures = 0;
function check(name, cond, extra) {
  if (cond) console.log("ok: " + name);
  else { failures++; console.log("FAIL: " + name + (extra !== undefined ? " (" + extra + ")" : "")); }
}
function eq(a, b) { return JSON.stringify(a) === JSON.stringify(b); }

(async () => {
  await new Promise((r) => setTimeout(r, 100)); // packStore async init
  const M = window.MnemonicDrill;

  // Pure helpers
  check("rect 5x4 = 20 cells", M.boardCells("rectangle", 5, 4).length === 20);
  check("rect labels A1..D5 (1-based columns)",
    M.boardCells("rectangle", 5, 4)[0].label === "A1" &&
    M.boardCells("rectangle", 5, 4)[5].label === "B1" &&
    M.boardCells("rectangle", 5, 4)[19].label === "D5");
  check("triangle 4 rows = 10 cells", M.boardCells("triangle", 5, 4).length === 10);
  check("circle 5x5 = 21 cells", M.boardCells("circle", 5, 5).length === 21);
  check("cells cap at 25 (peg 0 never placed)", M.boardCells("rectangle", 8, 8).length === 25);
  check("genNumber keeps separators", M.genNumber("###-###-####", () => 0.5) === "555-555-5555");
  check("genNumber all zeros", M.genNumber("#####", () => 0) === "00000");
  check("digitsOf strips separators", eq(M.digitsOf("555-1234"), ["5", "5", "5", "1", "2", "3", "4"]));
  const wlist = [{ ok: 0, fail: 9 }, { ok: 9, fail: 0 }];
  check("weightedPick favors trouble (rnd 0)", M.weightedPick(wlist, () => 0) === wlist[0]);
  check("weightedPick can pick comfortable (rnd .99)", M.weightedPick(wlist, () => 0.99) === wlist[1]);

  // Board game
  getEl("board-shape").value = "rectangle";
  getEl("board-w").value = "5";
  getEl("board-h").value = "4";
  getEl("board-mode").value = "place";
  getEl("board-prompt").value = "number";
  M.startBoard();
  check("board starts with 20 pegs", M.B.cells.length === 20 && M.B.pegs.length === 20);
  check("board starts at peg 1 (Bear), never peg 0",
    M.B.pegs[0][0] === 1 && M.B.pegs[0][2] === "Bear");
  check("board pegs in number order from 1",
    M.B.pegs.every((p, i) => p[0] === i + 1));
  check("fox (5) is the 5th square of a 5-wide board", M.B.pegs[4][2] === "Fox");
  check("fox (5) square is labeled A5",
    M.B.cells[4].label === "A5");
  const firstLayout = M.B.pegs.map((p) => p[0]).join(",");
  M.startBoard();
  check("same board settings give the same layout",
    M.B.pegs.map((p) => p[0]).join(",") === firstLayout);
  const savedOrder = M.S.pack.pegs.slice();
  M.S.pack.pegs.reverse();
  M.startBoard();
  check("board stays in number order even from a shuffled pack",
    M.B.pegs.every((p, i) => p[0] === i + 1));
  M.S.pack.pegs = savedOrder;
  M.startBoard();
  check("board prompt is a board peg",
    M.B.current !== null && M.B.pegs.some((p) => p[0] === M.B.current[0]));
  const correctIdx = M.B.pegs.findIndex((p) => p[0] === M.B.current[0]);
  const wrongIdx = (correctIdx + 1) % M.B.pegs.length;
  M.boardAttempt(wrongIdx);
  check("wrong board attempt scores nothing", M.B.placed === 0);
  M.boardAttempt(correctIdx);
  check("correct board attempt places peg", M.B.placed === 1 && M.B.remaining.length === 19);
  check("correct board attempt names the placed peg",
    getEl("board-feedback").innerHTML.includes("Placed:"));
  getEl("board-w").value = "8";
  getEl("board-h").value = "8";
  M.startBoard();
  check("8x8 board trims to at most 25 pegs",
    M.B.cells.length <= 25 && M.B.w * M.B.h <= 25);
  getEl("board-w").value = "";
  getEl("board-h").value = "";

  // Cards game
  getEl("cards-rows").value = "2";
  getEl("cards-cols").value = "2";
  M.startCards();
  check("cards 2x2 = 4 cards, 2 pairs", M.C.deck.length === 4);
  const pair = {};
  let a = -1, b = -1;
  M.C.deck.forEach((card, i) => {
    if (pair[card.peg[0]] === undefined) pair[card.peg[0]] = i;
    else { a = pair[card.peg[0]]; b = i; }
  });
  check("pair cards show different attributes",
    M.C.deck[a].attr !== M.C.deck[b].attr,
    M.C.deck[a].attr + " vs " + M.C.deck[b].attr);
  M.flipCard(a);
  M.flipCard(b);
  check("matching pair stays up", M.C.matches === 1 && M.C.deck[a].matched && M.C.deck[b].matched);

  // Numbers game
  getEl("num-format").value = "###-##";
  getEl("num-max").value = "5";
  getEl("num-need").value = "3";
  getEl("num-above").checked = true;
  getEl("num-below").checked = true;
  M.startNumbers();
  check("numbers starts with 1 number", M.N.list.length === 1);
  check("number matches format", /^\d{3}-\d{2}$/.test(M.N.list[0].text));
  check("list chips do not reveal the number",
    getEl("num-list").children.every((ch) => !ch.textContent.includes(M.N.list[0].text)));
  check("number list hidden until asked", getEl("num-list-numbers").hidden === true);
  M.N.phase = "test";
  M.gradeNumbers(); // stub DOM yields no inputs; exercises the success path
  check("success grows the list", M.N.list.length === 2);

  // Old drill still initializes
  check("drill question exists", M.S.current !== null && M.S.current.peg !== undefined);

  // Menu bar, Back button, Settings tray
  M.showView("board");
  check("back button shows inside a game", getEl("back-btn").hidden === false);
  check("view name follows the game", getEl("view-name").textContent === "Peg Board");
  check("board tray section shows in board view",
    getEl("tray-board").hidden === false && getEl("tray-app").hidden === true);
  check("tray starts closed", M.trayOpen() === false);
  M.toggleTray();
  check("grab-bar toggles the tray open",
    M.trayOpen() === true && getEl("tray-wrap").classList.contains("open"));
  M.toggleTray();
  check("grab-bar toggles the tray closed",
    M.trayOpen() === false && !getEl("tray-wrap").classList.contains("open"));
  M.showView("menu");
  check("back button hides on the main menu", getEl("back-btn").hidden === true);
  check("app tray section shows on the main menu",
    getEl("tray-app").hidden === false && getEl("tray-board").hidden === true);
  check("switching views closes the tray", M.trayOpen() === false);

  // Flipped memory cards stay white so dark words stay readable
  check("flipped cards get a white background rule",
    html.indexOf(".mem-card.face-up { background: #ffffff; color: #1f2937; }") !== -1);

  // Peg Reference (last Games menu item)
  M.showView("reference");
  check("reference view shows, back button shows",
    getEl("view-reference").hidden === false && getEl("back-btn").hidden === false);
  check("reference tray section shows",
    getEl("tray-reference").hidden === false && getEl("tray-app").hidden === true);
  M.renderReference();
  check("reference shows all 26 peg cards",
    getEl("ref-grid").innerHTML.split("ref-card").length - 1 === 26);
  check("reference starts at Apple (0) and includes Fox (5)",
    getEl("ref-grid").innerHTML.indexOf('data-peg="0"') !== -1 &&
    getEl("ref-grid").innerHTML.indexOf("Fox") !== -1);
  const dropStart = html.indexOf('id="games-drop"');
  const dropRef = html.indexOf('data-game="reference"', dropStart);
  const dropSection = html.slice(dropStart, html.indexOf("</div>", dropRef));
  check("reference is the last Games menu item",
    dropSection.split("data-game=").length - 1 === 6 &&
    dropSection.trim().endsWith('data-game="reference">Peg Reference</button>'));
  M.R.zoom = 1.5;
  M.renderReference();
  check("reference zoom changes card size and label",
    getEl("ref-grid").style.gridTemplateColumns === "repeat(auto-fill, minmax(180px, 1fr))" &&
    getEl("ref-zoom-val").textContent === "150%");

  // Classic drill result overlays the question area
  check("drill feedback sits inside the question wrapper, above Next",
    html.indexOf('id="qa-wrap"') !== -1 &&
    html.indexOf('id="qa-wrap"') < html.indexOf('id="feedback"') &&
    html.indexOf('id="feedback"') < html.indexOf('id="next-btn"'));
  check("drill feedback is positioned as an overlay",
    html.indexOf("#feedback {") !== -1 &&
    html.indexOf("position: absolute") !== -1 &&
    html.indexOf("#feedback[hidden] { display: none; }") !== -1);

  // No duplicate element ids in the built file (pack/sound controls moved once)
  ["id=\"pack\"", "id=\"sound-btn\"", "id=\"pack-file\"", "id=\"board-grid\"", "id=\"cards-grid\"", "id=\"num-stage\"",
   "id=\"music-btn\"", "id=\"fullscreen-btn\"", "id=\"font-type\"", "id=\"font-size\"", "id=\"menu-size\"",
   "id=\"theme-select\"", "id=\"theme-file\"", "id=\"music-url\"", "id=\"music-file\"", "id=\"music-audio\"",
   "id=\"tray-tab-general\"", "id=\"tray-tab-font\"", "id=\"tray-tab-theme\"", "id=\"tray-tab-music\""].forEach((id) => {
    const n = html.split(id).length - 1;
    check("exactly one " + id, n === 1, "found " + n);
  });

  // Drill improvements: spatial prompts, overlay tray, dock bar,
  // icon buttons, tabs, themes, fonts, keyboard
  // 1. Spatial prompts only ever ask for pegs that have a square.
  let boardBad = 0;
  ["rectangle", "triangle", "reverse", "circle"].forEach((shape) => {
    for (let w = 1; w <= 8; w++) {
      for (let h = 1; h <= 8; h++) {
        getEl("board-shape").value = shape;
        getEl("board-w").value = String(w);
        getEl("board-h").value = String(h);
        M.startBoard();
        const ok = M.B.pegs.length === M.B.cells.length &&
          M.B.pegs.every((p, i) => p[0] === i + 1) &&
          M.B.remaining.every((p) => M.B.pegs.some((q) => q[0] === p[0])) &&
          (M.B.current === null || M.B.pegs.some((q) => q[0] === M.B.current[0]));
        if (!ok) boardBad++;
      }
    }
  });
  check("every shape/size prompts only placeable pegs (1..cells)",
    boardBad === 0, boardBad + " bad boards");
  getEl("board-shape").value = "rectangle";
  getEl("board-w").value = "";
  getEl("board-h").value = "";

  // 2. Overlay tray, dock bar, tileable background, stable Next button
  check("settings tray overlays instead of pushing content",
    html.indexOf(".tray-wrap {\n    position: absolute; top: calc(100% + 6px);") !== -1);
  check("menu bar is a centered dock, not full width",
    html.indexOf("width: 94%; margin: 12px auto 0;") !== -1);
  check("tileable background covers the whole space and stays fixed",
    html.indexOf("background-attachment: fixed;") !== -1 &&
    html.indexOf("radial-gradient(circle, rgba(53,224,255,.08) 1px") !== -1);
  check("Next button reserves its space so answering never shifts layout",
    html.indexOf("#next-btn[hidden] { display: block; visibility: hidden; }") !== -1);
  check("views and overlays fade fast, not jarringly",
    html.indexOf("@keyframes fadeIn") !== -1 &&
    html.indexOf('main > div[id^="view-"] { animation: fadeIn .18s ease-out; }') !== -1);
  check("prompt images scale to the display",
    html.indexOf("width: min(280px, 78vw)") !== -1);

  // 3. Icon buttons in the right order: music, sound, fullscreen
  const musicIdx = html.indexOf('id="music-btn"');
  const soundIdx = html.indexOf('id="sound-btn"');
  const fullIdx = html.indexOf('id="fullscreen-btn"');
  check("music, sound, fullscreen are icon buttons in that order",
    musicIdx !== -1 && soundIdx !== -1 && fullIdx !== -1 &&
    musicIdx < soundIdx && soundIdx < fullIdx);
  check("sound button is an icon, not text",
    soundIdx !== -1 &&
    html.slice(soundIdx, soundIdx + 200).indexOf("&#128266;") !== -1);

  // 4. Main Settings tabs and controls
  ["data-tab=\"general\"", "data-tab=\"font\"", "data-tab=\"theme\"", "data-tab=\"music\"",
   "id=\"font-type\"", "id=\"font-size\"", "id=\"menu-size\"",
   "id=\"theme-select\"", "id=\"theme-file\"",
   "id=\"music-url\"", "id=\"music-file\"", "id=\"music-audio\"",
   "id=\"tray-tab-general\"", "id=\"tray-tab-font\"", "id=\"tray-tab-theme\"", "id=\"tray-tab-music\""].forEach((frag) => {
    check("present: " + frag, html.indexOf(frag) !== -1);
  });
  check("number memorizer already defaults to phone format",
    html.indexOf('id="num-format" value="###-###-####"') !== -1);

  // 5. Themes
  check("theme starts on Console", M.themeId() === "console");
  M.applyTheme("light");
  check("applying Light switches the active theme",
    M.themeId() === "light" && store["mnemonic-drill-theme"] === "light");
  check("built-in themes cannot be deleted",
    getEl("theme-delete-btn").disabled === true);
  M.applyTheme("nope");
  check("unknown theme is ignored", M.themeId() === "light");
  M.applyTheme("console");
  check("back to Console", M.themeId() === "console");

  // 6. Font preferences
  M.applyFontPrefs("mono", 120, 90);
  check("font prefs apply and label",
    M.fontPrefs().type === "mono" && M.fontPrefs().size === 120 && M.fontPrefs().menu === 90 &&
    getEl("font-size-val").textContent === "120%" &&
    getEl("menu-size-val").textContent === "90%");
  M.applyFontPrefs("mono", 200, 10);
  check("font sizes clamp to 80-130",
    M.fontPrefs().size === 130 && M.fontPrefs().menu === 80);
  M.applyFontPrefs("default", 100, 100);

  // 7. Soundtracks
  M.setSoundtrack("arcade");
  check("soundtrack selection sticks",
    M.musicSource() === "arcade" &&
    JSON.parse(store["mnemonic-drill-music"]).source === "arcade");
  M.setSoundtrack("nope");
  check("unknown soundtrack is ignored", M.musicSource() === "arcade");
  M.setSoundtrack("smooth");
  check("music toggle is safe with no audio context",
    (() => { try { M.toggleMusic(); return M.musicPlaying() === false; } catch (e) { return false; } })());

  // 8. Keyboard
  getEl("cards-rows").value = "2";
  getEl("cards-cols").value = "2";
  M.handleKey("3", null);
  check("key 3 opens Cards", M.view() === "cards");
  getEl("games-drop").hidden = true;
  M.handleKey("Escape", null);
  check("Escape backs out to the menu", M.view() === "menu");
  M.handleKey("1", null);
  check("key 1 opens the drill", M.view() === "drill");
  const soundBefore = M.S.soundOn;
  M.handleKey("s", null);
  check("key s toggles sound", M.S.soundOn !== soundBefore);
  M.handleKey("s", null);
  check("key s toggles sound back", M.S.soundOn === soundBefore);
  M.handleKey("0", null);
  check("key 0 returns to the menu", M.view() === "menu");
  M.handleKey("t", null);
  check("key t toggles the tray open", M.trayOpen() === true);
  M.handleKey("t", null);
  check("key t toggles the tray closed", M.trayOpen() === false);
  check("typing in a field is never hijacked",
    (() => { M.showView("menu"); M.handleKey("3", "INPUT"); return M.view() === "menu"; })());
  check("menu lists the keyboard shortcuts",
    html.indexOf("Keyboard: 0 menu") !== -1);

  // Peg Board keeps its size: captions overlay, prompt area reserved,
  // board breaks out wider on wide displays
  check("board pictures and captions are overlaid, never in flow",
    html.indexOf(".board-cell img { position: absolute; inset: 0;") !== -1 &&
    html.indexOf(".board-cell .coord {\n    position: absolute;") !== -1);
  check("board captions truncate instead of growing the cell",
    html.indexOf("text-overflow: ellipsis;") !== -1);
  check("placed board cells carry the full caption as a title",
    html.indexOf('<span class="coord" title="') !== -1);
  check("prompt area keeps its height across prompt types",
    html.indexOf("#board-prompt-wrap { min-height: 236px;") !== -1);
  check("board breaks out wider on wide displays",
    html.indexOf("#view-board { width: min(94vw, 920px);") !== -1);
  check("main column grows modestly on wide displays",
    html.indexOf("@media (min-width: 1000px)") !== -1 &&
    html.indexOf("main { max-width: 680px; }") !== -1);

  // Reset Drill button: middle of the menu bar, only during games
  check("exactly one Reset Drill button (distinct from the tray Reset progress button)",
    html.split('id="game-reset-btn"').length - 1 === 1 &&
    html.split('id="reset-btn"').length - 1 === 1);
  check("Reset Drill sits in the middle of the menu bar",
    html.indexOf('id="view-name"') < html.indexOf('id="game-reset-btn"') &&
    html.indexOf('id="game-reset-btn"') < html.indexOf('id="games-btn"') &&
    html.split('class="topbar-spacer"').length - 1 === 2);
  M.showView("menu");
  check("Reset Drill hides on the main menu", getEl("game-reset-btn").hidden === true);
  M.showView("reference");
  check("Reset Drill hides on Peg Reference (not a game)", getEl("game-reset-btn").hidden === true);
  M.showView("drill");
  check("Reset Drill shows during a game", getEl("game-reset-btn").hidden === false);
  M.showView("menu");
  M.resetCurrentGame();
  check("reset outside a game is a safe no-op", M.view() === "menu");

  // Drill reset: session counters zero, best streak and mastery kept
  M.showView("drill");
  M.setMode("num-pic");
  M.S.score = 4; M.S.streak = 3; M.S.correct = 4; M.S.answered = 5; M.S.best = 7;
  M.S.perPeg[1].mastered = true;
  M.resetCurrentGame();
  check("drill reset zeroes the session counters",
    M.S.score === 0 && M.S.streak === 0 && M.S.correct === 0 && M.S.answered === 0);
  check("drill reset deals a fresh question",
    M.S.current !== null && M.S.current.answered === false);
  check("drill reset keeps best streak and mastery",
    M.S.best === 7 && M.S.perPeg[1].mastered === true);
  M.S.perPeg[1].mastered = false;
  M.setMode("study");
  M.S.score = 2;
  M.resetCurrentGame();
  check("study reset zeroes counters and shows a study peg",
    M.S.score === 0 && M.S.studyPeg !== null && M.S.studyFlipped === false);
  M.setMode("num-pic");

  // Board reset: placements cleared, board settings kept
  getEl("board-shape").value = "rectangle";
  getEl("board-w").value = "5";
  getEl("board-h").value = "4";
  getEl("board-mode").value = "place";
  getEl("board-prompt").value = "number";
  M.showView("board");
  M.startBoard();
  const bIdx = M.B.pegs.findIndex((p) => p[0] === M.B.current[0]);
  M.boardAttempt(bIdx);
  check("board setup places one peg", M.B.placed === 1);
  M.resetCurrentGame();
  check("board reset clears placements but keeps the board settings",
    M.B.placed === 0 && M.B.remaining.length === 20 && M.B.w === 5 && M.B.h === 4);

  // Cards reset: matches cleared, fresh face-down deck
  getEl("cards-rows").value = "2";
  getEl("cards-cols").value = "2";
  M.showView("cards");
  M.startCards();
  const cp = {};
  let ca = -1, cb = -1;
  M.C.deck.forEach((card, i) => {
    if (cp[card.peg[0]] === undefined) cp[card.peg[0]] = i;
    else { ca = cp[card.peg[0]]; cb = i; }
  });
  M.flipCard(ca);
  M.flipCard(cb);
  M.resetCurrentGame();
  check("cards reset clears matches and deals a fresh face-down deck",
    M.C.matches === 0 && M.C.moves === 0 &&
    M.C.deck.length === 4 && M.C.deck.every((c) => !c.up && !c.matched));

  // Numbers reset: list restarts, format kept
  getEl("num-format").value = "###-##";
  getEl("num-max").value = "5";
  getEl("num-need").value = "3";
  getEl("num-above").checked = true;
  getEl("num-below").checked = true;
  M.showView("numbers");
  M.startNumbers();
  M.N.phase = "test";
  M.gradeNumbers();
  check("numbers setup grows the list", M.N.list.length === 2);
  M.resetCurrentGame();
  check("numbers reset restarts the list with the same format",
    M.N.list.length === 1 && M.N.format === "###-##");

  // Game names: Peg Drill, Peg Board, Cards, Numbers
  check("Games menu uses the four game names",
    html.indexOf('data-game="drill">Peg Drill</button>') !== -1 &&
    html.indexOf('data-game="board">Peg Board</button>') !== -1 &&
    html.indexOf('data-game="cards">Cards</button>') !== -1 &&
    html.indexOf('data-game="numbers">Numbers</button>') !== -1);
  M.showView("cards");
  check("Cards view name follows the new name", getEl("view-name").textContent === "Cards");
  M.showView("numbers");
  check("Numbers view name follows the new name", getEl("view-name").textContent === "Numbers");

  // Peg Board: prompt becomes an Again! button on completion
  getEl("board-shape").value = "rectangle";
  getEl("board-w").value = "2";
  getEl("board-h").value = "2";
  getEl("board-mode").value = "place";
  getEl("board-prompt").value = "number";
  M.showView("board");
  M.startBoard();
  const bc0 = M.STATS.boardsCompleted, pl0 = M.STATS.placements;
  while (M.B.current) {
    const bi = M.B.pegs.findIndex((p) => p[0] === M.B.current[0]);
    M.boardAttempt(bi);
  }
  check("completed board prompt becomes an Again! button",
    getEl("board-prompt-wrap").innerHTML.indexOf("Again!") !== -1 &&
    getEl("board-prompt-wrap").innerHTML.indexOf("board-again-btn") !== -1);
  check("board completion counts once",
    M.STATS.boardsCompleted === bc0 + 1 && M.STATS.placements === pl0 + 4);

  // Peg Count sizing for Triangle, Triangle (reverse), Circle
  [["triangle", 10, 10], ["triangle", 12, 10], ["reverse", 10, 10], ["reverse", 12, 10],
   ["circle", 20, 12], ["circle", 25, 21], ["circle", 5, 4], ["circle", 9, 9]].forEach((t) => {
    getEl("board-shape").value = t[0];
    getEl("board-count").value = String(t[1]);
    M.startBoard();
    const rows = {};
    M.B.cells.forEach((c) => { rows[c.r] = (rows[c.r] || 0) + 1; });
    const rs = Object.keys(rows).map((k) => rows[k]);
    const maxRow = Math.max.apply(null, rs);
    let shapeOk = M.B.cells.length === t[2] &&
      getEl("board-count").value === String(t[2]) &&
      M.B.pegs.length === M.B.cells.length &&
      M.B.pegs.every((p, i) => p[0] === i + 1);
    if (t[0] === "triangle") shapeOk = shapeOk && rows[0] === 1 && rs[rs.length - 1] === maxRow;
    if (t[0] === "reverse") shapeOk = shapeOk && rows[0] === maxRow && rs[rs.length - 1] === 1;
    check("peg count " + t[0] + " want " + t[1] + " gives " + t[2], shapeOk,
      M.B.cells.length + " cells");
  });
  getEl("board-shape").value = "triangle";
  M.syncBoardSizeInputs();
  check("triangle hides Width/Height and shows Peg Count",
    getEl("board-w-label").hidden === true && getEl("board-h-label").hidden === true &&
    getEl("board-count-label").hidden === false);
  getEl("board-shape").value = "rectangle";
  M.syncBoardSizeInputs();
  check("rectangle shows Width/Height and hides Peg Count",
    getEl("board-w-label").hidden === false && getEl("board-h-label").hidden === false &&
    getEl("board-count-label").hidden === true);

  // Cards completion counters
  getEl("cards-rows").value = "2";
  getEl("cards-cols").value = "2";
  M.showView("cards");
  M.startCards();
  const pf0 = M.STATS.pairsFound, cc0 = M.STATS.cardsCompleted;
  const byPeg = {};
  M.C.deck.forEach((card, i) => {
    (byPeg[card.peg[0]] = byPeg[card.peg[0]] || []).push(i);
  });
  Object.keys(byPeg).forEach((k) => { M.flipCard(byPeg[k][0]); M.flipCard(byPeg[k][1]); });
  check("cards completion counts a game and its pairs",
    M.STATS.cardsCompleted === cc0 + 1 && M.STATS.pairsFound === pf0 + 2);

  // Numbers best tracks the longest list (grew to 2 in earlier tests)
  check("numbers best tracks the longest list", M.STATS.numbersBest === 2);

  // Stats tab in Settings
  check("Stats tab exists in the Settings tabs",
    html.indexOf('data-tab="stats">Stats</button>') !== -1 &&
    html.indexOf('id="tray-tab-stats"') !== -1);
  check("Reset Stats sits top-right of the Stats tab",
    html.indexOf('id="tray-tab-stats"') < html.indexOf('class="stats-title"') &&
    html.indexOf('class="stats-title"') < html.indexOf('id="stats-reset-btn"'));
  M.renderStats();
  check("stats render covers all four games",
    getEl("stats-body").innerHTML.indexOf("Peg Drill") !== -1 &&
    getEl("stats-body").innerHTML.indexOf("Peg Board") !== -1 &&
    getEl("stats-body").innerHTML.indexOf("Cards") !== -1 &&
    getEl("stats-body").innerHTML.indexOf("Numbers") !== -1);
  check("stats render shows mastery as a strip",
    getEl("stats-body").innerHTML.indexOf("stat-peg") !== -1);
  M.showTrayTab("stats");
  check("Stats tab shows and hides the other tabs",
    getEl("tray-tab-stats").hidden === false && getEl("tray-tab-general").hidden === true);
  M.showTrayTab("general");
  check("back to General hides Stats",
    getEl("tray-tab-stats").hidden === true && getEl("tray-tab-general").hidden === false);

  // Reset Stats zeroes everything (last: it wipes the counters above)
  M.setMode("num-pic");
  M.S.score = 5; M.S.best = 9;
  M.S.perPeg[2].mastered = true;
  M.resetStats();
  check("Reset Stats zeroes stats, scores, and mastery",
    M.STATS.boardsCompleted === 0 && M.STATS.placements === 0 &&
    M.STATS.cardsCompleted === 0 && M.STATS.pairsFound === 0 && M.STATS.numbersBest === 0 &&
    M.S.score === 0 && M.S.best === 0 && M.S.perPeg[2].mastered === false);

  // Hollow Peg Board shapes: clockwise from the left
  getEl("board-shape").value = "hrect";
  getEl("board-w").value = "5";
  getEl("board-count").value = "14";
  getEl("board-mode").value = "place";
  getEl("board-prompt").value = "number";
  M.showView("board");
  M.startBoard();
  check("hollow rectangle 5 wide picks the height its pegs can fill",
    M.B.w === 5 && M.B.h === 4 && M.B.cells.length === 14 && M.B.pegs.length === 14 &&
    M.B.cells[0].r === 1 && M.B.cells[0].c === 0 &&
    M.B.cells[4].r === 0 && M.B.cells[4].c === 3 &&
    M.B.cells[5].r === 0 && M.B.cells[5].c === 4 &&
    M.B.cells[13].r === 2 && M.B.cells[13].c === 0);
  check("hollow rectangle reports its chosen height",
    getEl("board-note").textContent === "Hollow rectangle 5 wide × 4 high holds 14 pegs.");
  getEl("board-count").value = "25";
  getEl("board-w").value = "8";
  M.startBoard();
  check("hollow rectangle height caps at the peg ceiling",
    M.B.w === 8 && M.B.h === 6 && M.B.cells.length === 24);
  getEl("board-count").value = "5";
  M.startBoard();
  check("a width that alone needs more stations falls back to height 1",
    M.B.w === 8 && M.B.h === 1 && M.B.cells.length === 8);
  getEl("board-shape").value = "htriangle";
  getEl("board-count").value = "12";
  M.startBoard();
  check("hollow triangle runs clockwise from the left",
    M.B.cells.length === 12 &&
    M.B.cells[0].r === 2 && M.B.cells[0].c === 0 &&
    M.B.cells[2].r === 0 && M.B.cells[2].c === 0 &&
    M.B.cells[3].r === 1 && M.B.cells[3].c === 1 &&
    M.B.cells[11].r === 3 && M.B.cells[11].c === 0);
  getEl("board-shape").value = "hcircle";
  getEl("board-count").value = "12";
  M.startBoard();
  check("hollow circle starts on the left and runs clockwise",
    M.B.cells.length === 12 &&
    M.B.cells[0].r === 2 && M.B.cells[0].c === 0);
  getEl("board-shape").value = "hoval";
  getEl("board-count").value = "12";
  M.startBoard();
  check("hollow oval prefers a square-like landscape and starts on the left",
    M.B.w === 6 && M.B.h === 4 && M.B.cells.length === 12 &&
    M.B.cells[0].r === 1 && M.B.cells[0].c === 0);
  // Peg Count is a hard ceiling: never more stations than pegs
  [["triangle", 13, 10], ["circle", 13, 12], ["hcircle", 13, 12]].forEach((t) => {
    getEl("board-shape").value = t[0];
    getEl("board-count").value = String(t[1]);
    M.startBoard();
    check("peg count ceiling " + t[0] + " want " + t[1] + " gives " + t[2],
      M.B.cells.length === t[2] && getEl("board-count").value === String(t[2]) &&
      M.B.cells.length <= t[1]);
  });
  getEl("board-shape").value = "triangle";
  getEl("board-count").value = "13";
  M.startBoard();
  check("ceiling note names the largest shape within the count",
    getEl("board-note").textContent === "Largest Triangle within 13 pegs holds 10 pegs.");
  getEl("board-shape").value = "hrect";
  M.syncBoardSizeInputs();
  check("hollow rectangle keeps Width, hides Height, shows Peg Count",
    getEl("board-w-label").hidden === false && getEl("board-h-label").hidden === true &&
    getEl("board-count-label").hidden === false);
  getEl("board-shape").value = "hoval";
  M.syncBoardSizeInputs();
  check("hollow oval uses Peg Count",
    getEl("board-w-label").hidden === true && getEl("board-h-label").hidden === true &&
    getEl("board-count-label").hidden === false);
  // A hollow board plays through to Again! like any other board
  getEl("board-shape").value = "hoval";
  getEl("board-count").value = "12";
  M.startBoard();
  const hbc0 = M.STATS.boardsCompleted;
  while (M.B.current) {
    const bi = M.B.pegs.findIndex((p) => p[0] === M.B.current[0]);
    M.boardAttempt(bi);
  }
  check("hollow board completes to Again!",
    getEl("board-prompt-wrap").innerHTML.indexOf("Again!") !== -1 &&
    M.STATS.boardsCompleted === hbc0 + 1);
  // Hollow boards: blank squares, glowing start, first peg is 1
  getEl("board-shape").value = "hrect";
  getEl("board-w").value = "5";
  getEl("board-count").value = "14";
  getEl("board-mode").value = "place";
  getEl("board-prompt").value = "number";
  M.startBoard();
  const hkids = getEl("board-grid").children;
  const hlatest = hkids.slice(hkids.length - M.B.w * M.B.h);
  const hboard = hlatest.filter((ch) => ch["_data-cell"] !== undefined);
  const hfirst = hboard.find((ch) => ch["_data-cell"] === "0");
  check("hollow squares are blank",
    hboard.length === 14 && hboard.every((ch) => ch.innerHTML === ""));
  check("hollow first square glows, and only the first",
    hfirst && hfirst.className.indexOf("start") !== -1 &&
    hboard.filter((ch) => ch.className.indexOf("start") !== -1).length === 1);
  check("hollow first peg is 1, never 0", M.B.pegs[0][0] === 1);
  M.B.current = M.B.pegs[0];
  M.boardAttempt(0);
  const hkids2 = getEl("board-grid").children;
  const hlatest2 = hkids2.slice(hkids2.length - M.B.w * M.B.h);
  const hfirst2 = hlatest2.find((ch) => ch["_data-cell"] === "0");
  check("hollow placed caption has no coordinate label",
    hfirst2 && hfirst2.innerHTML.indexOf(">#1 Bear<") !== -1);

  // Menu bar stays on one line on every screen
  const tri = html.indexOf(".topbar-row");
  check("menu bar row never wraps",
    html.slice(tri, tri + 300).indexOf("flex-wrap: nowrap") !== -1);
  const bri = html.indexOf(".brand {");
  check("brand shrinks with an ellipsis instead of pushing buttons",
    html.slice(bri, bri + 500).indexOf("min-width: 0") !== -1);
  check("Reset Drill becomes an icon on phones",
    html.indexOf("game-reset-btn::after") !== -1);

  // Peg Board fits the screen: portrait phone, 360x667
  global.window.innerWidth = 360;
  global.window.innerHeight = 667;
  getEl("view-board").clientWidth = 338;
  getEl("topbar").offsetHeight = 70;
  getEl("board-prompt-wrap").offsetHeight = 190;
  getEl("board-note").offsetHeight = 20;
  getEl("board-shape").value = "rectangle";
  getEl("board-w").value = "5";
  getEl("board-h").value = "4";
  getEl("board-mode").value = "place";
  getEl("board-prompt").value = "number";
  M.startBoard();
  check("board fits the phone width on a 5x4 board",
    getEl("board-grid").style.width === "274px" &&
    getEl("board-grid").style.height === "219px");
  M.B.w = 5; M.B.h = 7;
  M.B.cells = new Array(20).fill(0).map((_, i) => ({ r: 0, c: i }));
  M.fitBoard();
  check("a tall board is capped by the height left, not the width",
    getEl("board-grid").style.width === "242px" &&
    getEl("board-grid").style.height === "338px");
  M.collapseBar();
  check("sliding the bar away frees room for a bigger board",
    getEl("board-grid").style.width === "272px" &&
    getEl("board-grid").style.height === "380px");
  check("collapse leaves only the pull tab state",
    global.document.body.classList.contains("bar-freed") &&
    !global.document.body.classList.contains("bar-shown") &&
    getEl("bar-dock-btn").hidden === false &&
    getEl("bar-tab").hidden === false);
  M.showBar();
  check("pulling the tab shows the bar again",
    global.document.body.classList.contains("bar-shown") &&
    getEl("board-grid").style.width === "242px");
  M.dockBar();
  check("docking restores the normal bar",
    !global.document.body.classList.contains("bar-freed") &&
    !global.document.body.classList.contains("bar-shown") &&
    getEl("bar-dock-btn").hidden === true &&
    getEl("bar-tab").hidden === true);

  console.log(failures === 0 ? "ALL CHECKS PASSED" : failures + " FAILURES");
  process.exit(failures === 0 ? 0 : 1);
})().catch((e) => { console.error("HARNESS ERROR", e); process.exit(2); });
