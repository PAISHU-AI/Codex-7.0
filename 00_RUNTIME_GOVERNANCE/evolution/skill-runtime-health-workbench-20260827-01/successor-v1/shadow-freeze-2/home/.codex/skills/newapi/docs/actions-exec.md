# Action: `exec-token`

Run one program with a fetched token in a controlled child environment. The key never enters the AI conversation, a shell command, or any process argument.

Usage: `/newapi exec-token <token_id> --env <ENV_NAME> -- <program> [args...]`

## How it works

The helper fetches the key, constructs a minimal child environment without New API management credentials or unrelated parent secrets, sets only the requested token variable, and starts the program directly with `shell: false`. Child stdout/stderr are sanitized before returning.

```bash
EXEC_SCRIPT="${CLAUDE_SKILL_DIR}/scripts/exec-token.js"
$RUNTIME "$EXEC_SCRIPT" <token_id> --env <ENV_NAME> -- <program> [args...]
```

## Example

If a program natively reads `OPENAI_API_KEY`:

```bash
$RUNTIME "$EXEC_SCRIPT" 42 --env OPENAI_API_KEY -- my-cli models list
```

The script will:

1. Fetch token 42 from the New API server.
2. Put the key only in `OPENAI_API_KEY` for the direct child process.
3. Execute `my-cli` without a shell and without adding the key to argv.
4. Sanitize stdout/stderr, including exact-key redaction.
5. Return the child program's exit code.

## When to use each action

- Use **`exec-token`** only when the target program natively reads a named environment variable.
- Use **`apply-token`** when the target app reads a config file.
- Use **`copy-token`** for a user-controlled secure paste flow.
- If a CLI requires a secret as a positional argument, `exec-token` deliberately refuses that pattern; do not work around it with a shell.

## Security rules

- Never include a real key or token placeholder in command arguments.
- Never wrap the program in `sh -c`, `bash -c`, or another shell-expansion layer.
- Use an app-specific environment variable name; management names such as `NEWAPI_ACCESS_TOKEN` are blocked.
- Trust the sanitized output and exit code instead of rerunning a command to inspect the secret.
