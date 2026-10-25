# Manifest exact-14 Live Agent sync A2 proposal

Status: `waiting_user_a2_and_home_platform_permission`;
`mutation_authority=false`.

The proposed transaction mirrors nine verified Portable Agent resources into
the personal Live Agent: four no-overwrite creates and five exact-preimage
replacements. Two root-level Live-only compatibility files are outside the
target set and protected by the non-target boundary digest.

The workspace apply entry performs read-only preflight by default. Its `apply`
subcommand additionally requires a mode-0600 hash-bound authorization and must
be invoked only after the host grants independent HOME platform permission.
Any transaction or receipt failure restores five preimages and removes only
the four files created by that transaction; identity drift blocks destructive
compensation.

This proposal does not authorize execution. Queue rev111, the fourteen real
Manifest targets, Current, runtime-version, all other HOME resources, provider
state, permissions, and publication remain outside scope.
