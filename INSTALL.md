# Install

Mnemonic Drill is one self-contained HTML file: `web/mnemonic-drill.html`.
There is nothing to compile and no server to run. "Install" means getting
that file onto the device and opening it in a browser. Once downloaded,
it works offline.

This repo is private, so downloads and clones need you signed in to
GitHub on that device (or git configured with your GitHub credentials).

The current file is about 1.45 MB (1,455,508 bytes). If buttons do not
respond at all after opening it, check the file size first: a truncated
download is the usual cause. Delete old copies before re-downloading,
so you do not keep opening a stale or partial file.

## Android

No app install is needed, and no script can install it on a stock phone.

1. In Chrome or Brave, sign in to GitHub and open this repo.
2. Open `web/mnemonic-drill.html` and download it (or download the raw
   file).
3. Open the downloaded file in Chrome or Brave.
4. Bookmark it (menu, then the star) so you can find it again.

Notes:

- Chrome does not offer "Add to Home screen" for local files, so there
  is no home-screen icon from this route. A bookmark is the closest
  equivalent.
- Progress is saved in the browser on the phone, per pack.

Keep it updated (optional, needs Termux):

```sh
git clone https://github.com/dalston/mnemonic-drill.git
```

Then re-run `git pull` in that folder when the game changes, and open
the fresh `web/mnemonic-drill.html`.

## Linux (openSUSE Tumbleweed)

Quick route, no installer:

1. Clone the repo, or download `web/mnemonic-drill.html` from GitHub
   while signed in.
2. Open the file in Firefox or Chrome.

```sh
git clone https://github.com/dalston/mnemonic-drill.git
xdg-open mnemonic-drill/web/mnemonic-drill.html
```

If git is missing: `sudo zypper install git`.

Launcher route (installs a menu entry):

```sh
git clone https://github.com/dalston/mnemonic-drill.git
cd mnemonic-drill
./install.sh
```

`install.sh` clones or updates the repo in `~/mnemonic-drill` (or
`$MNEMONIC_DRILL_DIR` if set) and installs a `Mnemonic Drill` launcher
in `~/.local/share/applications`, so the game shows up in the app menu
and opens in the default browser. It needs `git` and `xdg-open`. To
update later, just run `./install.sh` again.

## Windows

Quick route, no installer:

1. Sign in to GitHub and download `web/mnemonic-drill.html` from this
   repo.
2. Double-click the downloaded file. It opens in Edge or your default
   browser.

Git route (keeps it updated):

1. Install Git for Windows (or GitHub Desktop).
2. Clone the repo, then open `web/mnemonic-drill.html` in Edge or
   Chrome. Re-run `git pull` for updates.

Shortcut route (installs a Start Menu shortcut):

```powershell
powershell -ExecutionPolicy Bypass -File Install.ps1
```

Run from a clone of this repo. `Install.ps1` clones or updates the repo
in `$HOME\mnemonic-drill` (needs git) and creates a `Mnemonic Drill`
shortcut in the Start Menu that opens the game in the default browser.
If git is not installed, it stops and tells you; use the quick route
above instead.

## iOS (iPhone / iPad)

No app install is possible for a local file, and no script runs on a
stock iPhone or iPad.

1. In Safari, sign in to GitHub and open this repo.
2. Open `web/mnemonic-drill.html` and download it, saving it to Files.
3. In Files, open the downloaded file. It opens in Safari.
4. Bookmark it in Safari to find it again.

Notes:

- "Add to Home Screen" is not offered for local files, so there is no
  home-screen icon from this route.
- Progress saving on iOS Safari with a local file is not verified. If
  progress does not stick between visits, that is the first thing to
  report.

## Chromebook (ChromeOS)

1. In Chrome, sign in to GitHub and download `web/mnemonic-drill.html`
   from this repo.
2. Open the downloaded file in Chrome.
3. Bookmark it (Ctrl+D) to find it again.

Optional Linux route: if Linux (Crostini) is enabled on the Chromebook,
the Linux instructions above work inside the Linux container, including
`./install.sh` for a launcher.

## Updating

- Cloned copy: `git pull` in the repo folder (or re-run `install.sh` /
  `Install.ps1`).
- Downloaded copy: download `web/mnemonic-drill.html` again and replace
  the old file. Check the size after downloading (about 1.45 MB).

## Troubleshooting

- Buttons do nothing: the file probably did not finish downloading, or
  you are opening an old copy. Check the size, delete old copies, and
  download again.
- GitHub asks you to sign in: the repo is private. Sign in with the
  account that owns it.
- `git clone` asks for credentials: use a GitHub personal access token
  as the password, or connect with the GitHub CLI (`gh auth login`).
