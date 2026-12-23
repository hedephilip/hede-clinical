<#
Assemble the six recorded takes of the 2:00 Hede demo into one 1280x720 MP4.

Takes expected in -Dir (default: Videos\Captures, where Xbox Game Bar saves):
  T1.mp4  0:00-0:55  home -> newborn 5 days -> question -> "none" -> PINK -> decision record -> Copy -> trace
  T2.mp4  0:55-1:10  #demo=unknown  (cannot tell)
  T3.mp4  1:10-1:22  #demo=unimplemented  (refused)
  T4.mp4  1:22-1:40  Wi-Fi off -> reload -> chip -> "none" -> PINK
  T5.png  1:40-1:52  deck slide 6 (metrics) still, or T5.mp4 of the same screen
  T6.png  1:52-2:00  closing slide still, or T6.mp4

Each take is trimmed to its slot, scaled and letterboxed to 1280x720, and joined
by stream copy. A take shorter than its slot stops the script and names the
shortfall. Optionally lays a voice file over the whole 2:00.

    .\tools\assemble_demo.ps1
    .\tools\assemble_demo.ps1 -Dir C:\Users\me\Videos\Captures -Voice .\voice.m4a
#>
param(
  [string]$Dir = "$HOME\Videos\Captures",
  [string]$Out = "$HOME\Videos\Hede_demo_2min.mp4",
  [string]$Voice = "",
  [int[]]$Seconds = @(55, 15, 12, 18, 12, 8)
)

$ErrorActionPreference = "Stop"
$all = 0; foreach ($n in $Seconds) { $all += $n }
if ($all -ne 120) { throw "slots add to $all, not 120" }
if (-not (Test-Path $Dir)) { throw "take folder not found: $Dir" }

$ff = (Get-Command ffmpeg -ErrorAction Stop).Source
$fp = (Get-Command ffprobe -ErrorAction Stop).Source
$tmp = Join-Path ([System.IO.Path]::GetTempPath()) ("hede-demo-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $tmp | Out-Null

function Get-Duration([string]$Path) {
  return [double](& $fp -v error -show_entries format=duration -of csv=p=0 $Path)
}

$list = Join-Path $tmp "list.txt"
$lines = @()
for ($i = 0; $i -lt 6; $i++) {
  $n = $i + 1
  $slot = $Seconds[$i]
  $f = Get-ChildItem -Path $Dir -Filter "T$n.*" -File |
       Where-Object { $_.Extension -in ".mp4", ".png", ".jpg", ".jpeg" } |
       Select-Object -First 1
  if (-not $f) { throw "missing take T$n (looked for T$n.mp4 or T$n.png in $Dir)" }

  $vf = "scale=1280:720:force_original_aspect_ratio=decrease," +
        "pad=1280:720:(ow-iw)/2:(oh-ih)/2:color=0x16221c,fps=30,format=yuv420p"
  $part = Join-Path $tmp "part_$n.mp4"

  if ($f.Extension -eq ".mp4") {
    $d = Get-Duration $f.FullName
    if ($d -lt $slot) {
      throw ("T{0} is {1:n1}s, needs {2}s. Re-record it {3:n1}s longer." -f $n, $d, $slot, ($slot - $d))
    }
    & $ff -y -loglevel error -i $f.FullName -t $slot -an -vf $vf -c:v libx264 -preset medium -crf 20 $part
  } else {
    & $ff -y -loglevel error -loop 1 -t $slot -i $f.FullName -an -vf $vf -c:v libx264 -preset medium -crf 20 $part
  }
  if ($LASTEXITCODE -ne 0) { throw "ffmpeg failed on T$n" }
  $lines += "file '" + ($part -replace "\\", "/") + "'"
  Write-Host ("T{0}  {1,3}s  ok" -f $n, $slot)
}

Set-Content -Path $list -Value $lines -Encoding ASCII
$silent = Join-Path $tmp "silent.mp4"
& $ff -y -loglevel error -f concat -safe 0 -i $list -c copy $silent
if ($LASTEXITCODE -ne 0) { throw "concat failed" }

$outDir = Split-Path -Parent $Out
if ($outDir -and -not (Test-Path $outDir)) { New-Item -ItemType Directory -Path $outDir | Out-Null }

if ($Voice) {
  if (-not (Test-Path $Voice)) { throw "voice file not found: $Voice" }
  $vd = Get-Duration $Voice
  Write-Host ("voice {0:n1}s" -f $vd)
  if ($vd -gt 120.2) { Write-Host ("WARNING: voice is {0:n1}s, longer than the 2:00 video; it will be cut at 2:00" -f $vd) }
  & $ff -y -loglevel error -i $silent -i $Voice -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -af "apad" -t 120 $Out
  if ($LASTEXITCODE -ne 0) { throw "mux with voice failed" }
} else {
  Copy-Item $silent $Out -Force
}

$final = Get-Duration $Out
Remove-Item -Recurse -Force $tmp
Write-Host ("wrote {0}  {1:n1}s" -f $Out, $final)
if ($final -gt 120.5) { Write-Host "WARNING: longer than 2:00 — trim in the editor before uploading." }
