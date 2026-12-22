# ============================================================
# Xoppi (Tamratdoi studio) - one-line install for Windows, no red SmartScreen screen
#
#   $env:XOPPI_SETUP_URL = "<address of XoppiSetup.exe>"; irm <address of this file> | iex
#
# Downloads XoppiSetup.exe and opens its wizard. Xoppi has no public download page yet, so the
# address comes from XOPPI_SETUP_URL; without it the script says so and stops.
# Why this avoids "Windows protected your PC": SmartScreen checks files the BROWSER saved
# (they carry a "downloaded from the Internet" mark) and the .exe is not code-signed yet.
# A file PowerShell downloads itself carries no such mark. Claude Code, Antigravity and Grok
# install the same way. Once the .exe is signed (desktop-installers.yml, WINDOWS_CERT_*), the
# normal download stops warning too and this script stays as a shortcut.
#
# Everything runs inside & { } so nothing leaks into the person's PowerShell session.
# ASCII only: Windows PowerShell 5.1 reads text without BOM in the ANSI codepage.
# ============================================================
& {
  $ErrorActionPreference = "Stop"
  $ProgressPreference = "SilentlyContinue"   # the PS 5.1 progress bar makes downloads 10x slower
  [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
  $url = "$env:XOPPI_SETUP_URL"
  if (-not $url) {
    Write-Host "  Xoppi chua co trang tai cong khai. Dat XOPPI_SETUP_URL roi chay lai." -ForegroundColor Yellow
    Write-Host "  (No public download yet: set XOPPI_SETUP_URL and run again.)" -ForegroundColor Yellow
    return
  }
  $out = Join-Path $env:TEMP "XoppiSetup.exe"
  Write-Host ""
  Write-Host "  Xoppi: dang tai bo cai... (downloading the installer)" -ForegroundColor Cyan
  try {
    Invoke-WebRequest -Uri $url -OutFile $out -UseBasicParsing
  } catch {
    Write-Host "  Khong tai duoc bo cai: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "  Kiem tra mang Internet roi chay lai lenh." -ForegroundColor Red
    return
  }
  Write-Host "  Da tai xong, dang mo trinh cai dat Xoppi... (opening the setup wizard)" -ForegroundColor Green
  Start-Process -FilePath $out
  # The rest happens inside the Xoppi Setup window, progress included. Say so, or people keep
  # watching this console and think the install is stuck.
  Write-Host "  Moi thu tiep theo hien trong cua so Xoppi Setup. Co the dong cua so nay." -ForegroundColor Cyan
  Write-Host "  (Everything else shows in the Xoppi Setup window. You can close this one.)" -ForegroundColor Cyan
}
