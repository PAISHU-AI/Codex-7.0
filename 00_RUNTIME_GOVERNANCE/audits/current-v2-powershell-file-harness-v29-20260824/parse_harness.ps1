param(
  [Parameter(Mandatory=$true)][string]$SourcePath,
  [Parameter(Mandatory=$true)][int]$TargetStartUtf16,
  [Parameter(Mandatory=$true)][int]$TargetEndUtf16
)
$tokens = $null
$errors = $null
$ast = [System.Management.Automation.Language.Parser]::ParseFile($SourcePath, [ref]$tokens, [ref]$errors)
function Hash-Text([string]$Value) {
  $sha = [System.Security.Cryptography.SHA256]::Create()
  try { return [Convert]::ToHexString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($Value))).ToLowerInvariant() }
  finally { $sha.Dispose() }
}
$allNodes = @($ast.FindAll({param($n) $n.Extent.StartOffset -le $TargetStartUtf16 -and $n.Extent.EndOffset -ge $TargetEndUtf16}, $true))
$minimumLength = if ($allNodes.Count) { ($allNodes | ForEach-Object { $_.Extent.EndOffset - $_.Extent.StartOffset } | Measure-Object -Minimum).Minimum } else { $null }
$nodes = @($allNodes | Where-Object { ($_.Extent.EndOffset - $_.Extent.StartOffset) -eq $minimumLength })
$full = 0; $partial = 0; $outside = 0
$safeErrors = @($errors | ForEach-Object {
  $inside = $_.Extent.StartOffset -ge $TargetStartUtf16 -and $_.Extent.EndOffset -le $TargetEndUtf16
  $overlap = [Math]::Max($TargetStartUtf16, $_.Extent.StartOffset) -lt [Math]::Min($TargetEndUtf16, $_.Extent.EndOffset)
  if ($inside) { $full++ } elseif ($overlap) { $partial++ } else { $outside++ }
  [pscustomobject]@{
    error_id_sha256 = Hash-Text $_.ErrorId
    start_offset = $_.Extent.StartOffset; end_offset = $_.Extent.EndOffset
    start_line = $_.Extent.StartLineNumber; start_column = $_.Extent.StartColumnNumber
    end_line = $_.Extent.EndLineNumber; end_column = $_.Extent.EndColumnNumber
  }
})
$result = [pscustomobject]@{
  schema_version = 'paishu-rule-governor/powershell-file-harness-result-v1'
  source_sha256 = (Get-FileHash -Algorithm SHA256 -LiteralPath $SourcePath).Hash.ToLowerInvariant()
  target_start_utf16 = $TargetStartUtf16; target_end_utf16 = $TargetEndUtf16
  error_count = @($errors).Count; errors = $safeErrors
  token_count = @($tokens).Count; ast_root_type = $ast.GetType().Name
  containing_count = $nodes.Count
  node_type = if ($nodes.Count) { $nodes[0].GetType().Name } else { $null }
  parent_type = if ($nodes.Count -and $null -ne $nodes[0].Parent) { $nodes[0].Parent.GetType().Name } else { $null }
  full_overlap_count = $full; partial_overlap_count = $partial; outside_overlap_count = $outside
  raw_output_emitted = $false
}
$result | ConvertTo-Json -Depth 5 -Compress
if (@($errors).Count -eq 0 -and $nodes.Count -eq 1) { exit 0 }
if (@($errors).Count -gt 0) { exit 2 }
exit 3
