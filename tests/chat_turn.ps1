# One turn of a headless Claude Code session that acts as the viewer's machine (manual E2E test).
# Usage: .\chat_turn.ps1 "message"   (the session id is kept in work\session.txt)
param([Parameter(Mandatory)][string]$Message, [string]$Folder = "izleyici")
$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$OutputEncoding = [Text.Encoding]::UTF8
$root = Split-Path $PSScriptRoot
$env:EDIT_ARACLARI_DIR = "$root\tests\work\araclar"
Set-Location "$root\tests\work\$Folder"
$idFile = "$root\tests\work\session.txt"
$cli = @("-p", "--output-format", "json", "--model", "sonnet", "--setting-sources", "project",
    "--strict-mcp-config", "--permission-mode", "acceptEdits",
    "--allowedTools", "Bash,PowerShell,Read,Write,Edit,Glob,Grep,Skill")
if (Test-Path $idFile) { $cli += @("--resume", (Get-Content $idFile)) }
$reply = $Message | claude @cli | ConvertFrom-Json
Set-Content $idFile $reply.session_id
"--- EREN: $Message"
"--- CLAUDE ($($reply.num_turns) steps):"
$reply.result
if ($reply.permission_denials) { "DENIED: " + ($reply.permission_denials.tool_name -join ", ") }
