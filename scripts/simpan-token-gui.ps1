param(
  [string]$Key = 'THREADS_ACCESS_TOKEN',
  [string]$EnvFile = ''
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName Microsoft.VisualBasic

if (-not $EnvFile) {
  $EnvFile = Join-Path (Split-Path -Parent $PSScriptRoot) '.env'
}
if (-not (Test-Path $EnvFile)) { throw "Tidak menemukan $EnvFile" }

$token = [Microsoft.VisualBasic.Interaction]::InputBox(
  "Tempel token di kotak ini, lalu klik OK.`n`nToken Threads panjang (biasanya diawali THAA).",
  "Simpan $Key",
  ''
)

if ([string]::IsNullOrWhiteSpace($token)) {
  Write-Host '[i] Dibatalkan, tidak ada yang diubah.'
  return
}

$token = $token.Trim()
if ($token.Length -lt 100 -or $token -match '\s') {
  [Microsoft.VisualBasic.Interaction]::MsgBox(
    "Yang ditempel hanya $($token.Length) karakter. Token yang benar panjangnya ratusan karakter tanpa spasi.",
    'OKOnly', 'Token tidak valid'
  ) | Out-Null
  return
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
Write-Host "     awal: $($token.Substring(0,4))..."
[Microsoft.VisualBasic.Interaction]::MsgBox(
  "Token tersimpan. Kembali ke chat dan bilang 'token'.",
  'OKOnly', 'Berhasil'
) | Out-Null
