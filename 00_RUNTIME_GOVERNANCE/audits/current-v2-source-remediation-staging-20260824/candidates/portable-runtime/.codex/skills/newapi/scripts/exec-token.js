/**
 * Execute one program with a fetched token in a controlled child environment.
 *
 * Usage:
 *   exec-token.js <token_id> --env <ENV_NAME> -- <program> [args...]
 *
 * The token is never inserted into this process's argv, a shell command, or
 * stdout/stderr. The target program must natively read the named environment
 * variable. Commands that require the token as a positional argument are not
 * supported; use apply-token or copy-token for those integrations.
 */

const { spawnSync } = require("child_process");
const { BASE_URL, ACCESS_TOKEN, USER_ID } = require("./env");
const { fetchTokenKey } = require("./fetch-key");
const { sanitize } = require("./sanitize");

const tokenId = process.argv[2];
const envIdx = process.argv.indexOf("--env");
const dashIdx = process.argv.indexOf("--");
const envName = envIdx >= 0 ? process.argv[envIdx + 1] : "";
const passThroughEnvNames = [
  "PATH",
  "HOME",
  "TMPDIR",
  "TEMP",
  "TMP",
  "LANG",
  "LC_ALL",
  "LC_CTYPE",
  "SystemRoot",
  "COMSPEC",
  "PATHEXT",
  "USERPROFILE",
  "LOCALAPPDATA",
  "APPDATA",
];
const blockedEnvNames = new Set([
  "NEWAPI_ACCESS_TOKEN",
  "NEWAPI_BASE_URL",
  "NEWAPI_USER_ID",
  ...passThroughEnvNames,
]);

function usage() {
  console.error("Usage: exec-token.js <token_id> --env <ENV_NAME> -- <program> [args...]");
  console.error("Example: exec-token.js 42 --env OPENAI_API_KEY -- my-cli models list");
}

if (
  !tokenId ||
  !/^\d+$/.test(tokenId) ||
  envIdx !== 3 ||
  dashIdx !== 5 ||
  dashIdx + 1 >= process.argv.length ||
  !/^[A-Z_][A-Z0-9_]*$/.test(envName) ||
  blockedEnvNames.has(envName)
) {
  usage();
  process.exit(1);
}

const commandParts = process.argv.slice(dashIdx + 1);
const executable = commandParts[0];
const commandArgs = commandParts.slice(1);

function redactOutput(value, fullKey) {
  if (!value) return "";
  const exactRedacted = String(value).split(fullKey).join("sk-<REDACTED>");
  return sanitize(exactRedacted);
}

async function main() {
  let fullKey;
  try {
    fullKey = await fetchTokenKey(tokenId, {
      baseUrl: BASE_URL,
      accessToken: ${PAISHU_SECRET_REF_92409876545C}
      userId: USER_ID,
    });
  } catch (error) {
    console.error(`ERROR: ${error.message}`);
    process.exit(1);
  }

  const childEnv = {};
  for (const name of passThroughEnvNames) {
    if (process.env[name] !== undefined) {
      childEnv[name] = process.env[name];
    }
  }
  childEnv[envName] = fullKey;

  const result = spawnSync(executable, commandArgs, {
    shell: false,
    env: childEnv,
    stdio: ["inherit", "pipe", "pipe"],
    encoding: "utf-8",
    timeout: 30000,
  });

  if (result.stdout) {
    process.stdout.write(redactOutput(result.stdout, fullKey));
  }
  if (result.stderr) {
    process.stderr.write(redactOutput(result.stderr, fullKey));
  }
  if (result.error) {
    console.error(`ERROR: ${result.error.message}`);
  }

  process.exit(Number.isInteger(result.status) ? result.status : 1);
}

main().catch(() => {
  console.error("ERROR: Unexpected failure");
  process.exit(1);
});
