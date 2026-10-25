param([string]$SourcePath,[int]$StartOffset,[int]$EndOffset)
$t=$null;$e=$null;$a=[System.Management.Automation.Language.Parser]::ParseFile($SourcePath,[ref]$t,[ref]$e)
$nodes=@($a.FindAll({param($n)$n.Extent.StartOffset -eq $StartOffset -and $n.Extent.EndOffset -eq $EndOffset},$true))
$n=$nodes|Where-Object {$_.GetType().Name -eq 'StringConstantExpressionAst'}|Select-Object -First 1
$cmd=$n.Parent
$index=-1
if($null-ne $cmd -and $cmd.PSObject.Properties.Name -contains 'CommandElements'){
 for($i=0;$i-lt $cmd.CommandElements.Count;$i++){if([object]::ReferenceEquals($cmd.CommandElements[$i],$n)){$index=$i}}
}
[pscustomobject]@{errors=@($e).Count;node_count=$nodes.Count;node_type=if($n){$n.GetType().Name}else{$null};parent_type=if($n.Parent){$n.Parent.GetType().Name}else{$null};grandparent_type=if($n.Parent.Parent){$n.Parent.Parent.GetType().Name}else{$null};command_element_count=if($cmd.CommandElements){$cmd.CommandElements.Count}else{$null};command_element_index=$index;raw_output_emitted=$false}|ConvertTo-Json -Compress
