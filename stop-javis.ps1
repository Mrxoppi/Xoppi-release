# Dung Javis OS - giet theo DUNG python cua venv nay (moi tien trinh cha/con), khong dua vao port/tieu de.
$killed = $false
# LUU Y: python cua venv chi la LAUNCHER - no re-exec Python goc lam tien trinh CON
# (con nay moi giu port). Vi vay chi loc theo COMMANDLINE, KHONG loc theo duong dan exe
# (se bo sot thang con vi exe cua no la Python goc, khong phai venv).
# Xoppi: only the server started from THIS folder (start-javis.vbs runs it by its full path), so stopping Xoppi
# never stops a Javis OS that runs beside it on the same machine.
$mainPy = Join-Path $PSScriptRoot "server\main.py"
Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue | Where-Object {
  $_.CommandLine -and $_.CommandLine.ToLower().Contains($mainPy.ToLower())
} | ForEach-Object {
  Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue
  Write-Host "  - Da tat python PID $($_.ProcessId)"
  $killed = $true
}
# Phong ho: ai dang giu port cua BAN NAY (JAVIS_PORT trong moi truong hoac .env, mac dinh 7790 cua Xoppi)
$port = $env:JAVIS_PORT
$envFile = Join-Path $PSScriptRoot ".env"
if (-not $port -and (Test-Path $envFile)) {
  $line = Get-Content $envFile -ErrorAction SilentlyContinue | Where-Object { $_ -match '^\s*JAVIS_PORT\s*=' } | Select-Object -Last 1
  if ($line) { $port = (($line -split "=", 2)[1]).Trim().Trim('"').Trim("'") }
}
if (-not $port) { $port = "7790" }
Get-NetTCPConnection -LocalPort ([int]$port) -State Listen -ErrorAction SilentlyContinue | ForEach-Object {
  Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue
  Write-Host "  - Da tat PID $($_.OwningProcess) (chu port $port)"
  $killed = $true
}
if (-not $killed) { Write-Host '  (Khong thay server nao dang chay)' }
# Stopped on purpose: tell javis-watchdog.ps1 to leave it down. start-javis.vbs removes this file right
# after its own stop step, so a restart through start-javis.vbs never leaves the watchdog silenced.
$stateDir = $env:JAVIS_STATE_DIR
if (-not $stateDir) { $stateDir = Join-Path $PSScriptRoot "server" }
try { Set-Content -Path (Join-Path $stateDir "stopped-on-purpose") -Value (Get-Date -Format s) -Encoding ASCII -ErrorAction Stop } catch { }
exit 0
