# Install (or update) Mnemonic Drill on Windows.
#
# Clones or updates the repo in $HOME\mnemonic-drill and creates a
# "Mnemonic Drill" shortcut in the Start Menu that opens the game in
# the default browser. Needs git (Git for Windows or GitHub Desktop).
# Run again later to update.
#
# If PowerShell blocks the script, run it as:
#   powershell -ExecutionPolicy Bypass -File Install.ps1
$ErrorActionPreference = 'Stop'

$RepoUrl = 'https://github.com/dalston/mnemonic-drill.git'
$Dest = Join-Path $HOME 'mnemonic-drill'

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    throw 'git is not installed. Install Git for Windows (or GitHub Desktop), then run this script again. Or use the quick route in INSTALL.md: download web/mnemonic-drill.html from GitHub and double-click it.'
}

if (Test-Path (Join-Path $Dest '.git')) {
    Write-Host "Updating $Dest ..."
    git -C $Dest pull --ff-only
}
elseif (Test-Path $Dest) {
    throw "$Dest exists but is not a git checkout. Move it aside first, then run this script again."
}
else {
    Write-Host "Cloning into $Dest ..."
    git clone $RepoUrl $Dest
}

$Programs = Join-Path ([Environment]::GetFolderPath('StartMenu')) 'Programs'
$ShortcutPath = Join-Path $Programs 'Mnemonic Drill.lnk'
$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut($ShortcutPath)
$Shortcut.TargetPath = Join-Path $Dest 'web\mnemonic-drill.html'
$Shortcut.WorkingDirectory = Join-Path $Dest 'web'
$Shortcut.Description = 'Drill the 0-25 mnemonic peg system'
$Shortcut.Save()

Write-Host "Installed: $Dest\web\mnemonic-drill.html"
Write-Host "Shortcut: $ShortcutPath"
Write-Host 'Launch it from the Start Menu (Mnemonic Drill).'
