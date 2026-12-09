# Etrian Odyssey HD - Smart Auto-Battle Targeting - patch installer
# Works on its own and alongside the other EOHD mods (they never touch the same bytes).
# Run through Install_SmartAutoBattle.bat / Uninstall_SmartAutoBattle.bat
param([Parameter(Mandatory=$true)][ValidateSet('Install','Uninstall')][string]$Mode)
$Mod = 'auto'
$ErrorActionPreference = 'Stop'
$ModDir  = $PSScriptRoot
$GameDir = Split-Path $ModDir -Parent
$DllPath = Join-Path $GameDir 'GameAssembly.dll'

function Fail($msg) { Write-Host ""; Write-Host "ERROR: $msg" -ForegroundColor Red; exit 1 }
function Sha($path) { (Get-FileHash -Algorithm SHA256 -LiteralPath $path).Hash.ToLower() }
function ShaDll($path) {
    # hash of the DLL with the Free Rest mod's 2 bytes treated as original, so the three mods never confuse each other
    $b = [System.IO.File]::ReadAllBytes($path)
    foreach ($o in 0x20dc909, 0x20dc9a6) { if ($b[$o] -eq 0xEB) { $b[$o] = 0x7E } }
    $h = [System.Security.Cryptography.SHA256]::Create().ComputeHash($b)
    return ([BitConverter]::ToString($h) -replace '-', '').ToLower()
}
function HexToBytes([string]$h) {
    $b = New-Object byte[] ([int]($h.Length / 2))
    for ($i = 0; $i -lt $b.Length; $i++) { $b[$i] = [Convert]::ToByte($h.Substring(2 * $i, 2), 16) }
    return ,$b
}
function Write-At($fs, [long]$off, [byte[]]$data) {
    $null = $fs.Seek($off, [System.IO.SeekOrigin]::Begin)
    $fs.Write($data, 0, $data.Length)
}

if (-not (Test-Path -LiteralPath (Join-Path $GameDir 'Etrian Odyssey.exe'))) {
    Fail "Etrian Odyssey.exe was not found in '$GameDir'. Copy the .bat files and the EOHD_SmartAutoBattle folder into the game folder (next to Etrian Odyssey.exe) and run again."
}
if (Get-Process -Name 'Etrian Odyssey' -ErrorAction SilentlyContinue) { Fail "The game is running. Close it and run this again." }
if (-not (Test-Path -LiteralPath $DllPath)) { Fail "GameAssembly.dll was not found in the game folder." }

$wantBag  = ($Mod -eq 'bag')
$wantAuto = ($Mod -eq 'auto')

# ---- known DLL states: orig / bag / auto / both ----
$known = @{}
foreach ($line in Get-Content -LiteralPath (Join-Path $ModDir 'dllhashes.txt')) {
    if ($line.Trim() -eq '') { continue }
    $p = $line.Split('|'); $known[$p[0]] = $p[1]
}
$stateBag  = @{ orig = $false; bag = $true;  auto = $false; both = $true  }
$stateAuto = @{ orig = $false; bag = $false; auto = $true;  both = $true  }
$nameOf = @{ '00' = 'orig'; '10' = 'bag'; '01' = 'auto'; '11' = 'both' }

Write-Host "Checking GameAssembly.dll ..."
$dllHash = ShaDll $DllPath
$cur = $null
foreach ($k in $known.Keys) { if ($known[$k] -eq $dllHash) { $cur = $k } }
if ($null -eq $cur) {
    Fail "GameAssembly.dll is not a version this mod knows (the game may have been updated, or another mod changed it). Use Steam > Properties > Installed Files > Verify integrity of game files, then run this again. Nothing was changed."
}
$curBag = $stateBag[$cur]; $curAuto = $stateAuto[$cur]
if ($Mode -eq 'Install') {
    $newBag  = ($curBag  -or $wantBag);  $newAuto = ($curAuto -or $wantAuto)
} else {
    $newBag  = ($curBag  -and -not $wantBag);  $newAuto = ($curAuto -and -not $wantAuto)
}
$key = ($(if ($newBag) { '1' } else { '0' })) + ($(if ($newAuto) { '1' } else { '0' }))
$target = $nameOf[$key]

# ---- other files (belong to the Expanded Item Bag mod) ----
$files = @()
$filesList = Join-Path $ModDir 'files.txt'
if (Test-Path -LiteralPath $filesList) { $filesLines = Get-Content -LiteralPath $filesList } else { $filesLines = @() }
foreach ($line in $filesLines) {
    if ($line.Trim() -eq '') { continue }
    $p = $line.Split('|')
    $files += [pscustomobject]@{
        Delta = Join-Path (Join-Path $ModDir 'patches') $p[0]
        Rel   = $p[1]
        Path  = Join-Path $GameDir ($p[1] -replace '/', '\')
        Src   = $p[2]
        Dst   = $p[3]
    }
}
$fileTodo = @()
if ($wantBag) {
    foreach ($f in $files) {
        if (-not (Test-Path -LiteralPath $f.Path)) { Fail "Missing game file: $($f.Rel)" }
        $h = Sha $f.Path
        if ($Mode -eq 'Install') {
            if ($h -eq $f.Dst)     { Write-Host "  already patched : $($f.Rel)" }
            elseif ($h -eq $f.Src) { $fileTodo += $f }
            else { Fail "'$($f.Rel)' is not the expected original. Use Steam > Verify integrity of game files, then run this again. Nothing was changed." }
        } else {
            if ($h -eq $f.Src)     { Write-Host "  already original: $($f.Rel)" }
            elseif ($h -eq $f.Dst) { $fileTodo += $f }
            else { Write-Host "  unknown version : $($f.Rel)  (left alone)" -ForegroundColor Yellow }
        }
    }
}

# ---- edits for the DLL ----
$edits = @()
foreach ($line in Get-Content -LiteralPath (Join-Path $ModDir 'edits.txt')) {
    if ($line.Trim() -eq '') { continue }
    $p = $line.Split('|')
    $edits += [pscustomobject]@{
        Mod  = $p[0]
        Off  = [Convert]::ToInt64($p[1], 16)
        Orig = HexToBytes $p[2]
        New  = HexToBytes $p[3]
    }
}

function Apply-Delta($srcPath, $deltaPath, $outPath) {
    $d = [System.IO.File]::ReadAllBytes($deltaPath)
    if ([System.Text.Encoding]::ASCII.GetString($d, 0, 5) -ne 'EOPD1') { throw "Bad patch file: $deltaPath" }
    $in  = [System.IO.File]::OpenRead($srcPath)
    $out = [System.IO.File]::Create($outPath)
    try {
        $buf = New-Object byte[] (4MB)
        $p = 80
        while ($p -lt $d.Length) {
            if ($d[$p] -eq 0) {
                $off = [BitConverter]::ToUInt64($d, $p + 1)
                $len = [BitConverter]::ToUInt32($d, $p + 9)
                $p += 13
                $null = $in.Seek([int64]$off, [System.IO.SeekOrigin]::Begin)
                $left = [int64]$len
                while ($left -gt 0) {
                    $n = $in.Read($buf, 0, [int][Math]::Min($left, $buf.Length))
                    if ($n -le 0) { throw "Unexpected end of file while patching." }
                    $out.Write($buf, 0, $n)
                    $left -= $n
                }
            } else {
                $len = [BitConverter]::ToUInt32($d, $p + 1)
                $out.Write($d, $p + 5, [int]$len)
                $p += 5 + $len
            }
        }
    } finally { $in.Close(); $out.Close() }
}

# ---- 1. DLL ----
if ($target -eq $cur) {
    Write-Host "  GameAssembly.dll already in the requested state."
} else {
    $bak = $DllPath + '.bak'
    if (($cur -eq 'orig') -and -not (Test-Path -LiteralPath $bak)) {
        Write-Host "Backing up GameAssembly.dll ..."
        Copy-Item -LiteralPath $DllPath -Destination $bak
    }
    $changeBag  = ($newBag  -ne $curBag)
    $changeAuto = ($newAuto -ne $curAuto)
    $apply = @($edits | Where-Object { ($_.Mod -eq 'bag' -and $changeBag) -or ($_.Mod -eq 'auto' -and $changeAuto) })
    Write-Host "Updating GameAssembly.dll ($($apply.Count) edits) ..."
    $fs = [System.IO.File]::Open($DllPath, [System.IO.FileMode]::Open, [System.IO.FileAccess]::ReadWrite, [System.IO.FileShare]::None)
    try {
        foreach ($e in $apply) {
            if ($Mode -eq 'Install') { Write-At $fs $e.Off $e.New } else { Write-At $fs $e.Off $e.Orig }
        }
    } finally { $fs.Close() }
    if ((ShaDll $DllPath) -ne $known[$target]) {
        $fs = [System.IO.File]::Open($DllPath, [System.IO.FileMode]::Open, [System.IO.FileAccess]::ReadWrite, [System.IO.FileShare]::None)
        try {
            foreach ($e in $apply) {
                if ($Mode -eq 'Install') { Write-At $fs $e.Off $e.Orig } else { Write-At $fs $e.Off $e.New }
            }
        } finally { $fs.Close() }
        Fail "GameAssembly.dll did not verify after patching; the change was undone."
    }
}

# ---- 2. other files (bag mod) ----
foreach ($f in $fileTodo) {
    $bak = $f.Path + '.bak'
    if ($Mode -eq 'Install') {
        Write-Host "Patching $($f.Rel) ..."
        $tmp = $f.Path + '.tmp'
        try {
            Apply-Delta $f.Path $f.Delta $tmp
            if ((Sha $tmp) -ne $f.Dst) { throw "Patched file did not verify." }
            if (-not (Test-Path -LiteralPath $bak)) { Copy-Item -LiteralPath $f.Path -Destination $bak }
            Move-Item -LiteralPath $tmp -Destination $f.Path -Force
        } catch {
            if (Test-Path -LiteralPath $tmp) { Remove-Item -LiteralPath $tmp -Force }
            Fail "Could not patch '$($f.Rel)': $($_.Exception.Message) Run Uninstall to undo what was already done."
        }
    } else {
        if ((Test-Path -LiteralPath $bak) -and ((Sha $bak) -eq $f.Src)) {
            Copy-Item -LiteralPath $bak -Destination $f.Path -Force
            Remove-Item -LiteralPath $bak -Force
            Write-Host "  restored        : $($f.Rel)"
        } else { Write-Host "  no backup found : $($f.Rel)  (use Steam > Verify integrity of game files)" -ForegroundColor Yellow }
    }
}

Write-Host ""
$what = 'Smart Auto-Battle Targeting'
if ($Mode -eq 'Install') {
    Write-Host "Done. Installed: $what. Back up your saves, then start the game." -ForegroundColor Green
} else {
    Write-Host "Done. Removed: $what." -ForegroundColor Green
    if ($wantBag) { Write-Host "If your bag holds more than 60 items, do not load that save on the original game until the extras are stored at the inn." -ForegroundColor Yellow }
}
