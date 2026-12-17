# DIE Self installer for Windows PowerShell 5+ / PowerShell 7 (no extra modules).
#   .\install.ps1            install or update      .\install.ps1 -DryRun     show changes only
#   .\install.ps1 -Uninstall remove only the DIE Self blocks, the hook and the skill copy
param([switch]$DryRun, [switch]$Uninstall)
$ErrorActionPreference = 'Stop'
$Src  = Join-Path $PSScriptRoot 'skills\die-self'
$Home_ = $HOME
$Dest = Join-Path $Home_ '.die-self'
$Begin = '<!-- BEGIN DIE-SELF (managed by install.ps1; remove with -Uninstall) -->'
$End = '<!-- END DIE-SELF -->'
$Stamp = Get-Date -Format 'yyyyMMddHHmmss'
if (-not (Test-Path (Join-Path $Src 'SKILL.md'))) { Write-Output 'SKILL.md not found next to this script: nothing changed'; exit 3 }

function Remove-Block([string]$text) { return [regex]::Replace($text, '(?s)\r?\n?<!-- BEGIN DIE-SELF.*?<!-- END DIE-SELF -->\r?\n?', "`n").TrimEnd() }
function Get-Core {
  $raw = Get-Content -Raw (Join-Path $Src 'SKILL.md')
  $body = ($raw -split "(?m)^---\s*$", 3)[2].Trim()
  $body = $body.Replace('`SELF.md`', "``$Dest\SELF.md``").Replace('`modules/`', "``$Dest\modules\``").Replace('`references/`', "``$Dest\references\``").Replace('`c/`', "``$Dest\c\``")
  return "$Begin`n$body`n$End"
}
function Set-File($f, [switch]$Remove) {
  if ($Remove -and -not (Test-Path $f)) { return }
  if ($DryRun) { Write-Output ("would " + ($(if ($Remove) {'remove the block from '} else {'add the core to '})) + $f); return }
  $text = ''
  if (Test-Path $f) { Copy-Item $f "$f.die-self.bak.$Stamp"; $text = Remove-Block (Get-Content -Raw $f) }
  else { New-Item -ItemType Directory -Force -Path (Split-Path $f) | Out-Null }
  if (-not $Remove) { $text = ($(if ($text) { "$text`n`n" } else { '' })) + (Get-Core) }
  Set-Content -Path $f -Value $text -Encoding UTF8
  Write-Output ($(if ($Remove) {"block removed from $f"} else {"core added to $f"}))
}
function Set-Hook([bool]$add) {
  $s = Join-Path $Home_ '.claude\settings.json'
  if ($DryRun) { Write-Output "would update the SessionStart hook in $s"; return }
  $data = [ordered]@{}
  if (Test-Path $s) { Copy-Item $s "$s.die-self.bak.$Stamp"; $j = Get-Content -Raw $s; if ($j.Trim()) { $data = $j | ConvertFrom-Json } }
  if (-not $data.hooks) { $data | Add-Member -Force -NotePropertyName hooks -NotePropertyValue ([pscustomobject]@{}) }
  $list = @($data.hooks.SessionStart | Where-Object { $_ -and (($_ | ConvertTo-Json -Depth 8) -notmatch 'die-self') })
  if ($add) { $list += [pscustomobject]@{ hooks = @([pscustomobject]@{ type = 'command'; command = "type `"$Dest\SELF.md`" 2>nul & rem die-self" }) } }
  $data.hooks | Add-Member -Force -NotePropertyName SessionStart -NotePropertyValue $list
  $data | ConvertTo-Json -Depth 10 | Set-Content -Path $s -Encoding UTF8
  Write-Output "SessionStart hook updated in $s"
}
$files = @()
if (Test-Path (Join-Path $Home_ '.claude')) { $files += (Join-Path $Home_ '.claude\CLAUDE.md') }
if (Test-Path (Join-Path $Home_ '.codex'))  { $files += (Join-Path $Home_ '.codex\AGENTS.md') }
if (Test-Path (Join-Path $Home_ '.gemini')) { $files += (Join-Path $Home_ '.gemini\GEMINI.md') }
if ($Uninstall) {
  foreach ($f in $files) { if ((Test-Path $f) -and ((Get-Content -Raw $f) -match 'BEGIN DIE-SELF')) { Set-File $f -Remove } }
  if (Test-Path (Join-Path $Home_ '.claude\settings.json')) { Set-Hook $false }
  if (-not $DryRun) { Remove-Item -Recurse -Force -ErrorAction SilentlyContinue (Join-Path $Home_ '.claude\skills\die-self') }
  Write-Output "DIE Self removed. Your self-file stays in $Dest."; exit 0
}
if (-not $DryRun) {
  New-Item -ItemType Directory -Force -Path $Dest | Out-Null
  foreach ($d in 'modules','references','templates','c','py') { $p = Join-Path $Src $d; if (Test-Path $p) { Remove-Item -Recurse -Force -ErrorAction SilentlyContinue (Join-Path $Dest $d); Copy-Item -Recurse $p (Join-Path $Dest $d) } }
  Copy-Item (Join-Path $Src 'SKILL.md') (Join-Path $Dest 'SKILL.md') -Force
  if (-not (Test-Path (Join-Path $Dest 'SELF.md'))) { Copy-Item (Join-Path $Src 'templates\SELF.md') (Join-Path $Dest 'SELF.md') }
  if (Test-Path (Join-Path $Home_ '.claude')) { $k = Join-Path $Home_ '.claude\skills'; New-Item -ItemType Directory -Force -Path $k | Out-Null; Remove-Item -Recurse -Force -ErrorAction SilentlyContinue (Join-Path $k 'die-self'); Copy-Item -Recurse $Src (Join-Path $k 'die-self') }
}
foreach ($f in $files) { Set-File $f }
if (Test-Path (Join-Path $Home_ '.claude')) { Set-Hook $true }
Write-Output 'Done. Open your AI tool as usual: the core is on from the first message.'
