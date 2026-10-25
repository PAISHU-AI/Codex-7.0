# Commerce Provider Contract

Read When: Before selecting or invoking a seller, marketplace, store, advertising,
catalog, logistics, transaction, or commerce-data provider.

## Selection Matrix

Record capability fit, provider evidence, interface availability, authentication,
authorized account/store/data/action scope, current schema, privacy and residency,
billing owner, quota, rate/batch limits, reversibility, and fallback. An installed Skill
or CLI is not authority to select, authenticate, spend, message, publish, edit, or delete.

## Standard Envelope

```yaml
capability: requested <UserName> commerce capability
provider: selected provider or none
availability: available-authorized | available-unauthorized | missing | unknown
authorization: approved identity, store, data, and action scope
operation: diagnose | query | message | advertise | publish | update | transact | delete | none
target: exact store, account, campaign, product, order, inquiry, or local artifact
data_leaves_device: true | false | unknown
cost: observed estimate, bounded limit, or unknown
mutation: true | false
confirmation: not-required | required | obtained | expired
result: observed result or unexecuted
verification: independent read-back, terminal status, and business postcondition
cleanup: temporary files, task cancellation, rollback, revoke, or none
```

Use `unknown` instead of guessing. Setup, login, cache refresh, permission expansion,
and upgrades are separate actions that require their own authorization.
