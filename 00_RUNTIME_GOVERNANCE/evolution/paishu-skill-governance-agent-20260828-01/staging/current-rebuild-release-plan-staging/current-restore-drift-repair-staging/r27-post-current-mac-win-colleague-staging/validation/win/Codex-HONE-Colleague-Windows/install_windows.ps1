$ErrorActionPreference = "Stop"

$SourceRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$UserName = Read-Host "请输入你的姓名或品牌名"
$UserName = $UserName.Trim()
if ([string]::IsNullOrWhiteSpace($UserName)) {
  throw "姓名或品牌名不能为空"
}
if ($UserName -match '[\\/:*?"<>|]') {
  throw "姓名或品牌名不能包含 Windows 路径非法字符：\ / : * ? `" < > |"
}

$CapabilityPrefix = Read-Host "请输入英文能力前缀 [默认 codex-user]"
$CapabilityPrefix = $CapabilityPrefix.Trim()
if ([string]::IsNullOrWhiteSpace($CapabilityPrefix)) {
  $CapabilityPrefix = "codex-user"
}
if ($CapabilityPrefix -match '[\\/:*?"<>|]') {
  throw "英文能力前缀不能包含 Windows 路径非法字符：\ / : * ? `" < > |"
}

Write-Host "角色命名模式：1) 快速模式  2) 高级模式"
$RoleMode = Read-Host "请选择 [1/2，默认 1]"
if ([string]::IsNullOrWhiteSpace($RoleMode)) { $RoleMode = "1" }

$Roles = [ordered]@{
  RoleAssistant = @{ Duty = "任务入口与路由专家"; Default = "小灵" }
  RoleHost = @{ Duty = "任务编排与交付专家"; Default = "总控官" }
  RoleArchitect = @{ Duty = "系统架构专家"; Default = "架构官" }
  RoleCoder = @{ Duty = "软件实现专家"; Default = "工程师" }
  RoleDebugger = @{ Duty = "故障诊断专家"; Default = "排障官" }
  RoleProjectAssistant = @{ Duty = "项目知识与状态专家"; Default = "项目官" }
  RoleRuleGovernor = @{ Duty = "运行时治理专家"; Default = "规则官" }
  RoleResearchExpert = @{ Duty = "研究与事实核验专家"; Default = "研究官" }
  RoleContentExpert = @{ Duty = "内容策略与文案专家"; Default = "内容官" }
  RoleOfficeExpert = @{ Duty = "文档与办公交付专家"; Default = "文档官" }
  RoleProductExpert = @{ Duty = "产品与需求专家"; Default = "产品官" }
  RoleDesignExpert = @{ Duty = "UI/UX 与视觉设计专家"; Default = "设计官" }
  RoleSecurityExpert = @{ Duty = "安全与权限专家"; Default = "安全官" }
  RoleAutomationExpert = @{ Duty = "自动化与发布专家"; Default = "自动化官" }
  RoleRuntimeAgentExpert = @{ Duty = "Agent 与工具集成专家"; Default = "运行官" }
  RoleMultimediaExpert = @{ Duty = "多媒体与生成媒体专家"; Default = "视觉官" }
}

if ($RoleMode -eq "2") {
  foreach ($key in $Roles.Keys) {
    $value = Read-Host "$($Roles[$key].Duty)显示名 [默认 $($Roles[$key].Default)]"
    if (-not [string]::IsNullOrWhiteSpace($value)) {
      $Roles[$key].Default = $value.Trim()
    }
  }
}

$Destination = "D:\GPT Codex $UserName HONE"
if (Test-Path -LiteralPath $Destination) {
  throw "目标目录已存在：$Destination。请先移动旧目录，或换一个姓名/品牌名。"
}

New-Item -ItemType Directory -Force -Path $Destination | Out-Null
Copy-Item -Path (Join-Path $SourceRoot "*") -Destination $Destination -Recurse -Force

$Replacements = @{"<UserName>" = $UserName}
foreach ($key in $Roles.Keys) {
  $Replacements["<$key>"] = $Roles[$key].Default
}

$Suffixes = @(".md", ".txt", ".json", ".toml", ".yaml", ".yml", ".sh", ".ps1", ".py", ".js", ".mjs", ".ts", ".tsx", ".css", ".html", ".csv")
Get-ChildItem -LiteralPath $Destination -Recurse -File | Where-Object { $Suffixes -contains $_.Extension.ToLowerInvariant() } | ForEach-Object {
  $text = Get-Content -LiteralPath $_.FullName -Raw -Encoding UTF8
  $updated = $text
  foreach ($key in $Replacements.Keys) {
    $updated = $updated.Replace($key, $Replacements[$key])
  }
  if ($updated -ne $text) {
    Set-Content -LiteralPath $_.FullName -Value $updated -Encoding UTF8
  }
}

$Profile = [ordered]@{
  user_name = $UserName
  destination = $Destination
  role_names = [ordered]@{}
  mutation_authority = "project-folder-and-user-runtime-mirror"
}
foreach ($key in $Roles.Keys) {
  $Profile.role_names[$key] = $Roles[$key].Default
}
$Profile | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $Destination "WHITE_LABEL_PROFILE.json") -Encoding UTF8

$Personalizer = Join-Path $Destination "tools\personalize\create_personal_codex_capabilities.py"
if (-not (Test-Path -LiteralPath $Personalizer -PathType Leaf)) {
  throw "缺少个人化脚本：$Personalizer"
}
$PythonCmd = Get-Command py.exe -ErrorAction SilentlyContinue
if ($null -ne $PythonCmd) {
  $PythonExe = $PythonCmd.Source
  $PythonBaseArgs = @("-3")
} else {
  $PythonCmd = Get-Command python.exe -ErrorAction SilentlyContinue
  if ($null -eq $PythonCmd) {
    throw "需要 Python 3 才能生成同事专属 Agent/Skill 框架。请安装 Python 后重试。"
  }
  $PythonExe = $PythonCmd.Source
  $PythonBaseArgs = @()
}
$DryRunArgs = $PythonBaseArgs + @($Personalizer, "--dry-run", "--home", $HOME, "--workspace", $Destination, "--owner-name", $UserName, "--brand-name", $UserName, "--prefix", $CapabilityPrefix, "--agent-set", "full")
& $PythonExe @DryRunArgs | Out-Null
if ($LASTEXITCODE -ne 0) {
  throw "personalizer_dry_run_failed=$LASTEXITCODE"
}

$RuntimePairs = @(
  @{ Source = (Join-Path $Destination "portable-runtime\.codex\skills"); Target = (Join-Path $HOME ".codex\skills") },
  @{ Source = (Join-Path $Destination "portable-runtime\.agents\skills"); Target = (Join-Path $HOME ".agents\skills") }
)

$Conflicts = New-Object System.Collections.Generic.List[string]
$Planned = New-Object System.Collections.Generic.List[object]
foreach ($pair in $RuntimePairs) {
  if (-not (Test-Path -LiteralPath $pair.Source -PathType Container)) {
    throw "missing_runtime_source=$($pair.Source)"
  }
  Get-ChildItem -LiteralPath $pair.Source -Recurse -File | Where-Object {
    $_.Name -ne ".DS_Store" -and $_.Extension.ToLowerInvariant() -notin @(".pyc", ".pyo", ".swp")
  } | ForEach-Object {
    $relative = [System.IO.Path]::GetRelativePath($pair.Source, $_.FullName)
    $target = Join-Path $pair.Target $relative
    if (Test-Path -LiteralPath $target) {
      if (-not (Test-Path -LiteralPath $target -PathType Leaf)) {
        $Conflicts.Add($target)
      } else {
        $sourceHash = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash
        $targetHash = (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash
        if ($sourceHash -ne $targetHash) {
          $Conflicts.Add($target)
        }
      }
    } else {
      $Planned.Add([pscustomobject]@{ Source = $_.FullName; Target = $target })
    }
  }
}

if ($Conflicts.Count -gt 0) {
  foreach ($item in $Conflicts) {
    Write-Error "runtime_conflict=$item"
  }
  throw "runtime_install_aborted_before_mutation=1"
}

$Copied = 0
foreach ($item in $Planned) {
  $parent = Split-Path -Parent $item.Target
  New-Item -ItemType Directory -Force -Path $parent | Out-Null
  Copy-Item -LiteralPath $item.Source -Destination $item.Target -Force
  $Copied += 1
}

$ApplyArgs = $PythonBaseArgs + @($Personalizer, "--apply", "--home", $HOME, "--workspace", $Destination, "--owner-name", $UserName, "--brand-name", $UserName, "--prefix", $CapabilityPrefix, "--agent-set", "full")
& $PythonExe @ApplyArgs
if ($LASTEXITCODE -ne 0) {
  throw "personalizer_apply_failed=$LASTEXITCODE"
}

$InitReceiptPath = Join-Path $Destination "PERSONAL_CAPABILITY_INIT_RECEIPT.json"
$GeneratedAgentCount = 0
if (Test-Path -LiteralPath $InitReceiptPath -PathType Leaf) {
  $InitReceipt = Get-Content -LiteralPath $InitReceiptPath -Raw -Encoding UTF8 | ConvertFrom-Json
  $GeneratedAgentCount = $InitReceipt.generated_custom_agent_count
}

$RuntimeReceipt = [ordered]@{
  runtime_install = "complete"
  mutation_authority = "user-runtime-mirror-no-delete-no-conflict-overwrite"
  codex_skills_target = (Join-Path $HOME ".codex\skills")
  codex_memories_target = "skipped_colleague_profile_excludes_portable_memories"
  agent_skills_target = (Join-Path $HOME ".agents\skills")
  personal_custom_agents = "generated_from_target_owner_templates"
  generated_custom_agent_count = $GeneratedAgentCount
  personal_capability_init_receipt = $InitReceiptPath
  vector_service_install = "not_deployed_by_main_installer; use tools/vector-knowledge-service-kit separately"
  copied_files = $Copied
  conflicts = @()
}
$RuntimeReceipt | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $Destination "RUNTIME_INSTALL_RECEIPT.json") -Encoding UTF8

Write-Host "安装完成：$Destination"
Write-Host "runtime 已写入：$HOME\.codex 和 $HOME\.agents"
Write-Host "下一步：重新打开 Codex，然后在 `"$Destination`" 运行只读验证。"
