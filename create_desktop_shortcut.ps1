$ErrorActionPreference = 'Stop'

$targetPath = Join-Path $PSScriptRoot 'Launch_Trading_Terminal.bat'
$desktopPath = [Environment]::GetFolderPath('Desktop')

if (-not (Test-Path -LiteralPath $targetPath -PathType Leaf)) {
    throw "Launcher not found: $targetPath"
}
if (-not (Test-Path -LiteralPath $desktopPath -PathType Container)) {
    throw "Desktop folder not found: $desktopPath"
}

$WshShell = New-Object -ComObject WScript.Shell
$shortcutPath = Join-Path $desktopPath 'AI Trading Terminal.lnk'
$shortcut = $WshShell.CreateShortcut($shortcutPath)
$shortcut.TargetPath = $targetPath
$shortcut.WorkingDirectory = $PSScriptRoot
$shortcut.WindowStyle = 1
$shortcut.Description = 'Start the local AI Trading Terminal dashboard and backend'
$shortcut.IconLocation = "$env:SystemRoot\System32\shell32.dll,244"
$shortcut.Save()

Write-Host "Created Desktop Shortcut: $shortcutPath"
