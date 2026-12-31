# Hermes 지식 창고 연결: inputs\vault -> 문서\모닝리빙_세컨브레인 (바로가기/정션, 원본은 그대로)
$ErrorActionPreference = "Stop"
$base = $env:USERPROFILE
$vaultSrc = Join-Path $base "Documents\모닝리빙_세컨브레인"
if (-not (Test-Path $vaultSrc)) { throw "볼트 폴더를 찾을 수 없습니다: $vaultSrc" }

$inputs = Join-Path $base "inputs"
foreach ($d in "manuals", "rfp_specs", "lectures", "contracts") {
    New-Item -ItemType Directory -Force -Path (Join-Path $inputs $d) | Out-Null
}
New-Item -ItemType Directory -Force -Path (Join-Path $base "projects") | Out-Null

$link = Join-Path $inputs "vault"
if (Test-Path $link) {
    Write-Host "이미 연결되어 있습니다: $link"
} else {
    New-Item -ItemType Junction -Path $link -Target $vaultSrc | Out-Null
    Write-Host "연결 완료: $link -> $vaultSrc"
}

Write-Host "`n[inputs 폴더 구성]"
Get-ChildItem $inputs | Select-Object Name, LinkType, Target | Format-Table -AutoSize
Write-Host "[vault 안의 항목 일부]"
Get-ChildItem $link | Select-Object -First 15 | ForEach-Object { "  " + $_.Name }
