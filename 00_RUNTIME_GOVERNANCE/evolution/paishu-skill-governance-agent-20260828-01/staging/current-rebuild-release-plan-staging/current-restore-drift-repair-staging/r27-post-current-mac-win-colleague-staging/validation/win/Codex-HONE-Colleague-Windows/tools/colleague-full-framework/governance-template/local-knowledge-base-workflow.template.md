# Local Knowledge Workflow Template

Put only target-user approved source material into the generated
`knowledge-retrieval/` root. Keep secrets, browser exports, provider sessions,
database dumps, raw private chats, and another user's corpus out of the root.
Vector ingestion is a separate target-machine action after service health and
the target user's own API key are configured.
