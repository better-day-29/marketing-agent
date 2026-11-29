param([ValidateSet('Codex','ClaudeCode','ClaudeDesktop','All')][string]$Target='Codex')
$ErrorActionPreference = 'Stop'
$utf8Writer = New-Object System.Text.UTF8Encoding($false)
$marketSource = Join-Path $PSScriptRoot 'marketplace'
$pluginSource = Join-Path $marketSource 'plugins/marketing-tfs'
$pluginVersion = (Get-Content -Raw -LiteralPath (Join-Path $pluginSource '.codex-plugin/plugin.json') | ConvertFrom-Json).version
$pythonRuntime = Join-Path $env:USERPROFILE '.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
if (!(Test-Path -LiteralPath $pythonRuntime)) { $pythonRuntime = (Get-Command python -ErrorAction Stop).Source }
& $pythonRuntime -X utf8 -B -c "import sys; assert sys.version_info >= (3,10)"
if ($LASTEXITCODE -ne 0) { throw 'Python 3.10+ is required. Install Python or the Codex runtime, then retry.' }

function Write-JsonFile($Path,$Value) { [IO.File]::WriteAllText($Path,($Value | ConvertTo-Json -Depth 30),$utf8Writer) }
function Copy-PluginTo($Destination) {
    New-Item -ItemType Directory -Path $Destination -Force | Out-Null
    Get-ChildItem -Force -LiteralPath $pluginSource | Copy-Item -Destination $Destination -Recurse -Force
}
function Resolve-Codex {
    $lookup = Get-Command codex -ErrorAction SilentlyContinue
    if ($lookup) { return $lookup.Source }
    $package = Get-AppxPackage -Name 'OpenAI.Codex' -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($package) {
        $candidate = Join-Path $package.InstallLocation 'app/resources/codex.exe'
        if (Test-Path -LiteralPath $candidate) { return $candidate }
    }
    throw 'Codex CLI not found. Install/update Codex first.'
}

if ($Target -in @('Codex','All')) {
    $codexCommand = Resolve-Codex
    $userCodexRoot = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $env:USERPROFILE '.codex' }
    $marketRoot = Join-Path $userCodexRoot 'local-marketplaces/marketing-studio'
    Copy-PluginTo (Join-Path $marketRoot 'plugins/marketing-tfs')
    $marketFile = Join-Path $marketRoot '.agents/plugins/marketplace.json'
    New-Item -ItemType Directory -Path (Split-Path $marketFile) -Force | Out-Null
    if (Test-Path -LiteralPath $marketFile) { $market = Get-Content -Raw -LiteralPath $marketFile | ConvertFrom-Json }
    else { $market = [PSCustomObject]@{name='personal-marketing';plugins=@()} }
    $entry = [PSCustomObject]@{name='marketing-tfs';source=@{source='local';path='./plugins/marketing-tfs'};policy=@{installation='AVAILABLE';authentication='ON_USE'};category='Productivity'}
    $market.plugins = @($market.plugins | Where-Object {$_.name -ne 'marketing-tfs'}) + @($entry)
    Write-JsonFile $marketFile $market
    & $codexCommand plugin marketplace add $marketRoot --json
    if ($LASTEXITCODE -ne 0) { throw 'Codex marketplace registration failed.' }
    & $codexCommand plugin add marketing-tfs@personal-marketing --json
    if ($LASTEXITCODE -ne 0) { throw 'Codex installation failed. Close active app instances and retry.' }
    & $codexCommand features enable enable_mcp_apps
    if ($LASTEXITCODE -ne 0) { throw 'Could not enable native MCP Apps UI.' }
    Write-Output "Codex: Marketing TFs $pluginVersion installed. Reopen the app/chat."
}

if ($Target -in @('ClaudeCode','All')) {
    $claudeCommand = (Get-Command claude -ErrorAction Stop).Source
    $marketRoot = Join-Path $env:USERPROFILE '.claude/local-marketplaces/marketing-tfs'
    Copy-PluginTo (Join-Path $marketRoot 'plugins/marketing-tfs')
    $manifestFolder = Join-Path $marketRoot '.claude-plugin'
    New-Item -ItemType Directory -Path $manifestFolder -Force | Out-Null
    Copy-Item -LiteralPath (Join-Path $marketSource '.claude-plugin/marketplace.json') -Destination $manifestFolder -Force
    & $claudeCommand plugin marketplace add $marketRoot --scope user
    if ($LASTEXITCODE -ne 0) { throw 'Claude Code marketplace registration failed.' }
    & $claudeCommand plugin install marketing-tfs@marketing-tfs-local --scope user
    if ($LASTEXITCODE -ne 0) { throw 'Claude Code installation failed.' }
    Write-Output "Claude Code: Marketing TFs $pluginVersion installed. Start a new session."
}

if ($Target -in @('ClaudeDesktop','All')) {
    if (!$env:APPDATA -or !$env:LOCALAPPDATA) { throw 'Windows app-data locations are unavailable.' }
    $desktopPlugin = Join-Path $env:LOCALAPPDATA ('MarketingTFs/plugin/'+$pluginVersion)
    Copy-PluginTo $desktopPlugin
    $configFolder = Join-Path $env:APPDATA 'Claude'
    New-Item -ItemType Directory -Path $configFolder -Force | Out-Null
    $configPath = Join-Path $configFolder 'claude_desktop_config.json'
    if (Test-Path -LiteralPath $configPath) {
        $settings = Get-Content -Raw -LiteralPath $configPath | ConvertFrom-Json
        Copy-Item -LiteralPath $configPath -Destination ($configPath+'.before-marketing-tfs.bak') -Force
    } else { $settings = [PSCustomObject]@{} }
    if (!$settings.mcpServers) { $settings | Add-Member -NotePropertyName mcpServers -NotePropertyValue ([PSCustomObject]@{}) -Force }
    $server = [PSCustomObject]@{command='powershell.exe';args=@('-NoProfile','-ExecutionPolicy','Bypass','-File',(Join-Path $desktopPlugin 'run-mcp.ps1'))}
    $settings.mcpServers | Add-Member -NotePropertyName 'marketing-tfs' -NotePropertyValue $server -Force
    Write-JsonFile $configPath $settings
    Write-Output "Claude Desktop: local MCP registered for Marketing TFs $pluginVersion. Fully quit and reopen Claude Desktop."
    Write-Output 'Existing servers were preserved; a prior config backup stays beside the user config, outside the plugin.'
}
