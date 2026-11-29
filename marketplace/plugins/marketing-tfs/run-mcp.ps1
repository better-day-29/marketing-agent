$ErrorActionPreference = 'Stop'
$protocolEncoding = New-Object System.Text.UTF8Encoding($false)
[Console]::InputEncoding = $protocolEncoding
[Console]::OutputEncoding = $protocolEncoding
$pythonRuntime = Join-Path $env:USERPROFILE '.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
if (!(Test-Path -LiteralPath $pythonRuntime)) {
    $pythonRuntime = (Get-Command python -ErrorAction Stop).Source
}
& $pythonRuntime -X utf8 -B (Join-Path $PSScriptRoot 'server.py')
exit $LASTEXITCODE
