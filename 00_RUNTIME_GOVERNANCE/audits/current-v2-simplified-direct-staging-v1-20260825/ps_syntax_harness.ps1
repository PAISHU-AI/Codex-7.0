param([Parameter(Mandatory=$true)][string]$SourcePath)
$tokens = $null
$errors = $null
[System.Management.Automation.Language.Parser]::ParseFile($SourcePath, [ref]$tokens, [ref]$errors) | Out-Null
[pscustomobject]@{
  schema_version = 'paishu-rule-governor/ps-syntax-result-v1'
  error_count = @($errors).Count
  token_count = @($tokens).Count
  raw_output_emitted = $false
} | ConvertTo-Json -Compress
if (@($errors).Count -eq 0) { exit 0 }
exit 2
