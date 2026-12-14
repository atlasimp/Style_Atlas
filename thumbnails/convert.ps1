# Style Atlas - thumbnail converter (Windows PowerShell + ImageMagick)
# Converts every .png/.webp/.jpg/.jpeg in this folder to a small, clean JPEG thumbnail.
#   powershell -ExecutionPolicy Bypass -File .\convert.ps1                 # 256 px, quality 90, overwrite
#   powershell -ExecutionPolicy Bypass -File .\convert.ps1 -Size 320 -Quality 85
#   powershell -ExecutionPolicy Bypass -File .\convert.ps1 -Keep            # write copies into .\converted\
param(
    [int]$Size = 256,        # longest side in pixels
    [int]$Quality = 90,      # JPEG quality (85-92 is a good range)
    [switch]$Keep            # keep the originals, write into .\converted\
)

if (-not (Get-Command magick -ErrorAction SilentlyContinue)) {
    Write-Host "ImageMagick not found. Install it from https://imagemagick.org and reopen PowerShell." -ForegroundColor Red
    exit 1
}
$outDir = if ($Keep) { Join-Path $PSScriptRoot "converted" } else { $PSScriptRoot }
if ($Keep) { New-Item -ItemType Directory -Force -Path $outDir | Out-Null }

Get-ChildItem -Path $PSScriptRoot -File | Where-Object { $_.Extension -match '^\.(png|webp|jpe?g)$' } | ForEach-Object {
    $target = Join-Path $outDir ($_.BaseName + ".jpg")
    $tmp = "$target.tmp.jpg"
    magick $_.FullName `
        -background white -alpha remove -alpha off `
        -filter Lanczos -resize "${Size}x${Size}>" `
        -unsharp 0x0.6+0.6+0.02 `
        -strip -interlace JPEG -sampling-factor 4:2:0 `
        -quality $Quality `
        $tmp
    if ($LASTEXITCODE -eq 0) {
        Move-Item -Force $tmp $target
        if (-not $Keep -and $_.Extension -ne ".jpg") { Remove-Item $_.FullName }
        Write-Host "OK : $($_.Name) -> $([System.IO.Path]::GetFileName($target))"
    } else {
        Write-Host "FAILED : $($_.Name)" -ForegroundColor Yellow
        Remove-Item -ErrorAction SilentlyContinue $tmp
    }
}
