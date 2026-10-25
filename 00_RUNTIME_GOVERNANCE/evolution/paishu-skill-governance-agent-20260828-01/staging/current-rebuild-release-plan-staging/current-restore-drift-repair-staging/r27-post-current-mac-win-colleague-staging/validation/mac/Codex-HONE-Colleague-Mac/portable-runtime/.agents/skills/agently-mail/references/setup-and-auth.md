# Agently Setup and Authentication

Read When: The user explicitly asks to install, authenticate, refresh, log out, or upgrade
the Agently Mail adapter after `enterprise-collaboration-workbench` reports the gap.

## Fixed Reviewed Baseline

```bash
npm install -g @tencent-qqmail/agently-cli@1.0.10
agently-cli --version
```

Installation or upgrade changes the machine and requires separate authorization. Do not
run an upstream Skill installer; Portable remains canonical.

## OAuth

```bash
agently-cli auth login
agently-cli auth status
agently-cli +me
```

Run interactive login with PTY support. Treat the CLI-provided authorization URL as an
opaque string. Show it unchanged, wait for the user to finish in the browser, and do not
retry a failed or timed-out login without new direction. Never store or print tokens.

Use `auth refresh` or `auth logout` only when explicitly requested. Verify the resulting
non-secret auth state and return control to the <UserName> collaboration owner.
