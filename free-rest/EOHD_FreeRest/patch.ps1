# Etrian Odyssey HD - Free Rest (no level loss) - patch installer
# Works on its own and alongside the Expanded Item Bag and Smart Auto-Battle mods (it only changes 2 bytes nobody else touches).
# Run through Install_FreeRest.bat / Uninstall_FreeRest.bat
param([Parameter(Mandatory=$true)][ValidateSet('Install','Uninstall')][string]$Mode)
$ErrorActionPreference = 'Stop'
$ModDir  = $PSScriptRoot
$GameDir = Split-Path $ModDir -Parent
$DllPath = Join-Path $GameDir 'GameAssembly.dll'
function Fail($msg) { Write-Host ""; Write-Host "ERROR: $msg" -ForegroundColor Red; exit 1 }
function HexToBytes([string]$h) {
    $b = New-Object byte[] ([int]($h.Length / 2))
    for ($i = 0; $i -lt $b.Length; $i++) { $b[$i] = [Convert]::ToByte($h.Substring(2 * $i, 2), 16) }
    return ,$b
}
if (-not (Test-Path -LiteralPath (Join-Path $GameDir 'Etrian Odyssey.exe'))) {
    Fail "Etrian Odyssey.exe was not found in '$GameDir'. Copy the .bat files and the EOHD_FreeRest folder into the game folder (next to Etrian Odyssey.exe) and run again."
}
if (Get-Process -Name 'Etrian Odyssey' -ErrorAction SilentlyContinue) { Fail "The game is running. Close it and run this again." }
if (-not (Test-Path -LiteralPath $DllPath)) { Fail "GameAssembly.dll was not found in the game folder." }

$edits = @()
foreach ($line in Get-Content -LiteralPath (Join-Path $ModDir 'edits.txt')) {
    if ($line.Trim() -eq '') { continue }
    $p = $line.Split('|')
    $edits += [pscustomobject]@{ Off = [Convert]::ToInt64($p[1], 16); Orig = HexToBytes $p[2]; New = HexToBytes $p[3] }
}

$fs = [System.IO.File]::Open($DllPath, [System.IO.FileMode]::Open, [System.IO.FileAccess]::ReadWrite, [System.IO.FileShare]::None)
try {
    # check every edit location first; change nothing unless all of them are recognised
    $want = if ($Mode -eq 'Install') { 'New' } else { 'Orig' }
    $from = if ($Mode -eq 'Install') { 'Orig' } else { 'New' }
    $todo = @(); $done = 0
    foreach ($e in $edits) {
        $cur = New-Object byte[] ($e.Orig.Length)
        $null = $fs.Seek($e.Off, [System.IO.SeekOrigin]::Begin)
        $null = $fs.Read($cur, 0, $cur.Length)
        $c = [BitConverter]::ToString($cur)
        if ($c -eq [BitConverter]::ToString($e.$want)) { $done++ }
        elseif ($c -eq [BitConverter]::ToString($e.$from)) { $todo += $e }
        else { $fs.Close(); Fail "GameAssembly.dll is not a version this mod knows (the game may have been updated, or another mod changed it). Use Steam > Properties > Installed Files > Verify integrity of game files, then run this again. Nothing was changed." }
    }
    if ($todo.Count -eq 0) {
        Write-Host "  Nothing to do: already in the requested state."
    } else {
        $bak = $DllPath + '.bak'
        if ($Mode -eq 'Install' -and -not (Test-Path -LiteralPath $bak)) {
            $fs.Close()
            Write-Host "Backing up GameAssembly.dll ..."
            Copy-Item -LiteralPath $DllPath -Destination $bak
            $fs = [System.IO.File]::Open($DllPath, [System.IO.FileMode]::Open, [System.IO.FileAccess]::ReadWrite, [System.IO.FileShare]::None)
        }
        foreach ($e in $todo) {
            $null = $fs.Seek($e.Off, [System.IO.SeekOrigin]::Begin)
            $fs.Write($e.$want, 0, $e.$want.Length)
        }
    }
} finally { $fs.Close() }
Write-Host ""
if ($Mode -eq 'Install') { Write-Host "Done. Free Rest installed. Back up your saves, then start the game." -ForegroundColor Green }
else { Write-Host "Done. Free Rest removed (Rest costs 5 levels again)." -ForegroundColor Green }
