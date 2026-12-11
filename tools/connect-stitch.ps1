# Run locally in PowerShell with the same Windows account that runs Codex.
$ErrorActionPreference = 'Stop'
$configDir = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $env:USERPROFILE '.codex' }
$configPath = Join-Path $configDir 'config.toml'
$configText = if (Test-Path -LiteralPath $configPath) { [IO.File]::ReadAllText($configPath) } else { '' }
$server = @'
[mcp_servers.stitch]
url = "https://stitch.googleapis.com/mcp"
env_http_headers = { "X-Goog-Api-Key" = "STITCH_API_KEY" }
'@
if ($configText -match '(?m)^\s*\[mcp_servers\.stitch(?:\.|\])' -and !$configText.Contains($server)) {
    throw "Existing Stitch configuration in $configPath. Review it before changing it."
}
$key = [Environment]::GetEnvironmentVariable('STITCH_API_KEY', 'User')
if (!$key) {
    $secret = Read-Host 'Stitch API key (hidden)' -AsSecureString
    $key = [Net.NetworkCredential]::new('', $secret).Password
    if ([string]::IsNullOrWhiteSpace($key)) { throw 'A Stitch API key is required.' }
    [Environment]::SetEnvironmentVariable('STITCH_API_KEY', $key, 'User')
}
if (!$configText.Contains($server)) {
    [IO.Directory]::CreateDirectory($configDir) | Out-Null
    [IO.File]::AppendAllText($configPath, "`n$server`n", [Text.UTF8Encoding]::new($false))
}
Write-Host 'Stitch MCP configured. Fully restart your local Codex client to load it.'
Write-Host 'To verify access, request get_project for projects/11335850609261977837.'
