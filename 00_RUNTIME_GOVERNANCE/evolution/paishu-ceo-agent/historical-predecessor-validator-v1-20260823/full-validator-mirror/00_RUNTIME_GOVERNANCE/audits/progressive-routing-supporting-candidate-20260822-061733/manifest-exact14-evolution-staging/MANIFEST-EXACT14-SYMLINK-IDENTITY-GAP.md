# Manifest exact-14 symlink identity gap

The approved narrow correction completed and the targeted gate passed 57/57.
The single permitted full Portable-only validator then terminated normally in
149.451 seconds, but returned exit 1: 770 of 771 tests passed and the routing
and Governance Master evals remained fully green.

The remaining failure is a real candidate defect. `make_plan()` resolves the
generator path before `_check()` evaluates symlink identity. Resolution erases
the evidence that the supplied path was a symlink, so the required negative
case is incorrectly accepted.

Per the stop contract, this transaction does not patch the defect, does not run
a second full validator, and does not create a promotion proposal. A future
one-target staging correction must validate the original absolute generator
path before resolution and retain the symlink negative gate.
