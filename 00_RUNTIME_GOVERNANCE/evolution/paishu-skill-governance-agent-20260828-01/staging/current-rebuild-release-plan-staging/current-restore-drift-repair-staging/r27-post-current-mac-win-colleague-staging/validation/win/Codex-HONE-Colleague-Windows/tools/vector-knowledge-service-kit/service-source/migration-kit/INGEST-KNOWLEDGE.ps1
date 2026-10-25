[CmdletBinding()]
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [ValidateNotNullOrEmpty()]
    [string]$KnowledgeRoot
)

$ErrorActionPreference = 'Stop'
$resolvedRoot = (Resolve-Path -LiteralPath $KnowledgeRoot).Path
if (-not (Test-Path -LiteralPath $resolvedRoot -PathType Container)) {
    throw "Knowledge root is not a directory: $KnowledgeRoot"
}

$cli = Join-Path $HOME '.local\bin\paihang-kb.ps1'
if (-not (Test-Path $cli)) {
    throw "paihang-kb is not installed. Run INSTALL-Windows.ps1 first. Expected: $cli"
}

& $cli health
if ($LASTEXITCODE -ne 0) { throw 'The localhost vector knowledge service is unavailable.' }

& $cli ingest $resolvedRoot `
    --collection paihang-global-v4-siliconflow-qwen3-text06b `
    --owner '<UserName> Knowledge Steward' `
    --access-tier internal
if ($LASTEXITCODE -ne 0) { throw 'Knowledge ingestion failed.' }

& $cli stale --overdue-days 180
if ($LASTEXITCODE -ne 0) { throw 'Governance review check failed.' }

Write-Output 'Ingestion completed. Test with:'
Write-Output "  & '$cli' search '<your question>' --top-k 5"
