# Governance Master Coordination Contract

Read When: the Host has a conclusive narrow-owner miss from both CEO_SCOPE_V1
and CLEANER_SCOPE_V1 and considers GOVERNANCE_MASTER_SCOPE_V1.
Owner: paishu-ceo-agent plus the independent Rule Governor.
Update Trigger: governance routing order, allowed coordination domains, owner
boundaries, route-plan schema, or mutation/dispatch boundary changes.
Validation: run scripts/governance_master_policy.py --eval-cases
evals/governance-master-cases.json, all Agent tests,
scripts/validate_internal_capabilities.py, and
scripts/validate_paishu_ceo_agent.py --portable-only.

## Purpose

Governance Master is the seventh primary mode of the existing paishu-ceo-agent.
It is a one-shot, bounded, read-only coordination layer, not a Custom Agent,
Skill, queue owner, background daemon, or universal global router.

## Required Gate Order

1. The Host evaluates CEO_SCOPE_V1 first.
2. Only after a CEO NARROW_OWNER, delegate=false, safety_disposition=continue
   result does the Host evaluate CLEANER_SCOPE_V1.
3. Only after the same non-delegating NARROW_OWNER result from Cleaner may the
   Host evaluate GOVERNANCE_MASTER_SCOPE_V1.
4. A positive result delegates exactly one existing paishu-ceo-agent with mode
   GOVERNANCE_MASTER and the bounded route-plan contract.

Complete owner-environment capsules, complete G01-G15 or cross-layer Runtime
governance, repeated-work Skill evolution, and CEO self-evolution stay CEO-owned.
Bounded ordinary cleanup and high-risk governed-asset review stay Cleaner-owned.
One-domain or one-owner work remains with the narrow owner.

## Accepted Request

The structured signal schema is GOVERNANCE_MASTER_SCOPE_V1. It accepts only:

- one of CLASSIFY, ROUTE, PLAN, DASHBOARD, HANDOFF_PACKET, or READINESS_CHECK;
- two or more distinct allowed governance domains;
- two or more distinct owner boundaries;
- a bounded scope;
- both upstream non-delegating narrow-owner decisions; and
- no requested mutation, background work, unbounded router, secret, or raw-session
  input.

It never consumes raw prompts, raw sessions, secrets, credentials, hidden prompts,
or arbitrary file content.

## Output And Authority

The only output schema is governance-master/route-plan-v1. It contains:

- operation, selected domains, owner boundaries, primary owner, handoff owners,
  and one next foreground task;
- the fixed CEO and Cleaner upstream decision evidence;
- fixed blocked actions; and
- mutation_authority=false and direct_dispatch=false.

GOVERNANCE_MASTER uses A1 only. It cannot create queue work, call an owner,
delegate another Agent, invoke a Skill, change a route, edit Portable, sync Live,
rebuild Current, delete or move data, install a Skill, change permissions, call a
provider, or create an approval.

## Failure Closed

Reject a positive route when CEO or Cleaner did not conclusively miss, when the
scope is unbounded, when any mutation is requested, when fewer than two domains or
owner boundaries remain, or when a secret/raw-session signal is present. The Host
must return the appropriate existing owner or a safe refusal; it must not retry
under a broader Governance Master label.

**PAISHU** | Copyright (c) 2026 PAISHU. All rights reserved.
