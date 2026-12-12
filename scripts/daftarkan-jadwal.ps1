param(
  [int]$IntervalMinutes = 5,
  [string]$TaskName = 'openlecturer-autopost'
)

$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
$runner = Join-Path $root 'scripts\jalankan.cmd'

if (-not (Test-Path $runner)) { throw "Tidak menemukan $runner" }
if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
  throw 'node tidak ada di PATH. Install Node.js lalu buka ulang PowerShell.'
}
if ($IntervalMinutes -lt 1) { throw 'IntervalMinutes minimal 1' }

# Jalankan lewat cmd wrapper supaya output tersimpan di .logs\run.log
schtasks.exe /Create /TN $TaskName /TR "`"$runner`"" /SC MINUTE /MO $IntervalMinutes /F | Out-Null
if ($LASTEXITCODE -ne 0) { throw "schtasks gagal (kode $LASTEXITCODE)" }

Write-Host "[ok] Tugas '$TaskName' aktif, jalan setiap $IntervalMinutes menit."
Write-Host "     log   : $(Join-Path $root '.logs\run.log')"
Write-Host "     uji   : schtasks /Run /TN $TaskName"
Write-Host "     hapus : scripts\hapus-jadwal.ps1"
Write-Host ''
Write-Host 'Catatan: tugas hanya berjalan saat PC menyala dan Anda login.'
