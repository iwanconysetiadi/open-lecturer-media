param([string]$TaskName = 'openlecturer-autopost')

$existing = schtasks.exe /Query /TN $TaskName 2>$null
if ($LASTEXITCODE -ne 0) {
  Write-Host "[i] Tugas '$TaskName' memang belum terdaftar."
  return
}

schtasks.exe /Delete /TN $TaskName /F | Out-Null
if ($LASTEXITCODE -eq 0) { Write-Host "[ok] Tugas '$TaskName' dihapus." }
else { Write-Host "[x] Gagal menghapus tugas (kode $LASTEXITCODE). Coba jalankan PowerShell sebagai Administrator." }
