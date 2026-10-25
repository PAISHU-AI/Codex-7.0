## Responsibility

Project-level runtime validators, package builders, governance checks, and their cohesive support modules.

## Public Interface

Existing command-line entry files remain the public interfaces. Support modules are internal and preserve the established CLI arguments and imported names.

## Dependencies

Python standard library, project governance contracts, Canonical Portable assets, and the current package contract where declared by each entrypoint.

## Validation

Run the focused test module for each changed entrypoint, Python compilation, and the full modular-project-development checker.
