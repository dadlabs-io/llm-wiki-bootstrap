# Requirements: wiki-promote holds an entry whose frontmatter does not parse (task #312)

## Facts
- user confirmed (review page, 2026-12-29, P2, Accept): run the lint's own frontmatter check on each staged entry, and hold one that gives an error, in `--check` and in the promote loop.
- user confirmed (terminal, 2026-12-29): continue with the accepted suggestions, not the memory work.
- found in `raw/skill-suggestions/2026-12-29-mixed/proposals.md` (P2): on 2026-12-12 `wiki-promote --check` said "88 staged, 0 held" while one entry had a title with unescaped inner double quotes. It was promoted, and only the lint caught it afterwards.
- found in `scripts/wiki-promote.py`: `--check` and the promote loop both judge an entry by `_load_sidecar`, which never reads the entry itself.
- found in `scripts/_entry_checks.py`: `check_frontmatter_loadable` returns ERROR and WARNING findings. The lint reports both; `wiki-update.py` refuses to file on ERROR only.
- follows from the accepted proposal ("hold one that gives an error"): a WARNING (a ` #` that cuts a value short) does not hold an entry.
- found in the live staging folders (2026-12-29): the 11 entries staged in agentic-design all pass the check, so none becomes held by this change.
- found by a repository search: `_load_sidecar` is called only inside `wiki-promote.py`. `/wiki-cycle`, `/wiki-update`, `/wrap-up` and the `wiki-ingester` agent run the script and read its exit code and its `HELD` lines; both keep their meaning.
- found in `scripts/wiki-promote.py`: the held line ends "fix the sidecar and re-run", which would be wrong advice here, since the fault is in the entry.
- wiki `project/decisions/decision-frontmatter-loadability-gate-2026-09-08.md`: a skill or agent whose frontmatter does not parse is refused at install. This change applies the same check to a staged entry; nothing is reversed.
- wiki `project/troubleshooting/wiki-promote-held-back-bad-sidecar-instead-of-wiki-root-2026-09-14.md`: the existing hold (stays staged, reason printed, exit 4, `--check` exit 1) is the behaviour this one follows.
- found in `.do-code-change/archive/`: no earlier change record on this subject.

## Exclusions
- The script does not repair the frontmatter; it names the fault and leaves the entry staged.
- No other check of the entry's body or fields at promotion.
- `check_frontmatter_loadable` and the lint stay as they are. `wiki-update.py` and the installer change behaviour in no way but one, below. The line that lists the errors becomes a call to one shared function, with the same result (Mark, 2026-12-30, after review round 1; until then `wiki-update.py` was to stay untouched). The Pre-review lint reads whole changed files, so their older lint errors are cleared too, with no behaviour change; one of them was a real fault, fixed: the installer's GPU-check fallback crashed with a NameError instead of reporting no GPU (told to Mark, 2026-12-30, before the fix round finished; not asked).
- The existing holds (sidecar, checker, unsure repo) and `--reject-all` stay as they are.
- Entries already in the wiki are not touched.

## Decisions
- decision (Mark, 2026-12-30): `/wiki-promote` says how to release this hold (correct the entry's frontmatter, re-run), and the three other texts that act on `--check` (`/wiki-cycle`, `/wiki-update`, the `wiki-ingester` agent) each gain one clause saying the fault may be in the entry's frontmatter, not the sidecar. These are recorded as small wording changes in `tests/skills/PENDING.md`, and the behaviour is proven by a script test, with no paid run. Why: the hold is the script's work, and the skill's existing cases already cover a held entry. Alternative: a paid before-and-after run of wiki-promote's cases on both models, as the card's route names.
- decision (Mark, 2026-12-30): anything nobody has seen, such as an entry file that cannot be read, stops the command with the error. Why: one loud stop covers every such case. Alternative: hold that entry and carry on.
