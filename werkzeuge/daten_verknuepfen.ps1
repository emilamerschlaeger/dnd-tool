# Spieldaten ueber OneDrive (E-168, Plan 56).
#
# Legt die Ordner assets, szenen, bibliothek und einstellungen nach OneDrive\dnd-daten und
# setzt an ihrer Stelle im Projekt eine Verzeichnisverknuepfung (Junction). Das Tool merkt
# davon nichts, OneDrive haelt die Daten auf allen Geraeten gleich.
#
# Erstes Geraet: verschiebt die vorhandenen Ordner nach OneDrive.
# Weiteres Geraet: OneDrive hat die Ordner schon, das Skript setzt nur die Verknuepfungen.
# Ein Projektordner mit eigenem Inhalt wird nie geloescht oder ueberschrieben, dann bricht
# das Skript mit einer Meldung ab.
#
# Aufruf in der PowerShell im Projektordner, das Tool muss geschlossen sein:
#     powershell -ExecutionPolicy Bypass -File werkzeuge\daten_verknuepfen.ps1
# Nur anzeigen, was passieren wuerde:
#     powershell -ExecutionPolicy Bypass -File werkzeuge\daten_verknuepfen.ps1 -Probe
#
# Danach im Explorer den Ordner OneDrive\dnd-daten rechts anklicken und
# "Immer auf diesem Geraet beibehalten" waehlen.

param(
    [string]$Projekt = (Split-Path -Parent $PSScriptRoot),
    [string]$Ziel = $(if ($env:OneDrive) { Join-Path $env:OneDrive "dnd-daten" } else { "" }),
    [switch]$Probe
)

$ErrorActionPreference = "Stop"
$Ordner = @("assets", "szenen", "bibliothek", "einstellungen")

function Test-Junction([string]$Pfad) {
    if (-not (Test-Path -LiteralPath $Pfad)) { return $false }
    $item = Get-Item -LiteralPath $Pfad -Force
    return [bool]($item.Attributes -band [IO.FileAttributes]::ReparsePoint)
}

function Test-NurPlatzhalter([string]$Pfad) {
    # Leer oder nur assets\.gitkeep aus Git: darf durch die Verknuepfung ersetzt werden
    $inhalt = @(Get-ChildItem -LiteralPath $Pfad -Force)
    if ($inhalt.Count -eq 0) { return $true }
    return ($inhalt.Count -eq 1 -and $inhalt[0].Name -eq ".gitkeep" -and -not $inhalt[0].PSIsContainer)
}

if (-not $Ziel) { throw "OneDrive nicht gefunden (Umgebungsvariable OneDrive fehlt)." }
if (-not (Test-Path -LiteralPath (Join-Path $Projekt "src\dnd_tool"))) {
    throw "Kein Projektordner: $Projekt"
}
$laeuft = Get-CimInstance Win32_Process -Filter "Name like 'python%'" |
    Where-Object { $_.CommandLine -match "dnd_tool" -and $_.CommandLine -notmatch "pytest" }
if ($laeuft) { throw "Das Tool laeuft noch (Prozess $($laeuft[0].ProcessId)). Bitte erst schliessen." }

Write-Output "Projekt: $Projekt"
Write-Output "OneDrive-Ziel: $Ziel"
if (-not $Probe) { New-Item -ItemType Directory -Force -Path $Ziel | Out-Null }

foreach ($name in $Ordner) {
    $hier = Join-Path $Projekt $name
    $dort = Join-Path $Ziel $name
    if (Test-Junction $hier) {
        Write-Output "${name}: schon verknuepft, nichts zu tun"
        continue
    }
    $hierDa = Test-Path -LiteralPath $hier
    $dortDa = Test-Path -LiteralPath $dort
    if ($hierDa -and $dortDa) {
        if (-not (Test-NurPlatzhalter $hier)) {
            throw "${name}: liegt im Projekt und in OneDrive, mit eigenem Inhalt hier. Bitte von Hand pruefen, nichts geaendert."
        }
        Write-Output "${name}: OneDrive hat die Daten, Platzhalter im Projekt wird ersetzt"
        if (-not $Probe) {
            $keep = Join-Path $hier ".gitkeep"
            if ((Test-Path -LiteralPath $keep) -and -not (Test-Path -LiteralPath (Join-Path $dort ".gitkeep"))) {
                Move-Item -LiteralPath $keep -Destination $dort
            }
            Remove-Item -LiteralPath $hier -Recurse -Force
        }
    } elseif ($hierDa) {
        Write-Output "${name}: wird nach OneDrive verschoben"
        if (-not $Probe) { Move-Item -LiteralPath $hier -Destination $dort }
    } elseif ($dortDa) {
        Write-Output "${name}: OneDrive hat die Daten"
    } else {
        Write-Output "${name}: neu angelegt"
        if (-not $Probe) { New-Item -ItemType Directory -Path $dort | Out-Null }
    }
    if (-not $Probe) {
        New-Item -ItemType Junction -Path $hier -Target $dort | Out-Null
        Write-Output "${name}: Verknuepfung gesetzt -> $dort"
    }
}
if ($Probe) { Write-Output "Probe: nichts geaendert." }
