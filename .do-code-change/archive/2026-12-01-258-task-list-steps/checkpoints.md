# Checkpoints — 258-task-list-steps

## Requirements confirmation — 2026-12-01

Put to Mark in the terminal: Decision 2 (phase line) as the one question, background first; Decisions 1, 3-11 shown as a list for objection, not asked, under his rule "when he asks and the pick is clear and small, act on it" (memory dont-ask-when-recommendation-is-clear, 2026-11-30); none objected to.

- Decision 2, verbatim answer: "we will not touch existing ones (unless we decide to when we open) this would just be for new ones"
  - Recorded as: the recommendation (a phase line is not a step: not counted, not tickable by command). Existing cards are left as they are (already an Exclusion: no migration); new cards put the do-code-change phases as numbered steps (as #258 does), so phase lines stop being written.
- Decisions 1, 3, 4, 5, 6, 7, 8, 9, 10, 11: the recommendation, as written in requirements.md.

Load-bearing (non-binding opinion): moderately — the script every bot's task list runs on; the format itself does not change.

Size: full — the change touches what is used outside it (Stack.check feeds wiki-lint-mechanical.py and every write; a new refusal is added). Mark: "full yes".
Branch: features/258-task-list-steps — Mark: "full yes".

## Plan confirmation — 2026-12-01

Red-team round 1 put to Mark in the terminal, one at a time, background first. Plan errors 4, 5, 6 applied by the planner without a question.

- K1 (`## Steps` headings), options (a) recognise `#+ Steps` / `#+ Log` too [my pick] / (b) step commands refuse on such a card. Answer verbatim: "a"
- K2 (note on an already-ticked step): shown, not asked, my pick: exit 2, nothing written, when `--note` is given on an unchanged step. No objection.
- K7 (indented continuation lines): shown, not asked, my pick: insert after the last box line's indented continuation lines. No objection.
- K3 / plan Decision needed 1 (eval rows), options (a) skill says use `step` first, hand edits still allowed; cases check the command was used (no Write/Edit on the card) and a tick note lands in the Log [planner's and my pick] / (b) #108 loss-only rows. Answer verbatim: "a"

Next: the planner revises plan.md in place (plan errors K4-K6, answers K1, K2, K3, K7), then a red-team of the revision.

Load-bearing (non-binding opinion): moderately — K1 and K3 decide which cards the commands work on and whether the tests can catch a regression.

## Plan confirmation, final — 2026-12-01

Red-team rounds 2 and 3 found only plan errors (applied by the planner; plan-red-team-2.md, plan-red-team-3.md). Mark asked whether any review comments were outstanding: answered none (every round-1 to round-3 finding applied or decided). Step 7 Trivial stakes: yes (docs only) shown with the plan. Asked: start coding (my pick) or another red-team. Answer verbatim: "start codinog yes"

Load-bearing (non-binding opinion): moderately — the shared task script; the format is unchanged.

## Implement, orchestrator ruling — 2026-12-01

- Step 1 hand-back gap: on `add`, the details-guard refusal pointed to `step <N> add` for a card never written. Ruling (wording only, no new mechanism): the message says to add the task without the heading line, then use `step <id> add`; fixed in the step 2-4 dispatch with a test.
- name-review.md flags (over-claiming names such as `..._byte_identical`): left for review round 1 to judge.

## Implement, orchestrator ruling — 2026-12-01 (install)

- Plan step 8 ends in a re-install; Mark decided earlier the same day that every improver-pass card deploys together in task #269 ("add a task to deploy them (after we complete all 11)"). So this run does not install: step 8 stops after the green run; the install is #269.

## Review round 1 — 2026-12-01

- Reviewer labelled 7 findings [minor], which review-ledger.py refused (exit 2); sent back to the reviewer, relabelled [suggestion]; recorded: 14 findings, 1 blocking (standards-1).
- standards-1 (eval checker still six rules): plan.md had left `_card_rules` and its "the six rules hold" row on purpose (baseline churn). Ruling, told to Mark in the terminal before the fix round: fix it — rule 7 added to the eval checker, the row renamed "the seven rules hold" in check.py and both baselines (a name change, no paid rerun). This reverses the plan's out-of-scope line; plan.md is rewritten to match.
- spec-4 (four cases, three kinds, not the plan's three cases / one kind): ruling, accepted — the orchestrator asked the case-writer for four cases (tick, tick with a note, add, show), and its format needs one kind per check; plan.md step 8 rewritten to match.
- Fix round 1 also takes the suggestions standards-2, -3, -4 and spec-1, -2, -3. The nits stay open (non-blocking).

## Verify FAIL, bar unmoved — 2026-12-02

- verification-result.md: VERDICT FAIL, bar unmoved (floor-guard exit 1), two hits; every other layer PASS (tests-bite OFF by the signed on-demand setting).
- [silenced-checker] `# noqa: BLE001` on the new test driver's `except Exception` (tests/scripts/test_task_cards.py:1181): fixed by the orchestrator (no linter is configured in this repo, the marker silenced nothing; the reason kept as a plain comment); test_task_cards.py 264/264 after.
- [unfinished-work] INSTALL-INVENTORY.md row 107 (`wiki-lint-mechanical.py`): false positive. The row already quoted `TODO:` at b173e0f (it documents what the lint flags); the change only edits "six" to "seven" on that line, and floor-guard matches `TODO` anywhere on a changed line. A rewording that keeps the word still matches; the original wording is kept. Skill suggestion filed (constraint-driven-development). Put to Mark as a named exception.
- Mark, verbatim: "that sounds valid to skip - is that because it looks for TODO and in that file we are explaining TODO?" Answered yes. Approved: the bar-unmoved layer stays a named FAIL for the INSTALL-INVENTORY.md row 107 false positive, with this approval beside it.

## Finishing decision — 2026-12-02

- Verify: every layer PASS except bar-unmoved, a named FAIL approved by Mark (INSTALL-INVENTORY.md row 107, a quoted TODO; entry above). Tests-bite OFF by the signed on-demand setting, hand pass 69/70 + 1 equivalent.
- Options put: (a) open a PR and merge it, step commits kept [my pick] / (b) merge locally. Answer verbatim: "a"
- Record tags (shown, not objected to): code-change, group skills, new tag `task-list` (a row added to project/code-changes/README.md), `wiki-lint`. Revises an earlier recorded change: no (task-card changes #89, #101, #108 predate the archive).
- No install in this run (task #269). Pushing llm-wiki-bootstrap is authorised (Mark, 2026-12-01).
