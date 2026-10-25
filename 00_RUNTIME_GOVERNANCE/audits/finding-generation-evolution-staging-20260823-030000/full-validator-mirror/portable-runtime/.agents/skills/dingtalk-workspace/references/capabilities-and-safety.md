# Capability and safety map

Always confirm the exact command contract with live `dws --help` or `dws schema`; this file is a routing map, not a frozen CLI specification.

| Product | Typical read-only work | Gated remote writes |
|---|---|---|
| `aitable` | bases, tables, fields, records, views, dashboards | create/update/delete records, fields, tables, views, charts, bases, import |
| `sheet` | workbook/sheet metadata and range reads | range writes, append, row/column changes, merge, filter, image write, export submission |
| `calendar` | events, participants, rooms, free/busy | event/participant/room create, update, cancel, delete |
| `contact`, `attendance` | users, departments, attendance and shift queries | organization or scheduling changes when exposed |
| `chat`, `ding`, `mail` | group/message/mail search and detail | send, recall, group/member/bot/webhook changes |
| `oa` | pending items, instances, forms, approval history | submit, approve, reject, revoke |
| `report`, `todo` | reports, templates, tasks | submit report, create/update/complete/delete task |
| `doc`, `drive`, `wiki` | search/read/list/metadata | create/edit/comment/copy/move/share/upload/member/permission/delete |
| `minutes` | list, transcript, summary, speakers, action items | upload or replace transcript/summary text |
| `devdoc` | official DingTalk developer-doc search | none unless the workflow changes another product |

## Required preflight for writes

Show:

1. active organization;
2. command and product;
3. resolved target IDs and human-readable names;
4. recipients/audience or changed fields;
5. payload summary, record count, and irreversibility;
6. verification call that will follow.

For messages, mail, DING, reports, and approvals, quote the final subject/title/body or approval decision before confirmation. For delete, recall, permission, member, or bulk changes, show the full target set and whether recovery is possible.

## Data minimization

- Query only the fields and time range needed.
- Avoid returning phone numbers, mail addresses, attendance data, transcripts, or approval details unless required by the request.
- Do not persist OAuth state, organization identifiers linked to private users, message contents, or downloaded enterprise files in the skill folder.
- Treat `--yes` as execution authorization, not as a way to bypass the conversation confirmation gate.

## Error handling

Retry a transient read at most once with verbose diagnostics. Do not retry writes automatically. If the CLI emits a recovery event, follow the installed CLI's current recovery guidance; otherwise report the exact structured error without switching to an unofficial path.
