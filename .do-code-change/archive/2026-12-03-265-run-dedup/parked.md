# Parked — 265-run-dedup

- A triage "second copy" mark naming a first-copy URL the notebook does not know: beyond refusing it loudly, what should
  happen? Came up at Requirements confirmation, Decision 5; Mark: "dont worry abotu this yet just log it and we cna
  discuyss". Outside this change: its answer adds no behaviour to this run's build.
- Every wiki-cycle run ends with `_inbox/proposed/` (and the staging folders) empty: Mark, Decision 9, "Staged should be
  clean when we are done. We should noit be leaving artifacts in those folders". Today Step 5.5 leaves entries when
  `confirm_before_promote` is true. Wider than this change (it affects every staged entry, not only copies): a task of
  its own.
