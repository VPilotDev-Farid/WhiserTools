$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
if (-not (Get-Command cargo -ErrorAction SilentlyContinue)) { throw "Install Rust from https://rustup.rs first." }
if (-not (Get-Command python -ErrorAction SilentlyContinue)) { throw "Python 3 is required." }
cargo build --release --manifest-path "$Root\Cargo.toml"
$Base = Join-Path $env:LOCALAPPDATA "Whiser"
$Bin = Join-Path $Base "bin"
$Data = Join-Path $Base "engine"
New-Item -ItemType Directory -Force $Bin, $Data | Out-Null
Copy-Item "$Root\target\release\whiser.exe" "$Bin\whiser.exe" -Force
Copy-Item "$Root\python\whiser.py" "$Data\whiser.py" -Force
Copy-Item "$Root\js\check.js" "$Data\check.js" -Force
$Launcher = "@echo off`r`nset WHISER_HOME=$Data`r`n`"$Bin\whiser.exe`" %*"
Set-Content -Encoding ASCII "$Bin\whiser.cmd" $Launcher
$UserPath = [Environment]::GetEnvironmentVariable("Path", "User")
if (($UserPath -split ";") -notcontains $Bin) {
  [Environment]::SetEnvironmentVariable("Path", (($UserPath.TrimEnd(";") + ";" + $Bin).TrimStart(";")), "User")
}
Write-Host "Whiser installed. Open a new terminal and run: whiser -path .\file.py"
