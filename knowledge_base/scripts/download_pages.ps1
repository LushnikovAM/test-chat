$root = if ($PSScriptRoot) { $PSScriptRoot } else { (Get-Location).Path }
$utf8 = New-Object System.Text.UTF8Encoding $false
$outDir = Split-Path $root -Parent
$ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
New-Item -ItemType Directory -Force -Path $outDir | Out-Null
Get-ChildItem $outDir -File | Remove-Item -Force
Add-Type -AssemblyName System.Web
$urlsFile = Join-Path $root "urls.txt"

function Get-PlainText([string]$html) {
    $html = [regex]::Replace($html, '(?is)<(script|style|noscript|svg|figure|figcaption)[^>]*>.*?</\1>', '')
    $html = [regex]::Replace($html, '(?i)<br\s*/?>', "`n")
    $html = [regex]::Replace($html, '(?i)</(p|div|h[1-6]|li|tr|table|blockquote)>', "`n")
    $html = [regex]::Replace($html, '<[^>]+>', '')
    $html = [System.Web.HttpUtility]::HtmlDecode($html)
    $html = [regex]::Replace($html, '[ \t]+\n', "`n")
    $html = [regex]::Replace($html, '\n{3,}', "`n`n")
    $html.Trim() + "`n"
}

$i = 0
Get-Content $urlsFile | Where-Object { $_.Trim() } | ForEach-Object {
    $i++
    $page = [uri]::UnescapeDataString(($_.Trim() -split '/wiki/')[-1])
    $api = "https://warhammer40k.fandom.com/api.php?action=parse&page=$([uri]::EscapeDataString($page))&prop=text&redirects=1&format=json&formatversion=2"
    $json = (Invoke-WebRequest -Uri $api -UseBasicParsing -UserAgent $ua).Content | ConvertFrom-Json
    $title = $json.parse.title
    $text = Get-PlainText $json.parse.text
    $name = "{0:D2}_{1}.md" -f $i, (($title -replace "[\\/:*?`"<>|']", "") -replace "\s+", "_")
    [IO.File]::WriteAllText((Join-Path $outDir $name), "# $title`n`n$text", $utf8)
    Write-Host ("OK {0} {1}" -f $name, $text.Length)
    Start-Sleep -Milliseconds 300
}
