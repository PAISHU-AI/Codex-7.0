# 04 · Deliverables · Sample Session Output

> Representative artifact: a single 30-minute onboarding session produced
> by the Skill for a "junior hire, week 1" profile.

---

```markdown
# Session 1 · Service Mesh Basics

> **Profile**: Junior, Week 1
> **Estimated time**: 30 minutes
> **Concepts**: 2 (service registry + load balancing)
> **Prerequisites**: HTTP basics, REST APIs

---

## Concept 1 · The Service Registry

Imagine your team runs 15 backend services. Each one needs to call others.
The naive approach: hard-code the addresses. "Service A talks to service
B at `https://service-b.internal:8080`."

This breaks fast. Service B moves to a new server. Now you have 14 services
to update.

A service registry is the directory:

```
Service A → asks registry "where's B right now?" → registry says "10.0.5.32"
Service A → calls 10.0.5.32
```

The registry knows where everything lives. Services ask; they don't hard-code.

### Worked Example

When you deploy a new service:
1. The service starts up
2. It announces itself to the registry: "I'm `payments-v2`, I'm at 10.0.5.41"
3. Other services that need payments can now find it

When `payments-v2` shuts down:
1. The registry removes it
2. Callers stop trying to reach it

### Try This Yourself

Before reading on, sketch what happens in this scenario:
- Service A calls payments
- payments-v2 crashes silently (didn't notify the registry)
- Service A still tries to reach the dead address

What's the problem? What might fix it?

(Pause here. Try to think it through before reading.)

---

> **Answer**: The registry's information is stale. The fix is "health checking" —
> the registry periodically pings each service. If a service stops responding,
> registry removes it. We'll cover health checks in session 2.

### Recap

- Service registry = directory of where services live
- Services register on startup, unregister on shutdown
- Stale entries are a real problem; health checks solve it

---

## Comprehension Check

Quick check before moving to load balancing:

**Question**: A service registers itself at startup but doesn't unregister
on shutdown. What goes wrong, and what feature fixes it?

(Take a minute. Type your answer.)

---

[If hire answers correctly → proceed to Concept 2]
[If weak → reframe: "Think about what the registry tells callers. If the
                    info isn't true anymore, what happens to calls?"]
[If still weak → escalate to buddy]

---

## Concept 2 · Load Balancing

[... similar concept→example→exercise→recap pattern ...]

---

## Session Wrap-Up

Today we covered:
- Service registry: how services find each other
- Load balancing: how traffic gets distributed

Tomorrow's session: health checks + retry policies. These build on what
you learned today.

### Glossary terms introduced

- Service registry
- Load balancing
- Round-robin (mentioned in passing; we'll go deeper tomorrow)

If any feel uncertain, the team glossary covers them in 1-paragraph form.
```

---

## Why This Sample Matters

This artifact shows the Educational paradigm executed cleanly:

1. **Concept→Example→Exercise→Recap** sequence visible
2. **Comprehension Check** between concepts (the load-bearing feature)
3. **R4 register**: second-person, "let's try this", no R5 marketing
4. **Pacing**: 2 concepts, 30 minutes — junior-appropriate
5. **Escalation path**: weak comprehension → reframe → still weak → human

This is what the Skill produces. The hire reads this; pauses for exercises;
answers comprehension check; proceeds when confident.

Contrast with manual onboarding: same content delivery would typically
be a 60-min screen-share with no exercises and no comprehension check.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-04-educational-A2-R4/04-deliverables/SAMPLE-session-output　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Full evaluation | → [`../05-evaluation.md`](../05-evaluation.md) |
| Return to case | → [`../README.md`](../README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |
