
$html = Get-Content "frontend/index.html" -Raw
$js = Get-Content "frontend/js/app.js" -Raw

$ids = [regex]::Matches($html, 'id="([^"]+)"') |
    ForEach-Object { $_.Groups[1].Value }

$refs = [regex]::Matches(
    $js,
    '(?:setElementText|setResourceBadge|setSystemStatus)\(\s*"([^"]+)"'
) | ForEach-Object { $_.Groups[1].Value } | Sort-Object -Unique

$missing = @($refs | Where-Object { $_ -notin $ids })

if ($missing.Count -gt 0) {
    Write-Output "Missing HTML IDs:"
    $missing
}
else {
    Write-Output "All literal JavaScript DOM IDs exist in HTML."
}
