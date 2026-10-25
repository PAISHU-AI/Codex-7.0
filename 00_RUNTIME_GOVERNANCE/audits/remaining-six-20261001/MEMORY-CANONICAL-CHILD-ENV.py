"""Exact memory audit Node child scope. Pure adapter, no dispatch or Source edits."""
from pathlib import Path
import hashlib
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
SCRIPT=PROJECT/'portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-memory-system.mjs'
SCRIPT_SHA='721f4b772dfb173587d6955561c4dfc20bd1834e58ba2de09e241ab000f1ba43'
CANONICAL=PROJECT/'portable-runtime/.codex'
def child_environment(argv,incoming):
    result=dict(incoming)
    if argv==['node',str(SCRIPT)]:
        if any(x.is_symlink() for x in [SCRIPT,*SCRIPT.parents]) or not SCRIPT.is_file() or hashlib.sha256(SCRIPT.read_bytes()).hexdigest()!=SCRIPT_SHA:raise ValueError('approved memory collector Source drift')
        if not CANONICAL.is_absolute() or not CANONICAL.is_dir() or any(x.is_symlink() for x in [CANONICAL,*CANONICAL.parents]):raise ValueError('Canonical root identity drift')
        result['CODEX_HOME']=str(CANONICAL)
    return result
