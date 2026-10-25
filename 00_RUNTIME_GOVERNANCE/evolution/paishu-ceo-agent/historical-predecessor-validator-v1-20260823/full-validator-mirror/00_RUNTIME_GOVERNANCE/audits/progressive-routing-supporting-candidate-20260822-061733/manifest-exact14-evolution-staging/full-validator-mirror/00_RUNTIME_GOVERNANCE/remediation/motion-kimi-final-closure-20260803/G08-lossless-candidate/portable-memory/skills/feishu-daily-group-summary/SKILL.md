---
name: feishu-daily-group-summary
description: Schedule or run the China Feishu CLI daily summary for the four named groups, producing Markdown and PDF while enforcing user-only access and THREAD-chat matching.
argument-hint: "[schedule|run] [YYYY-MM-DD]"
disable-model-invocation: true
user-invocable: true
allowed-tools:
  - Read
  - Grep
  - Bash
---

# Feishu Daily Group Summary

## When to use

Use for the established four-group Feishu summary workflow in `/Users/hinchamtsang/GPT Codex PAISHU HONE`: scheduling it for 22:30 Asia/Shanghai or creating a dated Markdown/PDF summary.

Do not use this for broad private-space scanning, bot access to these third-party groups, or sending a summary back to a group unless the user explicitly authorizes that action.

## Inputs / context to gather

1. Confirm whether `$0` is `schedule` or `run`; for `run`, obtain the Beijing calendar date.
2. Confirm the four intended group names and whether the user wants only local files (the default) or has separately authorized sending.
3. Check the current automation configuration and its full prompt before modifying a scheduled task.
4. Verify China Feishu identity and access:

   ```bash
   lark-cli auth status --json --verify
   lark-cli doctor
   ```

   Require `brand: feishu` and `user.verified=true`. Do not proceed with bot-only readiness.
   For a scheduled run, failed/expired user authorization is a stop-and-report condition: do not call `lark-cli auth login`, generate a QR/device flow, or wait for reauthorization. Only an explicit current user instruction may begin manual reauthorization.

## Procedure

1. For `schedule`, explain the scheduled-task mechanism first and collect frequency, time, timezone, target groups, and output formats.
2. Create a timezone-anchored daily task with `mode: "suggested_create"`, using `DTSTART;TZID=Asia/Shanghai:YYYYMMDDT223000` and `RRULE:FREQ=DAILY`.
3. Treat `Rendered automation card in the app.` as a pending confirmation card, not proof of activation. Wait for the user to confirm before calling it active.
4. Put the operational constraints in the automation’s full prompt: use `--as user`; no automatic group send; generate Markdown and PDF; do not persist raw messages, credentials, cookies, or private identifiers.
5. For a run, find each chat by minimal keyword search without forcing `--chat-modes group`, then confirm the exact name. The OpenClaw chat is a `THREAD` chat; a group-only filter can omit it.
6. Read messages with `lark-cli im +chat-messages-list --as user`, disable reactions and resource downloads, and use the requested Beijing-day interval. Use an incremental cursor only when its correctness is established.
7. Create per-group sections: core topics, answers, pains, product feedback, follow-ups, risks, and tomorrow list; add a cross-group synthesis.
8. Write only local files to:

   ```text
   /Users/hinchamtsang/Downloads/Codex-Agent/GUANGHE-PAISHU-Output/feishu-daily-group-summary/YYYY-MM-DD/
   ```

   Name them `飞书群聊每日总结-YYYY-MM-DD.md` and `.pdf`.
9. Verify both files exist and the PDF is readable. Do not report a generated summary if identity, permissions, exact chat match, or message read failed.

## Efficiency plan

1. Validate auth/doctor once before resolving all four chats.
2. Cache confirmed chat identifiers only for the current run; recheck resource access on later runs.
3. Stop immediately at a failed auth or exact-name match instead of issuing broad searches.
4. Use a bounded PDF-export timeout. If Chrome has written a readable file but remains running, clean it up and verify the file instead of blocking indefinitely.

## Pitfalls and fixes

- Symptom: the automation card is visible but no task is actually active.
  - Cause: suggested creation needs user confirmation.
  - Fix: report pending state and wait for confirmation.
- Symptom: only three groups are found.
  - Cause: `--chat-modes group` filtered the OpenClaw `THREAD` chat.
  - Fix: retry a minimal unfiltered search, then exact-match the name.
- Symptom: bot identity is ready but group reads fail.
  - Cause: these third-party groups require the user identity.
  - Fix: reauthenticate and require `user.verified=true`; use `--as user`.
- Symptom: a scheduled run finds `verify_failed`, `need_user_authorization`, or `needs_refresh`.
  - Cause: the user token is no longer ready, even if `doctor` is generally healthy.
  - Fix: stop and report the authorization failure. Never launch QR/device login from the scheduled task or substitute bot access.
- Symptom: PDF exists but Chrome does not exit.
  - Cause: headless-print process hang.
  - Fix: apply timeout/cleanup; validate the produced file before closeout.

## Verification checklist

1. `auth status --json --verify` shows China Feishu and verified user identity.
2. `lark-cli doctor` passes.
3. All four chat names were exactly confirmed, including the OpenClaw THREAD chat.
4. Markdown and PDF are present under the date directory and PDF is readable.
5. No group message was sent unless separately authorized.
6. No raw chat transcript, secret, cookie, token, or private identifier was retained.
