## Responsibility

Behavioral, failure-injection, persistence, routing, and compatibility tests for the CEO Agent control plane.

## Public Interface

`test_*.py` files remain unittest discovery entrypoints. Underscore-prefixed case modules provide internal test mixins and fixtures.

## Dependencies

Canonical CEO Agent scripts, contracts, fixtures, and Python unittest utilities.

## Validation

Run unittest discovery from this test directory and the top-level CEO Agent validator.
