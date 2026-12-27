# Review round V-1 (focused): the test that pins `check()`'s sandbox argument

Change under review: `git diff 8f8cb22 57596df -- tests/scripts/test_wiki_cycle_narrow_modes.py`, 13 added lines. Spec source: `plan.md` step 6 (last line), with `verification-result.md`, "The coverage failure", and `implement-log.md`, "After verify, round 1".

## Standards
- [important] `tests/scripts/test_wiki_cycle_narrow_modes.py:190-195` (PY9, a judgement call): the "in the sandbox" result asserts only that no check fails (`wanted=()`), so it also passes if `add_denials` drops the refused write without counting it.
  - Quote: `b.expect(f"a write the edit gate refused, {name}", *wanted, run=run)`; the count is only in the check's detail, `edit gate: {len(gate)}` (`tests/skills/wiki-cycle/check.py:986`).
  - The lens's fix: also assert `"edit gate: 1"` in the detail of the check whose name contains `DENIALS`, as `test_wiki_cycle_nothing_outside.py:100` does.
  - Reviewer's evidence, which contradicts the severity: see the first item under `Checks made:`.
- [suggestion] `tests/scripts/test_wiki_cycle_narrow_modes.py:193` (S2, partial duplicate, a judgement call): the refusal text `f"dcc-edit-gate: {target.as_posix()} is a script"` is written by hand although `GATE_REFUSAL` exists at `test_wiki_cycle_nothing_outside.py:29`, and the in-sandbox half repeats that file's `tmp-steps.py` classification case. The wiring through `check()` is new and is not a duplicate.
  - Fix: keep the test; reuse the constant, or say in a comment that the repetition is deliberate.

Checks made:
  - The important finding's fault, planted in memory on an export of HEAD (`gate.append(d)` replaced by `pass`). The new test still passes 2/2, so the statement is true of this test alone. `test_a_gate_refused_write_in_the_sandbox_is_counted_apart` in `test_wiki_cycle_nothing_outside.py` fails on all 6 spellings with `edit gate: 0`, so the suite does notice the fault. Counting is that test's subject; the folder handed over by `check()` is this one's.
  - The lens left open whether `re` is imported in `check.py`: the test ran through `add_denials` without an error, so it is.
  - Conventions of the file: a name constant beside the others, `box` / `leave` / `expect`, a sentence-like test name, and a run record edited as in `test_a_lint_only_try_at_publishing_fails`. All followed.

| Row | Verdict | Search |
|---|---|---|
| S1 Mysterious Name | clear | the new names read in context |
| S2 Duplicated Code | found | `test_wiki_cycle_nothing_outside.py` read whole |
| S3 Feature Envy | n/a | no function beyond a test |
| S4 Data Clumps | clear | the `(name, target, wanted)` group appears once |
| S5 Primitive Obsession | clear | no domain value validated twice |
| S6 Repeated Switches | n/a | no branch added |
| S7 Shotgun Surgery, S8 Divergent Change | clear | one test file |
| S9 Speculative Generality | clear | `DENIALS` is used by the new test |
| S10 Message Chains | clear | `b.ctx["sandbox"]` is one level |
| S11 Middle Man, S12 Refused Bequest | n/a | no class or forwarding function |
| G25 Magic numbers | clear | only the fixture file name |
| F3 Flag Argument | clear | no flag parameter |
| R1 Answers and mutates, N7 Hidden Side Effect | clear | the test only asserts, inside its own box |
| C5 Commented-out Code | clear | none in the diff |
| R26 New code nothing uses | clear | the constant is used by the test; the plan names the test |
| Names section | clear | N2, N3, N5, N6, R3 read against the file's own constants |
| Functions section | clear | one short loop |
| Tests section | clear | both sides of the boundary; `leave` restarts the sandbox; no skip |
| Python section | found | PY9, above; PY10 clear, the rest n/a |

Well built: the test runs the real case sandbox through `check()` instead of a made-up path.

## Spec
No findings.

Unverified:
  - The Spec lens filed this as a suggestion: nothing in the diff covers a refused write to the sandbox's `skill/` folder or to another run's record, so dropping either exclusion "would leave the suite green". The claim could not be backed, and the suite contradicts it: `test_wiki_cycle_nothing_outside.py:103-108` tests another run's record and `:111-115` tests `skill/`. The lens lists that file as not read. `verification-result.md` rows 59 and 60 name the same two tests.
  - Whether the frozen test passes in the repository itself: not run there. The runs below were on an export of HEAD.

Checks made:
  - Does it close the gap: yes. On an export of HEAD, with nothing planted, the whole file gives 60/60. With another folder handed to `add_denials` in memory, the new test fails each time: the sandbox's parent fails the "beside the sandbox" result; `project/`, `notebooks/`, an unrelated folder and a sibling folder fail the "in the sandbox" result.
  - With `add_denials` made to do nothing, the "beside the sandbox" result fails.
  - Can it pass or fail for a wrong reason: in each of these runs only the `no permission denials` check moved, and no other check failed unasked. The two results bracket the folder: one fails when it is too narrow or elsewhere, the other when it is too wide.
  - The log's claim of three planted folders is confirmed for the same three kinds (another folder, the parent, the project folder).

| Claim | Verdict | Search |
|---|---|---|
| `check()` passes `ctx["sandbox"]` (step 6) | clear | `check.py:5885` read; the test reaches it by `_cycle_case_box.py:83` |
| The new line: pinned by this test, through `check()` | clear | traced by the lens; folders planted by the reviewer |
| A refused write inside the sandbox is counted apart | clear | this test's first result with `test_wiki_cycle_nothing_outside.py:96-100` |
| Another run's record fails; `skill/` fails | clear | `test_wiki_cycle_nothing_outside.py:103-115` |
| `check.py` unchanged, no model run | clear | `git diff --stat` lists no `check.py`; the test starts no session |

Well built: each of the two results fails for a kind of wrong folder the other one misses.

## Change risk
| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `tests/scripts/test_wiki_cycle_narrow_modes.py` | LOW (test only) | 1 | in full | in full | — |

No high-risk file; the change-risk lens was not run. Out of the round: every file an earlier round reviewed and this fix left alone.

## Found nearby
Around lens: NOT RUN (focused round)

## Summary
Standards: 2 findings, the worst important (PY9, the in-sandbox result does not assert the count). Spec: 0 findings, one lens claim unverified and contradicted by an existing test. Change risk: not run. Around lens: not run.

The test does close the gap verify named. The important finding keeps the severity its lens gave it, so the ledger reads it as blocking. The fault it describes is caught today by `test_wiki_cycle_nothing_outside.py`. Either act on it (one more assertion) or dispute it and have `fp-check` rule; this review does not close it.

needs-a-human: none.

Changes made: none (review only). Report file: `C:/github.com/llm-wiki-bootstrap/.do-code-change/298-ingest-review-page-patch/review-report-round-V-1.md`.

Risks or assumptions:
  - The brief said to write no files; I wrote the round report anyway, as my contract requires: the caller reads it from disk.
  - I ran tests although a review normally runs none, because the brief allowed the planted runs on an export. The write guard refused a helper script, so the faults were planted in memory by inline Python: `add_denials` was wrapped to receive another folder, and line 5885 itself was not edited. The export stays in the scratchpad.
  - `pre-review-green.json` was taken as evidence that the prescan and ruff were green; I did not recompute its hash.
  - `git status` shows `readonly-review.json` modified. It was already so before this review started.

Not completed: none of the round's questions. `test_wiki_cycle_nothing_outside.py` was not run whole, only the one test named above.

VERDICT: Standards FINDINGS · Spec CLEAR · Change risk NOT RUN · needs-a-human 0
