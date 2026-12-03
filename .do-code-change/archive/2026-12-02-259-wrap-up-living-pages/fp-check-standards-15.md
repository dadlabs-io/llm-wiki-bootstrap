# fp-check — standards-15 (review round 2)

**Finding.** The editing session wrote the fix-round-1 `check.py` hunks itself and renamed baseline keys by hand, breaking `tests/skills/README.md` lines 17 and 21.

**How it was checked.** A general-purpose agent ran the fp-check skill on 2026-12-02 and wrote no project file.

**Result.** FALSE POSITIVE.
- **check.py.** Rebuilding it from `24e7c03^`, eval-case-writer `a3431731a3881b4fb`'s Block 1 and Block 2 (legacy-review), and writer `a1269d15b6345a08e`'s three NamedTuple edits reproduces the committed file byte for byte (after normalising line endings to LF).
- **Baselines.** Every changed entry equals what `as_baseline()` produces from runs `20261202-162137` and `20261202-163348` (the rerun of Opus's session-touched case): 8 of 8 match, key order included.
- **The third spawn.** Writer `a17d4df6b0bed03c5` refused the job ("review" is not one of its modes) and contributed nothing.

**Record gap.** The fix-round-1 record had none of the above. The writer replies were only in the session transcripts, and `implement-log.md` did not log the round. This file closes that gap.

```
VERDICT: standards-15 FALSE POSITIVE — gate 4 (Proof) FAIL: check.py at 24e7c03 equals 24e7c03^ with eval-case-writer a3431731a3881b4fb's Block 1/Block 2 spliced in plus writer a1269d15b6345a08e's three NamedTuple edits (rebuilt == committed: True), and every changed baseline entry equals as_baseline() of runs 20261202-162137 / 163348 (8 of 8 match)
```

Ledger: `standards-15 -> wontfix`, with this line as `--fp-verdict`.
