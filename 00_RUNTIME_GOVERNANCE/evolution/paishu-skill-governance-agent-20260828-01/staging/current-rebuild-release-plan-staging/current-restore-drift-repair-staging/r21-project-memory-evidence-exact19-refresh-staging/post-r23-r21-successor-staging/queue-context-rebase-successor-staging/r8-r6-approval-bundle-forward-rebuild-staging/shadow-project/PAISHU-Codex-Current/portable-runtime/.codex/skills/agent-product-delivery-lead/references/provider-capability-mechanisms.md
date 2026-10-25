# Provider Capability Mechanisms

Read When: Selecting or coordinating an Agent runtime, sandbox, gateway, provider job,
deployment surface, or provider-specific Agent SDK/CLI.

## Portable Capability Model

Describe requirements before provider products:

- local scaffold, config inspection, validation, and test;
- Agent loop, tools, MCP/A2A gateways, memory, knowledge/RAG, and code execution;
- tracing, evaluation, UI/channel integration, invocation, and streaming;
- ephemeral sandbox TTL versus persistent service, port, replicas, storage, and secret
  names;
- build, deploy, publish, observe, cancel, retire, delete, and cleanup lifecycle.

Select only the subset the product needs. A provider adapter maps these portable
capabilities to current commands or APIs; it does not redefine them.

## Lifecycle and Recovery

1. Establish local and remote state separately.
2. Record target, account/project, region, data sent, cost owner, resource effect,
   rollback/delete behavior, and verification method.
3. Preserve task, request, resource, and artifact IDs.
4. For streams and long-running jobs, distinguish accepted, queued, running, completed,
   failed, cancelled, interrupted, and unknown.
5. After timeout or ambiguous failure, inspect current state before retrying. Never
   blindly recreate a sandbox, deployment, gateway, or job.
6. Verify terminal state and user/business postcondition independently.

## Rights and Data

Disclose external data transfer before paid inference, upload, speech/audio processing,
or code execution. Require verified rights and informed consent for voice cloning,
voiceprints, identity-like media, or another person's data. Keep secrets in approved
runtime injection and refer to secret names, never values.

## Source Record

These provider-neutral mechanisms were distilled from the reviewed Volcengine
AgentKit/VeADK, Coze, Huawei AgentArts, and AEnvironment adapters. Provider commands,
resource names, authentication, and licenses remain in those adapters; no vendor payload
or credential is reproduced here.
