$root = if ($PSScriptRoot) { $PSScriptRoot } else { (Get-Location).Path }
$utf8 = New-Object System.Text.UTF8Encoding $false
$outDir = Split-Path $root -Parent
Add-Type -AssemblyName System.Web.Extensions
$map = (New-Object System.Web.Script.Serialization.JavaScriptSerializer).DeserializeObject(
    [IO.File]::ReadAllText((Join-Path $root "terms_map.json"), $utf8)
)
$pairs = $map.Keys | ForEach-Object { [pscustomobject]@{ From = $_; To = $map[$_] } } |
    Sort-Object { $_.From.Length } -Descending

function Replace-Text([string]$text) {
    foreach ($p in $pairs) {
        $pattern = "(?<![A-Za-z0-9])$([regex]::Escape($p.From))(?![A-Za-z0-9])"
        $text = [regex]::Replace($text, $pattern, $p.To.Replace('$', '$$'))
    }
    $text
}

Get-ChildItem $outDir -File | ForEach-Object {
    $text = Replace-Text ([IO.File]::ReadAllText($_.FullName, $utf8))
    [IO.File]::WriteAllText($_.FullName, $text, $utf8)
}
