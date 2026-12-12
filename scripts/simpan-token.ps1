param(
  [string]$Key = 'INSTAGRAM_ACCESS_TOKEN',
  [string]$EnvFile = ''
)

$ErrorActionPreference = 'Stop'

if (-not $EnvFile) {
  $EnvFile = Join-Path (Split-Path -Parent $PSScriptRoot) '.env'
}
if (-not (Test-Path $EnvFile)) { throw "Tidak menemukan $EnvFile" }

$token = (Get-Clipboard -Raw)
if ($null -eq $token) { throw 'Clipboard kosong.' }
$token = $token.Trim()

if ($token.Length -lt 50) {
  throw "Clipboard hanya berisi $($token.Length) karakter. Salin token dari dashboard dulu (panjangnya ratusan karakter)."
}
if ($token -match '\s') {
  throw 'Token mengandung spasi/baris baru. Pastikan yang tersalin hanya tokennya, tanpa teks lain.'
}

$lines = @(Get-Content -Path $EnvFile)
$found = $false
$out = foreach ($line in $lines) {
  if ($line -match "^$Key=") {
    $found = $true
    "$Key=$token"
  } else {
    $line
  }
}
if (-not $found) { $out = @($out) + "$Key=$token" }

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllLines($EnvFile, $out, $utf8NoBom)

Write-Host "[ok] $Key tersimpan ($($token.Length) karakter)"
Write-Host "     tiga huruf pertama: $($token.Substring(0,3))..."
