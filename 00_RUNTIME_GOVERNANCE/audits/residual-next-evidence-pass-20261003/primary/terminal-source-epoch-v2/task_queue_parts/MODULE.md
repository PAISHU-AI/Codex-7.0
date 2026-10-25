## Responsibility

Cohesive implementation parts for the adjacent compatibility entrypoint.

## Public Interface

The adjacent original script filename is the only public import and CLI surface. Part files execute in that module namespace to preserve module-level patch points and transaction semantics.

## Dependencies

Python standard library plus the contracts and artifacts referenced by the adjacent entrypoint.

## Validation

Run the entrypoint's complete focused tests, Python compilation, and the full module checker.
