[CmdletBinding()]
param(
    [switch]$Apply,
    [switch]$DownloadModel,
    [switch]$ReplaceExistingSkills
)

$ErrorActionPreference = 'Stop'

function Fail([string]$Message) {
    throw "ERROR: $Message"
}

function New-HexSecret([int]$Bytes) {
    $buffer = New-Object byte[] $Bytes
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    try {
        $rng.GetBytes($buffer)
    }
    finally {
        $rng.Dispose()
    }
    return ([System.BitConverter]::ToString($buffer)).Replace('-', '').ToLowerInvariant()
}

if ($env:OS -ne 'Windows_NT') { Fail 'This installer supports Windows only.' }

$KitRoot = $PSScriptRoot
$ServiceSource = Join-Path $KitRoot 'service-source'
if (-not (Test-Path (Join-Path $ServiceSource 'pyproject.toml'))) {
    Fail "Service source is missing: $ServiceSource"
}

$pythonLauncher = Get-Command py.exe -ErrorAction SilentlyContinue
if (-not $pythonLauncher) {
    Fail 'Python Launcher was not found. Install Python 3.12, reopen PowerShell, and rerun.'
}
& py.exe -3.12 --version | Out-Null
if ($LASTEXITCODE -ne 0) { Fail 'Python 3.12 is required.' }

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Fail 'Docker Desktop is required. Install and start Docker Desktop with its Linux containers / WSL2 backend, then rerun.'
}
& docker info --format '{{.OSType}}' | Out-Null
if ($LASTEXITCODE -ne 0) { Fail 'Docker Desktop is not running or is not ready.' }
$dockerOsType = (& docker info --format '{{.OSType}}').Trim()
if ($dockerOsType -ne 'linux') { Fail 'Docker Desktop must use Linux containers for the pgvector image.' }

$RuntimeRoot = Join-Path $env:LOCALAPPDATA '<UserName>\knowledge-service'
$AppRoot = Join-Path $RuntimeRoot 'app'
$ConfigRoot = Join-Path $RuntimeRoot 'config'
$LogsRoot = Join-Path $RuntimeRoot 'logs'
$EnvFile = Join-Path $ConfigRoot '.env'
$ComposeFile = Join-Path $ConfigRoot 'compose.yaml'
$Venv = Join-Path $RuntimeRoot 'venv'
$VenvPython = Join-Path $Venv 'Scripts\python.exe'
$CliExe = Join-Path $Venv 'Scripts\paihang-kb.exe'
$MigrateExe = Join-Path $Venv 'Scripts\paihang-kb-migrate.exe'
$LocalBin = Join-Path $HOME '.local\bin'
$CliShim = Join-Path $LocalBin 'paihang-kb.ps1'
$ServiceRunner = Join-Path $RuntimeRoot 'run-service.ps1'
$BackupScript = Join-Path $AppRoot 'migration-kit\BACKUP-Windows.ps1'
$CodexSkillsRoot = Join-Path $HOME '.codex\skills'
$ServiceTaskName = '<UserName> Vector Knowledge Service'
$BackupTaskName = '<UserName> Vector Knowledge Backup'

Write-Output 'Installation plan:'
Write-Output "  Mode: $(if ($Apply) { 'apply' } else { 'dry-run' })"
Write-Output "  Package directory: $KitRoot"
Write-Output "  Reusable service source: $AppRoot"
Write-Output "  Runtime and credentials: $RuntimeRoot"
Write-Output "  Skill targets: $CodexSkillsRoot"
Write-Output '  Database: Docker Desktop pgvector/pgvector:pg17-bookworm, localhost only'
Write-Output '  Persistence: current-user scheduled tasks and 03:20 verified local backup'
Write-Output '  Default embedding: SiliconFlow Qwen/Qwen3-Embedding-0.6B, collection paihang-global-v4-siliconflow-qwen3-text06b'
Write-Output "  Replace existing skills: $ReplaceExistingSkills"
if ($DownloadModel) {
    Write-Output '  Download model: deprecated no-op; SiliconFlow text embeddings are online-only'
}

if (Test-Path $RuntimeRoot) {
    Fail "A <UserName> knowledge service already exists at $RuntimeRoot. This installer never replaces a running service in place."
}

foreach ($skillName in @('knowledge-base-architect', 'structured-text-pipeline', 'paihang-vector-knowledge-service')) {
    $target = Join-Path $CodexSkillsRoot $skillName
    if ((Test-Path $target) -and (-not $ReplaceExistingSkills)) {
        Fail "Skill already exists: $target. Review it, then rerun with -ReplaceExistingSkills if replacement is intentional."
    }
}

if (-not $Apply) {
    Write-Output 'writes_performed=false'
    Write-Output 'next_step=set_SILICONFLOW_API_KEY_then_rerun_with_-Apply'
    return
}
if ([string]::IsNullOrWhiteSpace($env:SILICONFLOW_API_KEY)) {
    Fail 'Set SILICONFLOW_API_KEY before -Apply. The key is written only to the protected local runtime config.'
}

New-Item -ItemType Directory -Force -Path $AppRoot, $ConfigRoot, $LogsRoot, $LocalBin, $CodexSkillsRoot | Out-Null
Copy-Item -Path (Join-Path $ServiceSource '*') -Destination $AppRoot -Recurse -Force

foreach ($skillName in @('knowledge-base-architect', 'structured-text-pipeline', 'paihang-vector-knowledge-service')) {
    $source = Join-Path $KitRoot "skills\$skillName"
    $target = Join-Path $CodexSkillsRoot $skillName
    if (Test-Path $target) { Remove-Item -Path $target -Recurse -Force }
    Copy-Item -Path $source -Destination $target -Recurse -Force
}

$DatabasePassword = if ($env:<UserName>_API_KEY) { $env:<UserName>_API_KEY } else { New-HexSecret 24 }
$ApiToken = New-HexSecret 32
@(
    "DATABASE_URL=postgresql://paihang_kb:$DatabasePassword@127.0.0.1:5432/paihang_knowledge",
    "KNOWLEDGE_SERVICE_API_TOKEN=$ApiToken",
    'KNOWLEDGE_SERVICE_HOST=127.0.0.1',
    'KNOWLEDGE_SERVICE_PORT=8765',
    'KNOWLEDGE_DEFAULT_COLLECTION=paihang-global-v4-siliconflow-qwen3-text06b',
    'EMBEDDING_PROVIDER=siliconflow',
    'EMBEDDING_MODEL=Qwen/Qwen3-Embedding-0.6B',
    'EMBEDDING_DIMENSIONS=768',
    'EMBEDDING_DEVICE=cpu',
    'EMBEDDING_LOCAL_FILES_ONLY=false',
    'EMBEDDING_API_URL=https://api.siliconflow.cn/v1/embeddings',
    "EMBEDDING_API_KEY=$($env:SILICONFLOW_API_KEY)",
    'EMBEDDING_QUERY_PREFIX=',
    'EMBEDDING_PASSAGE_PREFIX=',
    'EMBEDDING_REQUEST_TIMEOUT_SECONDS=120',
    'VISUAL_EMBEDDING_MODEL=Qwen/Qwen3-VL-Embedding-8B'
) | Set-Content -LiteralPath $EnvFile -Encoding ascii

@(
    'services:',
    '  postgres:',
    '    image: pgvector/pgvector:pg17-bookworm',
    '    container_name: paihang-vector-postgres',
    '    restart: unless-stopped',
    '    environment:',
    '      POSTGRES_USER: paihang_kb',
    "      POSTGRES_PASSWORD: $DatabasePassword",
    '      POSTGRES_DB: paihang_knowledge',
    '    ports:',
    '      - "127.0.0.1:5432:5432"',
    '    volumes:',
    '      - paihang-pgdata:/var/lib/postgresql/data',
    'volumes:',
    '  paihang-pgdata:'
) | Set-Content -LiteralPath $ComposeFile -Encoding ascii

& icacls.exe $ConfigRoot /inheritance:r /grant:r "$(($env:USERNAME)):(OI)(CI)F" | Out-Null
if ($LASTEXITCODE -ne 0) { Fail "Could not restrict local configuration permissions: $ConfigRoot" }

& docker compose --project-name paihang-knowledge --file $ComposeFile up --detach
if ($LASTEXITCODE -ne 0) { Fail 'PostgreSQL + pgvector container deployment failed.' }

$databaseReady = $false
foreach ($attempt in 1..30) {
    & docker exec paihang-vector-postgres pg_isready -U paihang_kb -d paihang_knowledge *> $null
    if ($LASTEXITCODE -eq 0) {
        $databaseReady = $true
        break
    }
    Start-Sleep -Seconds 2
}
if (-not $databaseReady) { Fail 'PostgreSQL + pgvector did not become ready.' }

& docker exec paihang-vector-postgres psql -U paihang_kb -d paihang_knowledge -v ON_ERROR_STOP=1 `
    -c 'CREATE EXTENSION IF NOT EXISTS vector; CREATE EXTENSION IF NOT EXISTS pg_trgm;'
if ($LASTEXITCODE -ne 0) { Fail 'Could not enable vector and pg_trgm extensions.' }

& py.exe -3.12 -m venv $Venv
if ($LASTEXITCODE -ne 0) { Fail 'Python virtual environment creation failed.' }
& $VenvPython -m pip install --upgrade pip
& $VenvPython -m pip install --upgrade $AppRoot
if ($LASTEXITCODE -ne 0) { Fail 'Python service dependency installation failed.' }

$env:<UserName>_KB_MIGRATIONS_DIR = Join-Path $AppRoot 'migrations'
try {
    & $MigrateExe --env-file $EnvFile
    if ($LASTEXITCODE -ne 0) { Fail 'Database migration failed.' }
}
finally {
    Remove-Item Env:<UserName>_KB_MIGRATIONS_DIR -ErrorAction SilentlyContinue
}

$escapedAppRoot = $AppRoot.Replace("'", "''")
$escapedVenvPython = $VenvPython.Replace("'", "''")
$escapedEnvFile = $EnvFile.Replace("'", "''")
$escapedCliExe = $CliExe.Replace("'", "''")
@(
    "Set-Location -LiteralPath '$escapedAppRoot'",
    "& '$escapedVenvPython' -m uvicorn paihang_kb.main:app --host 127.0.0.1 --port 8765 --workers 1"
) | Set-Content -LiteralPath $ServiceRunner -Encoding utf8
@(
    "`$env:<UserName>_KB_ENV_FILE = '$escapedEnvFile'",
    "& '$escapedCliExe' @args",
    'exit $LASTEXITCODE'
) | Set-Content -LiteralPath $CliShim -Encoding utf8

$serviceAction = New-ScheduledTaskAction -Execute 'powershell.exe' `
    -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$ServiceRunner`""
$serviceTrigger = New-ScheduledTaskTrigger -AtLogOn
Register-ScheduledTask -TaskName $ServiceTaskName -Action $serviceAction -Trigger $serviceTrigger `
    -Description '<UserName> localhost vector knowledge service' -Force | Out-Null
Start-ScheduledTask -TaskName $ServiceTaskName

$serviceReady = $false
foreach ($attempt in 1..30) {
    try {
        $health = Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8765/health' -TimeoutSec 5
        if ($health.StatusCode -eq 200) {
            $serviceReady = $true
            break
        }
    }
    catch {
        Start-Sleep -Seconds 2
    }
}
if (-not $serviceReady) { Fail 'The localhost knowledge service did not become healthy.' }

$backupAction = New-ScheduledTaskAction -Execute 'powershell.exe' `
    -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$BackupScript`""
$backupTrigger = New-ScheduledTaskTrigger -Daily -At 3:20am
Register-ScheduledTask -TaskName $BackupTaskName -Action $backupAction -Trigger $backupTrigger `
    -Description '<UserName> local vector knowledge backup' -Force | Out-Null
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File $BackupScript
if ($LASTEXITCODE -ne 0) { Fail 'Initial local backup failed.' }

& $CliShim health
if ($LASTEXITCODE -ne 0) { Fail 'Final health check failed.' }

Write-Output ''
Write-Output 'Installation completed.'
Write-Output "Next, ingest an approved knowledge root:"
Write-Output "  & '$KitRoot\INGEST-KNOWLEDGE.ps1' 'C:\absolute\path\to\knowledge-retrieval'"
Write-Output 'The service is local only: http://127.0.0.1:8765'
Write-Output 'Credentials were generated on this PC and were not included in this package.'
Write-Output 'Restart Codex or start a new task before expecting the three installed skills to be discovered.'
