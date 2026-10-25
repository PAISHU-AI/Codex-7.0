param([Parameter(Mandatory=$true)][string]$SourcePath)
$tokens=$null; $errors=$null
[System.Management.Automation.Language.Parser]::ParseFile($SourcePath,[ref]$tokens,[ref]$errors)|Out-Null
[pscustomobject]@{schema_version='paishu/ps-parse-v1';error_count=@($errors).Count;token_count=@($tokens).Count;error_id_hashes=@($errors|ForEach-Object{ $sha=[Security.Cryptography.SHA256]::Create();try{[Convert]::ToHexString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($_.ErrorId))).ToLowerInvariant()}finally{$sha.Dispose()} });raw_output_emitted=$false}|ConvertTo-Json -Compress
if(@($errors).Count){exit 2};exit 0
