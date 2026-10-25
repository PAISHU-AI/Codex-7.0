[CmdletBinding()]
param(
    [ValidateRange(1, 3650)]
    [int]$RetentionDays = 14
)

$ErrorActionPreference = 'Stop'

$AppRoot = Split-Path -Parent $PSScriptRoot
$RuntimeRoot = Split-Path -Parent $AppRoot
$ConfigRoot = Join-Path $RuntimeRoot 'config'
$EnvFile = Join-Path $ConfigRoot '.env'
$BackupRoot = Join-Path $RuntimeRoot 'backups'
$ContainerName = 'paishu-vector-postgres'

if (-not (Test-Path $EnvFile)) {
    throw "PAISHU knowledge-service configuration is missing: $EnvFile"
}
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw 'Docker Desktop CLI is not available.'
}

New-Item -ItemType Directory -Force -Path $BackupRoot | Out-Null
$timestamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$temporaryPath = "/tmp/paishu_knowledge-$timestamp.dump"
$backupPath = Join-Path $BackupRoot "paishu_knowledge-$timestamp.dump"

try {
    # The command runs inside the local database container and uses its local
    # socket authentication. No database credential is copied into argv.
    & docker exec $ContainerName pg_dump -U paishu_kb -d paishu_knowledge --format=custom --file $temporaryPath
    if ($LASTEXITCODE -ne 0) { throw 'pg_dump failed.' }

    & docker exec $ContainerName pg_restore --list $temporaryPath | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'pg_restore validation failed.' }

    & docker cp "${ContainerName}:$temporaryPath" $backupPath
    if ($LASTEXITCODE -ne 0) { throw 'docker cp failed while retrieving the verified backup.' }
}
finally {
    & docker exec $ContainerName rm -f $temporaryPath 2>$null | Out-Null
}

Get-ChildItem -Path $BackupRoot -Filter '*.dump' -File |
    Sort-Object LastWriteTime -Descending |
    Select-Object -Skip $RetentionDays |
    Remove-Item -Force

Write-Output "Verified local backup created: $backupPath"
