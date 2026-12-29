<#
.SYNOPSIS
Builds Trauma Center: New Blood from your own disc and starts it.
Compila Trauma Center: New Blood desde tu propio disco y lo inicia.

.DESCRIPTION
The package has no game code in it. This script makes the game on your computer, the way
WiiCompiled does for Mario Kart Wii:

  1. The translator turns your main.dol into C++ (BuildWorkspace\generated, under a minute).
  2. The compiler that comes with the package (llvm-mingw) compiles that C++ together with
     WiiCompiled's runtime (BuildWorkspace\native-build; the first time takes a while).
  3. The game goes to Game\NewBlood, its settings to UserData\Config.toml, and it starts.

The next time only what changed is compiled again, so it starts much sooner.

Second Opinion's disc, European (RKDP01) or USA (RKDEEB), can be added too. It is not built: it is extracted to
Disc\<its ID>, and New Blood reads Second Opinion's operations from there
(docs/SECOND_OPINION_IN_NEW_BLOOD.md). UserData\discs.txt remembers both discs.

El paquete no trae código del juego. Este script hace el juego en tu computadora, como hace
WiiCompiled con Mario Kart Wii: el traductor convierte tu main.dol en C++, el compilador que viene en
el paquete lo compila junto con el runtime de WiiCompiled, y el juego queda en Game\NewBlood, con su
configuración en UserData\Config.toml. La siguiente vez solo se compila lo que cambió. También se
puede agregar el disco de Second Opinion, europeo (RKDP01) o de EE. UU. (RKDEEB): no se compila, solo se extrae, y New Blood
lee de ahí sus cirugías.

.PARAMETER Disc
Your disc image (.rvz, .iso, .wbfs, .wia, .ciso or .gcz), as Dolphin plays it: New Blood's European
disc (RK2P01), or Second Opinion's (RKDP01 or RKDEEB) to add its operations. The script extracts it once to
Disc\ with nodtool, the same tool WiiCompiled uses. A folder already extracted by Dolphin (the one
with sys\main.dol, sys\fst.bin and files\) works too. Asked for if left out, and remembered after that.
Tu imagen del disco (.rvz, .iso, .wbfs, .wia, .ciso o .gcz), la misma con la que juegas en Dolphin: la
europea de New Blood (RK2P01), o la de Second Opinion (RKDP01 o RKDEEB) para agregar sus cirugías. El script la
extrae una vez a Disc\ con nodtool, la herramienta que usa WiiCompiled. También sirve una carpeta ya
extraída con Dolphin (la que tiene sys\main.dol, sys\fst.bin y files\).

.PARAMETER Rebuild
Translate and compile again even if nothing changed.
Traducir y compilar otra vez aunque nada haya cambiado.

.PARAMETER NoStart
Build the game but do not start it.
Compilar el juego pero no iniciarlo.
#>
[CmdletBinding()]
param(
    [string]$Disc,
    [switch]$Rebuild,
    [switch]$NoStart
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 3.0

# Where the script stops, it says why on one line, "error: <message>", which the launcher shows (and
# RecompLauncher, through it), instead of PowerShell's longer error record.
# Donde el script se detiene, dice por qué en una línea "error: <mensaje>", que el launcher muestra.
trap {
    Write-Output "error: $($_.Exception.Message)"
    exit 1
}

$root = $PSScriptRoot
$toolkit = Join-Path $root 'Toolkit'
$workspace = Join-Path $root 'BuildWorkspace'
$games = Join-Path $root 'Game'
$userData = Join-Path $root 'UserData'
$discList = Join-Path $userData 'discs.txt'
$extracted = Join-Path $root 'Disc'
# The disc the package builds: New Blood's. Entry is where its main.dol starts (entry_points in its
# recomp.yml). Name is also its folder in Game\, and Exe the game's program there; the launcher
# (launcher/host/launcher.cpp) knows the same ones.
# El disco que el paquete compila: el de New Blood.
$gameId = 'RK2P01'
$discInfo = @{ Name = 'NewBlood'; Exe = 'TraumaCenterNB.exe'; Folder = 'projects\trauma-center-nb-europe'; GuestRegion = 5; Entry = '0x8000403C' }
# Second Opinion's disc is only read, for its operations in New Blood; it is never built. The European
# one has New Blood's five languages and the USA one only English; the last one chosen is the one read.
# El disco de Second Opinion solo se lee, por sus cirugías; nunca se compila. Se usa el último elegido.
$secondOpinionIds = @('RKDP01', 'RKDEEB')
$knownIds = @($gameId) + $secondOpinionIds

# WiiCompiled's own helpers: Invoke-Checked, the configure flags, the precompiled package check.
. (Join-Path $workspace 'NativeBuildFlags.ps1')

function Write-Step([string]$English, [string]$Spanish) {
    Write-Host ''
    Write-Host "== $English" -ForegroundColor Cyan
    Write-Host "   $Spanish" -ForegroundColor DarkCyan
}

function Find-DiscRoot([string]$Folder) {
    <# The folder itself, or the DATA folder inside it: Dolphin writes a Wii disc both ways. #>
    foreach ($candidate in @($Folder, (Join-Path $Folder 'DATA'))) {
        if ((Test-Path -LiteralPath (Join-Path $candidate 'sys\main.dol') -PathType Leaf) -and
            (Test-Path -LiteralPath (Join-Path $candidate 'sys\fst.bin') -PathType Leaf) -and
            (Test-Path -LiteralPath (Join-Path $candidate 'files') -PathType Container)) {
            return [IO.Path]::GetFullPath($candidate)
        }
    }
    return $null
}

function Read-DiscId([string]$DiscRoot) {
    $bootBin = Join-Path $DiscRoot 'sys\boot.bin'
    if (-not (Test-Path -LiteralPath $bootBin -PathType Leaf)) { return '' }
    $bytes = [IO.File]::ReadAllBytes($bootBin)
    return [Text.Encoding]::ASCII.GetString($bytes, 0, 6)
}

function Select-DiscImage {
    Add-Type -AssemblyName System.Windows.Forms
    $dialog = New-Object System.Windows.Forms.OpenFileDialog
    $dialog.Title = 'Trauma Center: New Blood (RK2P01) - disc image / imagen del disco'
    $dialog.Filter = 'Wii disc images (*.rvz;*.iso;*.wbfs;*.wia;*.ciso;*.gcz)|*.rvz;*.iso;*.wbfs;*.wia;*.ciso;*.gcz|All files (*.*)|*.*'
    if ($dialog.ShowDialog() -ne [System.Windows.Forms.DialogResult]::OK) {
        throw 'No disc image was chosen. / No se eligió la imagen del disco.'
    }
    return $dialog.FileName
}

function Read-DiscList {
    <# UserData\discs.txt: "<game ID> = <disc>" lines, one per disc. #>
    $list = @{}
    if (Test-Path -LiteralPath $discList -PathType Leaf) {
        foreach ($line in Get-Content -LiteralPath $discList -Encoding UTF8) {
            if ($line -match '^\s*([A-Za-z0-9]+)\s*=\s*(.*?)\s*$') { $list[$Matches[1]] = $Matches[2] }
        }
    }
    return $list
}

function Write-DiscList([hashtable]$List) {
    $lines = @('# The discs this package knows: New Blood, and Second Opinion for its operations (play.ps1 writes it).',
               '# Los discos que conoce el paquete: el de New Blood, y el de Second Opinion por sus cirugías (los escribe play.ps1).')
    foreach ($id in $knownIds) {
        if ($List.ContainsKey($id)) { $lines += "$id = $($List[$id])" }
    }
    # UTF-8 without a byte order mark, so the launcher reads it the same way.
    [IO.File]::WriteAllLines($discList, [string[]]$lines, (New-Object Text.UTF8Encoding $false))
}

function Get-WrongDiscMessage([string]$Id) {
    # The launcher looks for "This disc is " (PrepareWithoutWindow).
    if (-not $Id) { $Id = 'unknown' }
    return "This disc is $Id; the package is for Trauma Center: New Blood, Europe (RK2P01), and Second Opinion, Europe (RKDP01) or USA (RKDEEB), adds its operations. " +
        "/ Este disco es $Id; el paquete es para New Blood de Europa (RK2P01), y Second Opinion de Europa (RKDP01) o de EE. UU. (RKDEEB) agrega sus cirugías."
}

function Expand-DiscImage([string]$Image) {
    <#
    Extracts the image's data partition once, to Disc\<game ID>\DATA. extracted-from.txt next to it
    records which image (path, size, date) it came from, so the same image is not extracted again; a
    half-finished extraction has no record and is redone. Each disc has its own folder.
    #>
    # Not $image: PowerShell names are not case sensitive, so that would be the [string] parameter
    # $Image, and the file would turn back into a string.
    $imageFile = Get-Item -LiteralPath $Image
    $source = "$($imageFile.FullName)|$($imageFile.Length)|$($imageFile.LastWriteTimeUtc.ToString('o'))"
    foreach ($id in $knownIds) {
        $record = Join-Path $extracted "$id\extracted-from.txt"
        $dataRoot = Join-Path $extracted "$id\DATA"
        if ((Test-Path -LiteralPath $record -PathType Leaf) -and ((Get-Content -LiteralPath $record -Raw).Trim() -eq $source) -and
            (Find-DiscRoot $dataRoot)) {
            return $dataRoot
        }
    }
    Write-Step 'Extracting the disc image (once; a few minutes)' 'Extrayendo la imagen del disco (una sola vez; unos minutos)'
    # Into Disc\new first: the game ID is only known once the disc is out.
    $incoming = Join-Path $extracted 'new'
    if (Test-Path -LiteralPath $incoming) { Remove-Item -LiteralPath $incoming -Recurse -Force }
    [IO.Directory]::CreateDirectory($incoming) | Out-Null
    $nodTool = Join-Path $toolkit 'nodtool.exe'
    Assert-File $nodTool 'Disc tool'
    Invoke-Checked $nodTool @('extract', $imageFile.FullName, (Join-Path $incoming 'DATA'), '-q') 'Extracting the disc image'
    $newRoot = Find-DiscRoot (Join-Path $incoming 'DATA')
    $id = if ($newRoot) { Read-DiscId $newRoot } else { '' }
    if ($knownIds -notcontains $id) {
        Remove-Item -LiteralPath $incoming -Recurse -Force
        throw (Get-WrongDiscMessage $id)
    }
    Set-Content -LiteralPath (Join-Path $incoming 'extracted-from.txt') -Value $source -Encoding UTF8
    $target = Join-Path $extracted $id
    if (Test-Path -LiteralPath $target) { Remove-Item -LiteralPath $target -Recurse -Force }
    Move-Item -LiteralPath $incoming -Destination $target
    return (Join-Path $target 'DATA')
}

function Resolve-Disc([string]$Path) {
    <# The disc of an image or an extracted folder: its game ID, its full path and where its sys and files are. #>
    if (-not (Test-Path -LiteralPath $Path)) { throw "$Path does not exist. / $Path no existe." }
    $full = [IO.Path]::GetFullPath($Path)
    $source = if (Test-Path -LiteralPath $full -PathType Leaf) { Expand-DiscImage $full } else { $full }
    $found = Find-DiscRoot $source
    if (-not $found) {
        throw "$full is not a disc image nor a folder with sys\main.dol, sys\fst.bin and files\. " +
            "/ $full no es una imagen de disco ni una carpeta con sys\main.dol, sys\fst.bin y files\."
    }
    $id = Read-DiscId $found
    if ($knownIds -notcontains $id) { throw (Get-WrongDiscMessage $id) }
    return @{ Id = $id; Path = $full; Root = $found }
}

function Resolve-RememberedDisc([string]$Id) {
    <#
    The disc in UserData\discs.txt. An image that was deleted or moved after it was extracted is not
    missed: its extraction in Disc\<ID> is all that is needed. RecompLauncher counts on it to build
    again after an update without asking for the disc.
    Si la imagen ya no está, sirve lo que se extrajo de ella.
    #>
    $path = $knownDiscs[$Id]
    if (-not (Test-Path -LiteralPath $path)) {
        $kept = Find-DiscRoot (Join-Path $extracted "$Id\DATA")
        if ($kept) { $path = $kept }
    }
    $resolved = Resolve-Disc $path
    if ($resolved.Id -ne $Id) { throw "$path is not the $Id disc any more. / $path ya no es el disco $Id." }
    return $resolved
}

# ---------------------------------------------------------------- the package's programs

# A newer package unzipped over an older one (by hand, or by the launcher's update) adds and
# replaces files but removes none. package-files.txt lists every file the package brings in the
# folders that hold nothing but the package; anything else in them was left by an older version
# (most of the compiler, before the packages were trimmed) and goes.
# Un paquete nuevo descomprimido sobre uno viejo agrega y reemplaza archivos, pero no quita
# ninguno. package-files.txt dice qué archivos trae el paquete en las carpetas que solo son suyas;
# lo demás que haya en ellas lo dejó una versión anterior y se borra.
$packageFolders = 'Toolkit', 'BuildWorkspace\Dependencies', 'Launcher', 'licenses'
function Remove-OldPackageFiles {
    $list = Join-Path $root 'package-files.txt'
    if (-not (Test-Path -LiteralPath $list -PathType Leaf)) { return }
    $wanted = [System.Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
    foreach ($line in [IO.File]::ReadAllLines($list)) { if ($line.Trim()) { [void]$wanted.Add($line.Trim()) } }
    $removed = 0
    foreach ($owned in $packageFolders) {
        $folder = Join-Path $root $owned
        if (-not (Test-Path -LiteralPath $folder -PathType Container)) { continue }
        foreach ($file in [IO.Directory]::GetFiles($folder, '*', [IO.SearchOption]::AllDirectories)) {
            $relative = $file.Substring($root.Length).TrimStart('\')
            if ($wanted.Contains($relative)) { continue }
            Remove-Item -LiteralPath $file -Force -ErrorAction SilentlyContinue
            $removed++
        }
        # The folders that were left empty, deepest first.
        Get-ChildItem -LiteralPath $folder -Directory -Recurse -Force |
            Sort-Object { $_.FullName.Length } -Descending |
            Where-Object { -not (Get-ChildItem -LiteralPath $_.FullName -Force | Select-Object -First 1) } |
            Remove-Item -Force -ErrorAction SilentlyContinue
    }
    if ($removed -gt 0) {
        Write-Host "Removed $removed files an older version left / Se borraron $removed archivos de una versión anterior"
    }
}
Remove-OldPackageFiles

# Windows marks every file unzipped from a download as coming from the internet, and App Control
# (Smart App Control) then may refuse to start a program that is not signed, like this package's
# translator. They are the package's own programs, so the mark comes off them and their libraries.
# Windows marca cada archivo descomprimido de una descarga como venido de internet, y el Control de
# aplicaciones puede negarse a abrir un programa sin firma, como el traductor del paquete.
Get-ChildItem -LiteralPath $toolkit, (Join-Path $workspace 'Dependencies') -Recurse -File |
    Where-Object { $_.Extension -in '.exe', '.dll' } | Unblock-File

# ---------------------------------------------------------------- the disc

[IO.Directory]::CreateDirectory($userData) | Out-Null
$knownDiscs = Read-DiscList
if (-not $Disc -and -not $knownDiscs.ContainsKey($gameId)) { $Disc = Select-DiscImage }
if ($Disc) {
    $chosen = Resolve-Disc $Disc
    $isSecondOpinion = $secondOpinionIds -contains $chosen.Id
    if ($isSecondOpinion) { foreach ($id in $secondOpinionIds) { $knownDiscs.Remove($id) } }
    $knownDiscs[$chosen.Id] = $chosen.Path
    Write-DiscList $knownDiscs
    if ($isSecondOpinion) {
        Write-Host "Second Opinion's operations are now in New Blood / Las cirugías de Second Opinion ya están en New Blood"
    }
}
if (-not $knownDiscs.ContainsKey($gameId)) {
    # Second Opinion's disc came first: it is kept, and there is no game to build yet.
    Write-Host "Now choose New Blood's disc (RK2P01), the game that is built / Ahora elige el disco de New Blood (RK2P01), el juego que se compila"
    exit 0
}
$discRoot = (Resolve-RememberedDisc $gameId).Root
# Second Opinion's disc only adds operations, so New Blood is built and played without it when it is gone.
# El de Second Opinion solo agrega cirugías: si ya no está, New Blood se juega sin ellas.
$secondOpinionRoot = ''
$secondOpinionId = $secondOpinionIds | Where-Object { $knownDiscs.ContainsKey($_) } | Select-Object -First 1
if ($secondOpinionId) {
    try {
        $secondOpinionRoot = (Resolve-RememberedDisc $secondOpinionId).Root
    } catch {
        Write-Host "Playing without Second Opinion's operations / Se juega sin las cirugías de Second Opinion: $($_.Exception.Message)"
    }
}
$projectFolder = $discInfo.Folder
$project = Join-Path $projectFolder 'recomp.yml'
# A package made without this disc's project cannot build it; say so before the translator does.
# Un paquete sin el proyecto de este disco no lo puede compilar.
if (-not (Test-Path -LiteralPath (Join-Path $workspace $project) -PathType Leaf)) {
    throw "This package cannot build $gameId yet ($project is missing). / Este paquete todavía no compila $gameId (falta $project)."
}
$mainDol = Join-Path $discRoot 'sys\main.dol'
$gameFolder = Join-Path $games $discInfo.Name
$gameExe = Join-Path $gameFolder $discInfo.Exe
Write-Host "Disc / Disco: $discRoot ($gameId, $($discInfo.Name))"

# The game in Game\<disc> is current when it was built from this main.dol by this package
# (build.txt, the commit the package was made from). Then there is nothing to do but start it.
$dolSha = Get-MkwFileSha256 $mainDol
$packageBuild = Join-Path $root 'build.txt'
$packageId = if (Test-Path -LiteralPath $packageBuild -PathType Leaf) { (Get-Content -LiteralPath $packageBuild -Raw).Trim() } else { 'dev' }
$builtFrom = Join-Path $gameFolder 'built-from.txt'
$gameIsCurrent = (-not $Rebuild) -and (Test-Path -LiteralPath $gameExe -PathType Leaf) -and
    (Test-Path -LiteralPath $builtFrom -PathType Leaf) -and
    ((Get-Content -LiteralPath $builtFrom -Raw).Trim() -eq "$dolSha $packageId")

# ---------------------------------------------------------------- the build

if ($gameIsCurrent) {
    Write-Step "The game for this disc is current ($($discInfo.Name))" "El juego de este disco está al día ($($discInfo.Name))"
} else {

# CMake, Ninja and clang do not all quote paths the same way; WiiCompiled gives an unusual folder
# name a plain alias. Long paths are the other risk, so the package is best unzipped near the drive.
$workspace = Get-MkwBuildSafePath $workspace 'workspace' 'runtime\CMakeLists.txt'
$toolkit = Get-MkwBuildSafePath $toolkit 'toolchain' 'CMake\bin\cmake.exe'
if ($workspace.Length -gt 60) {
    Write-Warning ("The package is in a long path ($($workspace.Length) characters). If the build stops on a " +
        'missing file, move the folder to something short like C:\TCSO. / La ruta es larga; si la ' +
        'compilación se detiene por un archivo que no encuentra, mueve la carpeta a algo corto como C:\TCSO.')
}

$translator = Join-Path $toolkit 'Translator\Translator.Cli.exe'
$cmake = Join-Path $toolkit 'CMake\bin\cmake.exe'
$ninja = Join-Path $toolkit 'Ninja\ninja.exe'
$toolchainBin = Join-Path $toolkit 'llvm-mingw\bin'
# The toolkit decides what the game is built for: the x64 package builds x86_64, the Windows on ARM
# package builds aarch64, and each of them only has the matching precompiled archives.
$env:MKW_TARGET_PROCESSOR = Get-MkwToolchainProcessor $toolchainBin
$triple = "$($env:MKW_TARGET_PROCESSOR)-w64-mingw32"
$cc = Join-Path $toolchainBin "$triple-clang.exe"
$cxx = Join-Path $toolchainBin "$triple-clang++.exe"
$windres = Join-Path $toolchainBin "$triple-windres.exe"
foreach ($required in @($translator, $cmake, $ninja, $cc, $cxx, $windres)) { Assert-File $required 'Package file' }

$generated = Join-Path $workspace 'generated'
$functions = Join-Path $generated 'functions'
$metadata = Join-Path $generated 'base_translation_metadata.json'
$sources = Join-Path $generated 'base_translation_sources.bin'
$shards = Join-Path $generated 'build_shards'
$build = Join-Path $workspace 'native-build'
$stamp = Join-Path $generated 'translated-from.txt'

# What another version of the package translated and compiled is not built on: an update unzipped
# over the folder (by the launcher or by hand) leaves them behind, and building on top of them failed
# ("Compiling failed" after updating, while a new folder with the same UserData built fine). So a
# translation and build made by another package (build.txt) start from nothing, as in a new folder,
# once per version: an update already translates and compiles nearly everything again, since its
# project files are newer. The extracted disc and UserData stay.
# Lo que otra versión del paquete tradujo y compiló no se reutiliza: se empieza de cero una vez por
# versión, como en una carpeta nueva, pero sin volver a extraer el disco ni tocar UserData.
$madeBy = Join-Path $workspace 'built-by-package.txt'
$madeByOther = ((Test-Path -LiteralPath $build) -or (Test-Path -LiteralPath $generated)) -and
    (-not (Test-Path -LiteralPath $madeBy -PathType Leaf) -or (Get-Content -LiteralPath $madeBy -Raw).Trim() -ne $packageId)
if ($madeByOther) {
    Write-Host 'Another version built this before; starting the build from the beginning / Otra versión compiló esto antes; la compilación empieza de cero'
    foreach ($old in $build, $generated) {
        if (Test-Path -LiteralPath $old) { Remove-Item -LiteralPath $old -Recurse -Force }
    }
}
Set-Content -LiteralPath $madeBy -Value $packageId -Encoding UTF8

# Files dated in the future are brought back to now. A zip keeps each file's time without its time
# zone: the package is zipped on GitHub's computers, on UTC, and unzipped west of it (the Americas) its
# files are dated hours ahead until that time comes. Then Ninja finds CMake's inputs newer than the
# build.ninja it just wrote, runs CMake again, and again, and stops with "manifest 'build.ninja' still
# dirty after 100 tries" ("Compiling failed" for some hours after each release).
# Los archivos fechados en el futuro (un zip guarda la hora sin zona horaria) se ponen en la hora de
# ahora; si no, Ninja vuelve a correr CMake hasta rendirse.
$soon = [DateTime]::UtcNow.AddMinutes(1)
$now = [DateTime]::UtcNow
$redated = 0
foreach ($file in [IO.Directory]::EnumerateFiles($workspace, '*', [IO.SearchOption]::AllDirectories)) {
    if ([IO.File]::GetLastWriteTimeUtc($file) -gt $soon) {
        [IO.File]::SetLastWriteTimeUtc($file, $now)
        $redated++
    }
}
if ($redated -gt 0) { Write-Host "Dated $redated files from the future to now / $redated archivos fechados en el futuro, ahora con la hora actual" }

# The same three knobs as WiiCompiled's LocalBuild.ps1: a translated file takes about half a GB in
# clang, so the compile jobs are capped by memory as well as by processors.
$memoryGiB = [math]::Max(1, [math]::Floor((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB))
$translatorThreads = [math]::Max(1, [math]::Min([Environment]::ProcessorCount, 16))
$translatedJobs = [math]::Max(1, [math]::Min([Environment]::ProcessorCount, [math]::Floor(($memoryGiB - 2) / 0.5)))
$globalJobs = [math]::Max($translatedJobs, [Environment]::ProcessorCount)
# The x64 build on a Windows on ARM PC runs through its emulator, which is safest without AVX2. The ARM64
# package is native and ignores this setting.
$cpuProfile = if ($env:MKW_TARGET_PROCESSOR -eq 'x86_64' -and
    ($env:PROCESSOR_ARCHITECTURE -eq 'ARM64' -or $env:PROCESSOR_ARCHITEW6432 -eq 'ARM64')) { 'v2' } else { 'v3' }

$oldPath = $env:PATH
$env:PATH = Get-MkwToolchainPath $toolkit
# The project names its main.dol through RECOMP_<game ID>_DOL.
Set-Item -Path "Env:RECOMP_$($gameId)_DOL" -Value $mainDol
Push-Location $workspace
try {
    # The stamp names the main.dol the translation came from and where the package is, so changing
    # disc or moving the package (RecompLauncher can move it) translates again.
    $wantedStamp = "$dolSha $workspace"
    $translated = (Test-Path -LiteralPath (Join-Path $shards 'shards.cmake') -PathType Leaf) -and
        (Test-Path -LiteralPath $stamp -PathType Leaf) -and
        ((Get-Content -LiteralPath $stamp -Raw).Trim() -eq $wantedStamp)
    # The project (recomp.yml, MAP.txt, the natives' addresses) decides what is translated, so a newer
    # project file translates again.
    if ($translated) {
        $translatedAt = (Get-Item -LiteralPath $stamp).LastWriteTimeUtc
        $newer = Get-ChildItem -LiteralPath (Join-Path $workspace $projectFolder) -Recurse -File |
            Where-Object { $_.LastWriteTimeUtc -gt $translatedAt } | Select-Object -First 1
        if ($newer) {
            Write-Host "Project changed ($($newer.Name)); translating again / El proyecto cambió; se traduce otra vez"
            $translated = $false
        }
    }
    if ($Rebuild -or -not $translated) {
        Write-Step 'Translating your main.dol into C++' 'Traduciendo tu main.dol a C++'
        if (Test-Path -LiteralPath $stamp) { Remove-Item -LiteralPath $stamp -Force }
        [IO.Directory]::CreateDirectory($generated) | Out-Null
        Invoke-Checked $translator @(
            'translate-recursive', $discInfo.Entry, '--project', $project,
            '--outdir', $functions, '--output-metadata', $metadata,
            '--production-source-bundle', $sources, '--no-function-files', '--prune-stale',
            '--threads', $translatorThreads
        ) 'Translating the game' -TimeoutSeconds 1800
        Invoke-Checked $translator @('generate-data-init', '--project', $project) `
            'Writing the game data initializer' -TimeoutSeconds 1800
        Invoke-Checked $translator @(
            'emit-build-shards', '--project', $project, '--base-metadata', $metadata,
            '--base-functions-dir', $functions,
            '--native-source-dir', (Join-Path $workspace (Join-Path $projectFolder 'native')), '--out', $shards
        ) 'Preparing the build shards' -TimeoutSeconds 1800
        Set-Content -LiteralPath $stamp -Value $wantedStamp -Encoding UTF8
    } else {
        Write-Step 'The translation is current' 'La traducción está al día'
    }
    $region = "MKW_TRANSLATED_GUEST_REGION $($discInfo.GuestRegion)"
    if (-not (Select-String -LiteralPath (Join-Path $shards 'shards.cmake') -Pattern $region -Quiet)) {
        throw "The translation was not made for this disc ($region); the translator patch is missing."
    }

    if ($Rebuild -and (Test-Path -LiteralPath $build)) { Remove-Item -LiteralPath $build -Recurse -Force }
    # The precompiled runtime and aurora are only used while their sources are the ones they were built
    # from, and CMake decides that when it configures. A runtime or aurora file newer than the last
    # configuration (a fix copied into BuildWorkspace) therefore configures again; what was compiled is
    # kept. A changed aurora is compiled from source, which takes a while once.
    $cache = Join-Path $build 'CMakeCache.txt'
    # A build folder from where the package was before it moved cannot be used: it starts again.
    if (Test-Path -LiteralPath $cache -PathType Leaf) {
        $configuredHome = Select-String -LiteralPath $cache -Pattern '^CMAKE_HOME_DIRECTORY:INTERNAL=(.*)$' | Select-Object -First 1
        $runtimeHere = (Join-Path $workspace 'runtime').Replace('\', '/')
        if (-not $configuredHome -or -not [string]::Equals($configuredHome.Matches[0].Groups[1].Value.Trim(), $runtimeHere,
                [StringComparison]::OrdinalIgnoreCase)) {
            Write-Host 'The package moved; building from the start / El paquete se movió; se compila desde el principio'
            Remove-Item -LiteralPath $build -Recurse -Force
        }
    }
    # A configuration that stopped part way wrote CMakeCache.txt but not build.ninja: it is not one,
    # and building on it can only fail ("Compiling failed" on every retry), so it configures again.
    if ((Test-Path -LiteralPath $cache -PathType Leaf) -and
        -not (Test-Path -LiteralPath (Join-Path $build 'build.ninja') -PathType Leaf)) {
        Write-Host 'The last configuration did not finish; configuring again / La configuración anterior no terminó; se configura otra vez'
        Remove-Item -LiteralPath $cache -Force
    }
    if (Test-Path -LiteralPath $cache -PathType Leaf) {
        $configured =(Get-Item -LiteralPath $cache).LastWriteTimeUtc
        $sources = (Join-Path $workspace 'runtime'), (Join-Path $workspace 'aurora-main\lib'),
            (Join-Path $workspace 'aurora-main\include')
        $changed = Get-ChildItem -LiteralPath $sources -Recurse -File |
            Where-Object { $_.LastWriteTimeUtc -gt $configured } | Select-Object -First 1
        if ($changed) {
            Write-Host "Sources changed ($($changed.Name)); configuring again / Cambió el código; se configura otra vez"
            Remove-Item -LiteralPath $cache -Force
        }
    }
    if (-not (Test-Path -LiteralPath (Join-Path $build 'CMakeCache.txt') -PathType Leaf)) {
        Write-Step 'Configuring the build' 'Configurando la compilación'
        $dependencies = Join-Path $workspace 'Dependencies'
        $prebuilt = Resolve-MkwNativePrebuiltDirectory $dependencies $toolchainBin `
            (Join-Path $workspace 'aurora-main') (Join-Path $workspace 'runtime\third_party')
        $configure = Get-MkwNativeConfigureArguments `
            -SourceDirectory (Join-Path $workspace 'runtime') -BuildDirectory $build `
            -Ninja $ninja -CCompiler $cc -CxxCompiler $cxx -ResourceCompiler $windres `
            -DependenciesDirectory $dependencies -NativePrebuiltDirectory $prebuilt `
            -AdditionalArguments @("-DMKW_TRANSLATED_COMPILE_JOBS=$translatedJobs", "-DMKW_X86_CPU_PROFILE=$cpuProfile")
        # CMake compiles small test programs, runs them and deletes them; an antivirus still scanning
        # one makes the delete fail ("could not be removed: Access denied") and stops the configuration.
        # That passes in a moment, so it tries up to three times, each time from a clean start.
        for ($try = 1; ; $try++) {
            try {
                Invoke-Checked $cmake $configure 'Configuring'
                break
            } catch {
                Remove-Item -LiteralPath $cache -Force -ErrorAction SilentlyContinue
                Remove-Item -LiteralPath (Join-Path $build 'CMakeFiles\CMakeScratch') -Recurse -Force -ErrorAction SilentlyContinue
                if ($try -ge 3) { throw }
                Write-Host 'Configuring stopped; trying again in a moment / La configuración se detuvo; se intenta otra vez en un momento'
                Start-Sleep -Seconds 5
            }
        }
    }

    Write-Step 'Compiling (the first time takes a while)' 'Compilando (la primera vez tarda un rato)'
    Invoke-Checked $cmake @('--build', $build, '--target', 'WiiCompiled', '--parallel', $globalJobs) 'Compiling'
    # Ninja keeps what earlier builds made even once it is no longer part of the game (the pieces
    # of an older version), and the folder grew with every update.
    # cleandead deletes only those; a failure here costs space, not the game.
    try { & $ninja -C $build -t cleandead | Out-Null } catch { }
} finally {
    Pop-Location
    $env:PATH = $oldPath
}

# ---------------------------------------------------------------- the game folder

Write-Step "Copying the game to Game\$($discInfo.Name)" "Copiando el juego a Game\$($discInfo.Name)"
[IO.Directory]::CreateDirectory($gameFolder) | Out-Null
Copy-Item -LiteralPath (Join-Path $build 'WiiCompiled.exe') -Destination $gameExe -Force
# New Blood's program had Second Opinion's name at first; that copy goes (if it is not running).
$oldExe = Join-Path $gameFolder 'TraumaCenterSO.exe'
if ($oldExe -ne $gameExe -and (Test-Path -LiteralPath $oldExe -PathType Leaf)) {
    Remove-Item -LiteralPath $oldExe -Force -ErrorAction SilentlyContinue
}
# The same files WiiCompiled's LocalBuild.ps1 puts next to the game.
foreach ($name in @('dxcompiler.dll','dxil.dll','libc++.dll','libpng16.dll','libunwind.dll','libz.dll','libzlib1.dll',
                    'SDL3.dll','sqlite3.dll','webgpu_dawn.dll','z.dll','noshaders.zip','dsp_coef.bin','initial_pipeline_cache.db')) {
    $file = Join-Path $build $name
    if (Test-Path -LiteralPath $file -PathType Leaf) { Copy-Item -LiteralPath $file -Destination $gameFolder -Force }
}
$redist = Join-Path $toolkit 'Redist'
if (Test-Path -LiteralPath $redist -PathType Container) {
    Get-ChildItem -LiteralPath $redist -Filter '*.dll' -File | Copy-Item -Destination $gameFolder -Force
}
foreach ($name in @('config', 'wii_bootstrap')) {
    $directory = Join-Path $build $name
    if (Test-Path -LiteralPath $directory -PathType Container) {
        Copy-Item -LiteralPath $directory -Destination $gameFolder -Recurse -Force
    }
}
Set-Content -LiteralPath $builtFrom -Value "$dolSha $packageId" -Encoding ASCII
}

# ---------------------------------------------------------------- the settings

# portable.txt next to this script makes the runtime keep its settings, saves and logs in UserData\
# instead of %LOCALAPPDATA%\WiiCompiled, which Mario Kart Wii would share.
$config = Join-Path $userData 'Config.toml'
$text = if (Test-Path -LiteralPath $config -PathType Leaf) { [IO.File]::ReadAllText($config) } else { '' }

function Set-ConfigPath([string]$Text, [string]$Key, [string]$Folder) {
    <# The settings with "Key = Folder" under [paths]. #>
    $line = "$Key = `"$($Folder.Replace('\', '\\'))`""
    $replacement = $line.Replace('$', '$$')
    if ($Text -match "(?m)^\s*$Key\s*=") {
        return [regex]::Replace($Text, "(?m)^[ \t]*$Key\s*=[^\r\n]*", $replacement)
    }
    if ($Text -match '(?m)^\[paths\]\s*$') {
        return [regex]::Replace($Text, '(?m)^\[paths\][ \t]*(?=\r?$)', "[paths]`r`n$replacement")
    }
    return ($Text.TrimEnd() + "`r`n`r`n[paths]`r`n$line`r`n").TrimStart()
}

$text = Set-ConfigPath $text 'dvd_root' $discRoot
# Where New Blood reads Second Opinion's operations. A disc that is gone leaves no line behind; one
# written by hand stays while no Second Opinion disc was chosen here.
if ($secondOpinionRoot) {
    $text = Set-ConfigPath $text 'second_opinion_root' $secondOpinionRoot
} elseif ($secondOpinionId) {
    $text = [regex]::Replace($text, '(?m)^[ \t]*second_opinion_root\s*=[^\r\n]*\r?\n?', '')
}
# UTF-8 without the byte order mark that Windows PowerShell's Set-Content would put first.
[IO.File]::WriteAllText($config, $text, (New-Object Text.UTF8Encoding $false))

Write-Host ''
Write-Host "Done / Listo: $gameExe" -ForegroundColor Green
if (-not $NoStart) {
    Start-Process -FilePath $gameExe -WorkingDirectory $gameFolder
}
