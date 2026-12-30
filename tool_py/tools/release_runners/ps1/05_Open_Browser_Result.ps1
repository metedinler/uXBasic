param(
    [Parameter(Mandatory=$true)][string]$WebDir,
    [int]$Port = 8765
)
$dir = (Resolve-Path $WebDir).Path
$html = Join-Path $dir "index.html"
if (-not (Test-Path $html)) { throw "index.html yok: $html" }
$py = Get-Command python -ErrorAction SilentlyContinue
if ($py) {
    Start-Process -FilePath $py.Source -ArgumentList @("-m", "http.server", "$Port") -WorkingDirectory $dir -WindowStyle Minimized | Out-Null
    Start-Sleep -Milliseconds 800
    Start-Process "http://localhost:$Port/index.html" | Out-Null
} else {
    Start-Process $html | Out-Null
}
