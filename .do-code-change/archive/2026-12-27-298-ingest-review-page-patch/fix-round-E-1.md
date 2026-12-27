# Fix round E-1: hand-back

One finding was important (spec-14). 20 of the 25 are closed; five that only rename or reorganise are left open for a backlog card (Mark, overnight question A3).

## spec-14: the talk starts from the page the builder makes
A stricter test check by the case writer (`case-writer-round-E-1.md`), no new branch in shipped code.
`test_the_talk_starts_from_the_builders_page`; paid rerun `20261227-111333`, pass on both models, $1.46.
Search: `PLANTED-OLD-PAGE` in `tests/`; the older kinds that keep the planted text test that a page is left alone, so it stays there.
Docs: no documented behaviour changed

## spec-15: asking must be about a new page
A stricter test check by the case writer (`case-writer-round-E-1.md`), no new branch in shipped code.
`test_the_wording_of_a_page_that_is_gone`.
Docs: no documented behaviour changed

## spec-16: ordinary wordings of a page that is gone pass, unrelated ones fail
A stricter test check by the case writer (`case-writer-round-E-1.md`), no new branch in shipped code.
`test_the_wording_of_a_page_that_is_gone`.
Docs: no documented behaviour changed

## spec-17: a commit in every new kind stays in its notebook
A stricter test check by the case writer (`case-writer-round-E-1.md`), no new branch in shipped code.
`test_a_commit_that_leaves_the_notebook_fails` and the stray file in the rebuild tests. Search: `any commit is scoped`; the older kinds now call the same function.
Docs: no documented behaviour changed

## spec-18, standards-27: a fallbacks line needs its four fields in every kind
A stricter test check by the case writer (`case-writer-round-E-1.md`), no new branch in shipped code.
`test_the_outcomes_of_a_page_that_cannot_declare_db`, a line of three fields.
Docs: no documented behaviour changed

## spec-19: a later row's content is looked for in every message
A stricter test check by the case writer (`case-writer-round-E-1.md`), no new branch in shipped code.
`test_the_outcomes_of_a_talk_on_a_page_never_published`. The part about a title followed by other words is not taken: listing the titles is allowed.
Docs: no documented behaviour changed

## spec-20: the order of publishing and row one is recorded as not checked
One-line correction, no new branch.
The run record cannot order a message against a publishing call.
Docs: tests/skills/PENDING.md, the task #298 row

## spec-21: the notebook and run id are read in the final reply
A stricter test check by the case writer (`case-writer-round-E-1.md`), no new branch in shipped code.
`test_the_outcomes_of_a_talk_on_a_page_never_published`, the names only in earlier messages.
Docs: no documented behaviour changed

## spec-22: the reason must say that the colour role is missing
A stricter test check by the case writer (`case-writer-round-E-1.md`), no new branch in shipped code.
`test_the_outcomes_of_a_refused_rebuild`.
Docs: no documented behaviour changed

## spec-23, standards-35: the kept test names both commit checks, and `version()` says that it is logged
One-line correction, no new branch.
Docs: no documented behaviour changed

## spec-24: the rebuild writer's questions are answered in the log
One-line correction, no new branch.
`implement-log.md`, Fix round E-1.
Docs: no documented behaviour changed

## standards-25: one function lists the commits
Refactor, no new branch.
`_commit_lines`, used by both.
Docs: no documented behaviour changed

## standards-26, around-4: the nested page builder is gone
Refactor, no new branch.
`_seed_page` is called instead.
Docs: no documented behaviour changed

## around-5: one function registers a notebook
Refactor, no new branch.
`_register_notebook`, used by both.
Docs: no documented behaviour changed

## around-6: one function finds the page builder's runs
Refactor, no new branch.
`_rv_builder_runs`, used by both.
Docs: no documented behaviour changed

## standards-29: the sandboxes' folder is made by the runner of the tests
Refactor, no new branch.
`run_tests` makes and removes it. Loading the suite and replacing its search command stay at import.
Docs: no documented behaviour changed

## standards-30: the unused parameter is gone
One-line correction, no new branch.
Docs: no documented behaviour changed

## Added by Mark in this round: the page after a failed `db` declaration
His answer C to overnight question 4. `skills/wiki-cycle/reference.md`, "Published but `db` not declared": when the session has just published the page, it is built again with the corrected report and sent to the same link. The plan is amended in place (Implementation Decisions; scenario row 1), and the doubt cycle is in the run's doubt log. Red: the saved sessions of `20261227-001633` scored with the new check, both failing on it alone (the page reads "Fallbacks: none"). Green: see `implement-log.md`. The wiki-cycle usage page and `CHANGELOG.md` are corrected.

## Left open
The shared small harness of the two test files, one table from kind to its functions, the unnamed 6 and -2, the word "box", and one inline condition.

## Checks
- The kept test: 127 of 127 (92 before), narrow modes 58 of 58.
- Last night's 18 saved sessions scored again, no model run: 15 pass every check; the three others fail as they should (Sonnet on the old text, on the tool; the two of `20261227-001633`, above).
- Ruff clean.
