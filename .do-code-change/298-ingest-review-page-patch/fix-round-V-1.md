# Fix round after verify, 1: hand-back

Verify's coverage layer had one `none` row (plan step 6, the sandbox `check()` hands over): one test added, no code changed. Its review, V-1, found the count of refusals not asserted.

## standards-69: the test also asserts how many refusals the check counts as the gate's
One-line correction, no new branch.
Docs: no documented behaviour changed

## Left open
The refusal text written by hand in two test files (`parked.md`).
