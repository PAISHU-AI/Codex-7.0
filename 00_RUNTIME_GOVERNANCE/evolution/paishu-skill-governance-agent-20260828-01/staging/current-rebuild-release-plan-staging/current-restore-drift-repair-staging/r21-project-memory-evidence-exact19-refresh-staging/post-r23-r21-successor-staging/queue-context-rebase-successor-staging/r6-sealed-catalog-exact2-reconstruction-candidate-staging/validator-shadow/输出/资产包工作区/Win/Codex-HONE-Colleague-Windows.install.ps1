param(
  [string]$ZipPath = ""
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
if ([string]::IsNullOrWhiteSpace($ZipPath)) {
  $ZipPath = Join-Path $ScriptDir "Codex-HONE-Colleague-Windows.zip"
}

if (-not (Test-Path -LiteralPath $ZipPath -PathType Leaf)) {
  throw "找不到 Windows 安装 ZIP：$ZipPath。用法：powershell -ExecutionPolicy Bypass -File .\Codex-HONE-Colleague-Windows.install.ps1 -ZipPath C:\path\Codex-HONE-Colleague-Windows.zip"
}

$TempRoot = Join-Path ([System.IO.Path]::GetTempPath()) ("codex-hone-colleague-windows-" + [System.Guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $TempRoot | Out-Null

try {
  Expand-Archive -LiteralPath $ZipPath -DestinationPath $TempRoot -Force
  $Installer = Get-ChildItem -LiteralPath $TempRoot -Recurse -File -Filter "install_windows.ps1" | Select-Object -First 1
  if ($null -eq $Installer) {
    throw "ZIP 内未找到 install_windows.ps1"
  }
  powershell -ExecutionPolicy Bypass -File $Installer.FullName
}
finally {
  Remove-Item -LiteralPath $TempRoot -Recurse -Force -ErrorAction SilentlyContinue
}
