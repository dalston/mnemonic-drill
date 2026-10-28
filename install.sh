#!/bin/sh
# Install (or update) Mnemonic Drill on Linux.
#
# Clones or updates the repo in $MNEMONIC_DRILL_DIR (default
# $HOME/mnemonic-drill) and installs a "Mnemonic Drill" launcher in
# ~/.local/share/applications, so the game shows up in the app menu
# and opens in the default browser. Needs git and xdg-open.
# Run again later to update.
set -eu

REPO_URL="https://github.com/dalston/mnemonic-drill.git"
DEST="${MNEMONIC_DRILL_DIR:-$HOME/mnemonic-drill}"
APPS_DIR="$HOME/.local/share/applications"
DESKTOP_FILE="$APPS_DIR/mnemonic-drill.desktop"

if ! command -v git >/dev/null 2>&1; then
    echo "error: git is not installed (openSUSE: sudo zypper install git)" >&2
    exit 1
fi

if [ -d "$DEST/.git" ]; then
    echo "Updating $DEST ..."
    git -C "$DEST" pull --ff-only
elif [ -e "$DEST" ]; then
    echo "error: $DEST exists but is not a git checkout; move it aside first" >&2
    exit 1
else
    echo "Cloning into $DEST ..."
    git clone "$REPO_URL" "$DEST"
fi

if ! command -v xdg-open >/dev/null 2>&1; then
    echo "warning: xdg-open not found; the launcher will need xdg-utils to open the game" >&2
fi

mkdir -p "$APPS_DIR"
{
    printf '%s\n' '[Desktop Entry]'
    printf '%s\n' 'Type=Application'
    printf '%s\n' 'Name=Mnemonic Drill'
    printf '%s\n' 'Comment=Drill the 0-25 mnemonic peg system'
    printf 'Exec=xdg-open "%s"\n' "$DEST/web/mnemonic-drill.html"
    printf '%s\n' 'Icon=text-html'
    printf '%s\n' 'Terminal=false'
    printf '%s\n' 'Categories=Education;Game;'
} > "$DESKTOP_FILE"

if command -v desktop-file-validate >/dev/null 2>&1; then
    desktop-file-validate "$DESKTOP_FILE" || true
fi

echo "Installed: $DEST/web/mnemonic-drill.html"
echo "Launcher: $DESKTOP_FILE"
echo "Launch it from the app menu (Mnemonic Drill), or run:"
echo "  xdg-open \"$DEST/web/mnemonic-drill.html\""
