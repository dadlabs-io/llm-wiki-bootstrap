# Plan — 258-task-list-steps

Classification: **vertical slice**. Step 1 already gives a user something to try (`set --details` text holding a `**Steps**` line is refused); each later step adds one more command or view on the same card format. Not a wide refactor. Fixed point: b173e0f (`scope-baseline.json` at implement). Mutation is on demand (`.claude/do-code-change.json`, signed Mark 2026-11-20): a hand pass after the last code step, under Testing Decisions. No schema step, no `speed` entry.

## Problem Statement

A session that sends `--details` text holding a `**Steps**` or `**Log**` line stacks a second copy of the section on every call (investment-agent #84: 8 copies; #25), and the details split only sees a bare heading, so about 25 of 67 cards written `**Steps** (note)` can lose their Steps to `--replace-details`. Steps are ticked and added by hand-editing the card, which is how the stacking starts, and `show` gives no progress per card.

## Solution

Keep the card format. One recognizer says what a Steps/Log heading line is (the bold form by its start, so `**Steps** (note)` counts, and a Markdown heading `## Steps` of any level); the details guard, the details split, the log, the new duplicate-section rule and the step commands all use it. Add `step <N> add | tick | untick`, a `Steps` column and a current-step part on the NOW line in `show`, rule 7 in `check` (two Steps or two Log headings), and a separate size warning (over 10 steps) that never fails a write or `check`. Docs and the skill say to use the commands; eval cases prove a session does.

## Implementation Decisions

All of this is `scripts/_task_cards.py` (`tc`) unless named; `wiki-tasks.py` is the CLI.

**Recognizer.** `heading_of(line) -> str | None`: `s = line.strip()`; returns `"Steps"` or `"Log"` when `s.startswith("**Steps**")` / `s.startswith("**Log**")`, or when `re.match(r"#+\s+(Steps|Log)\b", s)` (a Markdown heading of any level, optional trailing text, case-sensitive), else `None` (Mark's answer K1 (a), 2026-12-01: five real cards, e.g. llm-wiki-bootstrap #188, head the list `## Steps`). Used by `Card._split` (the details end at the first such line), `Card.add_log` (finds its Log by it; replaces the exact `.strip() == "**Log**"` test), `new_details`, rule 7, `steps()` and the step commands, so the bold and the Markdown forms behave alike everywhere. A heading the commands create is always the bold `**Steps**` / `**Log**`. Accepted side effect: a details line starting `**Log**`, or a Markdown heading line `# Steps ...` / `## Log ...`, in prose is refused and cuts the details.

**Details guard** in `wiki-tasks.py new_details`, the one place `add`, `set` and `done` share: when `--details` (with or without `--replace-details`) or `--append-details` text holds a line where `heading_of` is not None, raise `UserError` (exit 2, nothing written). The message names the line (cut at 80 characters) and points to `step <N> add "<title>"` for Steps and `log <N> "<text>"` for Log. The guard runs before the #101 refusal. It refuses heading lines only: loose `- [ ]` lines and a heading mid-line pass (requirements Exclusion). On `add`, the card is built before `_apply` raises and nothing reaches `save`, so no file is written and next-id is unchanged.

**Steps iterator.** `class Step(NamedTuple): idx: int; label: str; done: bool; text: str`. `Card.steps() -> list[Step]`: the Steps section is the lines from the first Steps heading to the next Steps or Log heading after it, else the end of the body (one rule: a second Steps section is never counted); a line is a step when it matches `^\s*[-*]\s+\[([ xX])\]\s*(.*)$` and holds exactly one `[ ]`/`[x]` box in the whole line (two or more is a phase line and is skipped); `idx` is its index in `self.body.split("\n")`, `text` is the part after the box, `done` is the box. `label_of(text)`: first whitespace-separated word, `.rstrip(".:)")`, kept only if it contains a digit, else `""`. Show, the size warning and `add` all use `steps()`; no second parser.

```python
LABEL_RE = re.compile(r"^([A-Za-z]*)(\d+)")
def next_label(labels):  # labels: the non-empty labels, in file order
    m = [x for x in (LABEL_RE.match(l) for l in labels) if x]
    return "1" if not m else m[-1].group(1) + str(max(int(x.group(2)) for x in m) + 1)
```
(`A2` then `A3`; after only `5.1` the next is `6`; no labelled step gives `1`.)

**Step commands** (one `step` subparser: `n` int, `action` in `add|tick|untick`, `arg`, `--label`, `--note`). `arg` is the title for `add` and the label for `tick`/`untick`. `--label` with `tick`/`untick` and `--note` with anything but `tick` is `UserError` (exit 2). All three go through `find` (unknown card: exit 2, `no card #N`), refuse (exit 2, names `check`) a card with two Steps or two Log headings, whatever the action (`add`, `tick`, `untick`, with or without `--note`), and write through `stack.touch(c, today)` then `stack.save(before)` like every other command, except the unchanged return of `set_step` (below), printing the changed line then `tasks_dir=`.
- `Card.add_step(title, label) -> str`: returns the line written, `- [ ] <label>. <title>`. New line goes after the last box-holding line (any indent, phase line included) of the Steps section and after that line's continuation lines (the non-box lines indented under it, up to the first blank or less-indented line, K7), top-level; with no box line, directly under the heading with one blank line between (insert it when missing). With no Steps heading: `details + [""] + ["**Steps**", "", line]`, then `[""] + rest` when a Log follows (no leading blank when the details are empty). Title: stripped, empty or holding a newline is refused. Explicit `--label` must hold a digit and no white space, and must not equal (case-insensitive) a label on the card: refused. No `--label`: `next_label` over the card's non-empty labels.
- `Card.set_step(label, done) -> tuple[str, bool]`: matches non-empty labels, case-insensitive; empty argument or no match is `UserError` listing the labels on the card; two matches is `UserError` naming both lines; changes only the first `[ ]`/`[x]` on that line (`re.sub(..., count=1)`), the rest of the body byte-for-byte. Returns the line and whether it changed. **When unchanged (already ticked / unticked) and no `--note`, the command prints that and returns 0 before `touch` and `save`**, so `updated` is not touched (`run_command` touches at its end for every other command; the step branch returns early). **When unchanged and `--note` is given: `UserError`, exit 2, nothing written, the message saying the step is already ticked** (or unticked), so a note is never dropped silently (K2).
- `tick --note "<t>"`: after the tick, `c.add_log(f"{today}: step {label}: {' '.join(t.split())}")` (label as written on the card). Without `--note`, no Log line. An empty `--note` is refused.
- `add` past 10: after the changed line, `warning: #<N> now has <k> steps; <SPLIT_ADVICE>` on stdout, still exit 0, when `len(steps()) > STEP_LIMIT`.

**Size warning is never in `check()`.** `STEP_LIMIT = 10` and `SPLIT_ADVICE = "a task is a small piece with about 8-10 steps: split it into smaller cards"` (one source, used by `add` and by `check`). `Stack.size_warnings() -> list[str]`: `warning: <file>: <k> steps (more than 10): <SPLIT_ADVICE>` per card with `list` current or backlog and `len(steps()) > STEP_LIMIT`. `Stack.check()` and `Stack.save` never see it, so a write is never refused for size and the lint's `**Task cards**: 0` line is unchanged. `wiki-tasks.py check` prints the errors (exit 1) or the ok line (exit 0), then the warnings, then `tasks_dir=`; the exit stays 3 when ORDER.md has no cards.

**Rule 7** in `Stack.check()`: per readable card, `rule 7: <file>: 2 **Steps** sections (one is allowed; merge them by hand)` and the same for `**Log**`, when the count of `heading_of` lines (bold or Markdown form together) exceeds 1. `save` already refuses a new one and lets an existing one pass unrelated writes; no command can add a second heading, so the refusal is proved at seam (b) (step 2). The success line becomes `ok: the seven task rules hold (N cards checked)`; the same word change in the `_task_cards.py` and `wiki-tasks.py` docstrings and usage, and `wiki-lint-mechanical.py` line 988 (`_None — the seven task rules hold._`). No form rule on Steps lines (Mark #108): unlabelled lines, odd or duplicate labels, phase lines, indented sub-bullets are never flagged.

**`show`.** `render` adds a `Steps` column after `Status` in both tables (`| # | Task | Owner | Status | Steps | P | Next / waiting on |`, 7 separator cells), cell `<done>/<total>` from `steps()`, empty with no steps. NOW line keeps its start `NOW: #<id> <title> (<status>, owner <owner>)` and appends ` - step <k> of <total>: <text>` where `k` is the position of the first not-done step among `steps()` and `<text>` is that step's `text` cut at 80 characters with `...`; all ticked: ` - all <total> steps ticked`; no steps: the line exactly as today. `show <N>`, `--details`, `--waiting` unchanged.

**Helpers.** Reused: `Card.add_log`, `Stack.find`, `Stack.touch`, `Stack.save(before)`, `tc._cell`, `today_label`, `UserError`. Searched for `checkbox`, `\[ \]`, `\[x\]`, `Steps` in `scripts/`: found only `SECTION_MARKS` (`_task_cards.py:53`) and `_split` here (and agent-builder's `parse.js`, outside this repo): no existing step parser. `heading_of` replaces `SECTION_MARKS`, which is deleted in step 1 (no dead code). So `steps()`, `heading_of`, `label_of`, `next_label`, `add_step`, `set_step` are new and shared by the commands, `show`, `check` and the warning. No look-alike to migrate in scope.

## Testing Decisions

Seams: (a) `wiki-tasks.py` as a subprocess on a scratch `--tasks-dir` through the test file's `run`, `card`, `snapshot` helpers (every command and refusal, with a refusal asserting `snapshot` unchanged); (b) `_task_cards` imported directly, as the slug checks do (`steps()`, `label_of`, `next_label`, phase line, indented sub-bullet, the `6.4.12b` label, rule 7's save refusal via `Stack.save(before)`); (c) the lint as a subprocess (`run_lint`) for rule 7 and for the clean line staying clean past a warning; (d) the eval harness `tests/skills/run_skill_test.py task-list` for the skill's behaviour.

Proving command for steps 1-6: `uv run python tests/scripts/test_task_cards.py` (a standalone script: module-level checks, `sys.exit(1 if failed else 0)`, last line `N/N passed`). The brief's `uv run pytest tests/scripts/test_task_cards.py` does not fit it (collection would execute the module and its `sys.exit`); I did not run either, I read the file. New checks go in a new `# --- steps` section before the final summary, on fresh scratch stacks (`seed` plus hand-written cards with bare and noted headings, a phase line, 12 steps, none), so the seeded checks keep their numbers. Whole `tests/scripts` suite at the end of each step (the loop in the 243 and 255 runs).

Test updates for old behaviour: the old `show` header text and the old `ok: the six task rules hold` line are asserted nowhere in `tests/scripts` (the checks use prefixes: `"NOW: #20 "`, `"| 5 | Swap the embedding model | main |"`, `"ok" in stdout`), so none changes; the new column, line and wording get their own checks.

Hand mutation (not a step; `.claude/do-code-change.json`): after step 6 is green, on a scratch copy, one change at a time, pattern of `.do-code-change/archive/2026-11-20-243-framework-docs-master/hand-mutation.py.txt`: recognizer `startswith` to `==`; guard dropped from `--append-details` / from `done`; `add_log` back to the exact test; phase-line skip dropped; `next_label` using count + 1 or the first number; case-insensitive match dropped; the ambiguous-label branch dropped; the early return before `touch` removed; `set_step` replacing every box; rule 7 for Log only; `> STEP_LIMIT` to `>=`; the `list: done` exclusion dropped; warnings moved into `check()`; the NOW position `k`; `add` placing the line after the heading instead of the last box; the Markdown branch of `heading_of` dropped. Script and result saved in the run folder; each survivor explained in `implement-log.md`.

manual: step 7 — each doc line read against the code it describes and the printed messages (docs point to the script's text, never copy a message); `uv run python scripts/new-wiki.py --phase docs --check` clean, over the three pack pages and the usage pages.
manual: step 8 — the red and green eval runs and the baseline diff, recorded in `implement-log.md` (the cases are written by `eval-case-writer`, never the editing session).

## Out of Scope

- Parts of a task (other cards making up a bigger one, NOW showing two levels): #270. No migration or rewrite of any existing card; no `step remove|rename|move|set`; no `done`-time check of unticked steps; no refusal of loose `- [ ]` lines in details; no way to tick an unlabelled step or a phase line by command; no change to `log`, `wrap-up`, the SessionStart hook, `wiki-triage`, or `show <N>`.
- Look-alikes outside Scope, named and not migrated: `tests/skills/task-list/check.py`'s own `_split_body` (an independent oracle by design); `tests/skills/wrap-up/check.py`'s six-rule parser; agent-builder's `mods/task-list-view/hooks/parse.js` (its half is told to agent-builder: it counts a phase line as one step, so its number can differ by one from `show`'s on cards like investment-agent #93).

## Scope

- scripts/_task_cards.py
- scripts/wiki-tasks.py
- scripts/wiki-lint-mechanical.py
- tests/scripts/test_task_cards.py
- tests/skills/task-list/cases.json
- tests/skills/task-list/check.py
- tests/skills/task-list/baseline-opus.json
- tests/skills/task-list/baseline-sonnet.json
- tests/skills/task-list/fixtures/**
- skills/task-list/SKILL.md
- skills/task-list/wiki-seed/task-list.md
- skills/wiki-lint/SKILL.md
- skills/wiki-lint/wiki-seed/wiki-lint.md
- wiki-seed/commands.md
- wiki-seed/llm-wiki.md
- wiki-seed/user-guide.md
- INSTALL-INVENTORY.md
- CHANGELOG.md
- .do-code-change/258-task-list-steps/

Outside the repository (the scope guard cannot see it): the global toolset's how-to copies follow by the re-install (`-RefreshOnly`, then `--mode status`, then commit `notebooks/global-toolset` in project-notebooks by path).

## Invariants

- #101: `--details` on a card with details is refused without `--replace-details`, options named, card untouched, `done` not marked — `test_task_cards.py` lines 246-252, green and unedited each step.
- A write that adds a breach is refused (rule 5 case, lines 199-202); a breach already there does not block an unrelated write (line 321, plus a new check with a two-Steps card present).
- The six existing rules still hold: the rule-by-rule `edits(...)` checks (lines 289-315).
- `NOW: #<id> ` still starts the line: lines 147, 167, 208. The log format `- <date>: <text>`: line 241. A card with no steps shows no step part.
- The lint's clean line is unchanged by the size warning: line 377 (`**Task cards (`tasks/`)**: 0`) with a 12-step card present (new check).
- **Comparison rule** (one rule, used by every byte check below and in steps 3 and 4): body compared as bytes, front matter compared as parsed fields with `updated` excepted (`Card.text()` rewrites front matter in FIELDS order, so scratch cards are never compared by file bytes).
- A tick or untick changes one box on one line and nothing else (new check, step 3, by the comparison rule): without `--note` the body differs in that one box only; with `--note` the body differs in that one box plus the added Log entry line and nothing else, except on a card with no Log, where `add_log` also adds a blank line, the `**Log**` heading and a blank line before the entry (four added lines in all). A `step add` changes the body by exactly the one added line, with two stated exceptions: a card with no Steps section also gains a blank line, the `**Steps**` heading and a blank line (and the blank line before a following Log); a Steps heading with no blank line under it and no box line gains the one blank line between the heading and the step (step 4, same rule). A card over 10 steps (the 12-step test card, and the 20+ line shape of #93) is untouched by every command except the one named.
- A phase line is never counted, ticked or written by a command (new checks, steps 3-5).

## Decisions needed

None. Settled by Mark at plan confirmation (2026-12-01, `checkpoints.md`): K1 (a) the recognizer takes Markdown headings too; K2 exit 2 on a note for an unchanged step; K3 (a) the skill says use `step` to tick or add a step (hand edits still work), and the new eval cases grade (a) the card was not changed with Write/Edit (`_hand_edits(run)`) and (b) with a note, the Log holds `step <label>: <note>`; K7 insertion after continuation lines.

## Steps

1. **A Steps/Log heading is recognised by its start, and `--details` text holding one is refused** (`heading_of`, `_split`, `add_log`, `new_details`; `SECTION_MARKS` deleted, nothing else reads it) — done when the new checks in `tests/scripts/test_task_cards.py` pass (run `uv run python tests/scripts/test_task_cards.py`), P1's first test red before the code.
   - Expected: on a card with a bare `**Steps**` and a card headed `**Steps** (plan: x)`, `set <N> --details "x\n**Steps**\n- [ ] 1" --replace-details` exits 2, the card byte-identical; `--append-details` and `done --details` the same; `add "T" --details "a\n**Log**\nb"` exits 2 with no card file and next-id unchanged; `--details --replace-details "new"` on the noted-heading card replaces only the details and keeps the Steps; `log <N> "x"` on a card headed `**Log** (2026)` appends under it, one `**Log**` section.
   - Also: `set --details "x\n## Steps\n- [ ] 1" --replace-details` exits 2 the same; `log <N> "x"` on a card headed `## Log` appends under it, one Log section.
   - Failures: a details text with `**Steps**` mid-line, `**Logs**`, or loose `- [ ] x` lines is accepted (nothing in it is a heading line); `--details ""` still clears details; the message names the offending line and `step`/`log`.
   - Invariant: #101's refusal (lines 246-252) and the log format (line 241) stay green and unedited.
   Trivial stakes: no

2. **`check` flags two `**Steps**` or two `**Log**` sections (rule 7), and the texts say seven** (`Stack.check`, the `ok:` line, docstrings including `tests/scripts/test_task_cards.py` line 8 "runs six rules", lint line 988) — done when the new rule-7 checks pass, P1's second test red first.
   - Expected: a card with two bare Steps headings, one bare and one noted, or two Log headings: `check` exits 1 listing `rule 7: <file>: 2 **Steps** sections ...`; a set of unique cards prints `ok: the seven task rules hold (N cards checked)` exit 0; the lint report lists the rule-7 line and `--strict` exits 1; a card with `**Steps**` and `## Steps` counts as two; seam (b): a direct `Stack` import, a body given a second `**Log**`, `save(before)` raises `UserError` naming rule 7 (no command can add one, so no CLI test).
   - Failures: a card with a hand-edited Steps (odd labels, phase line, indented sub-bullets, no blank line under the heading) passes `check`; a rule-7 breach already on a card does not block an unrelated write (exit 0).
   - Invariant: lines 289-315 and 321 stay green.
   Trivial stakes: no

3. **`step <N> tick <L> [--note]` and `untick <L>`** (`Step`, `steps()`, `label_of`, `set_step`, the `step` subparser) — done when the new tick checks pass.
   - Expected: on a card of 4 steps `A1.`..`A4.` (one blank line under the heading in one scratch card, none in another; a noted heading in a third), `tick a2` sets only that box, prints the changed line and `tasks_dir=`, `updated` is today, the body byte-identical but the one box, the front matter equal as parsed fields (the comparison rule, Invariants); `tick A2 --note "tests green"` also adds `- <today>: step A2: tests green` to the Log (created when the card has none); `untick A2` restores the box; a `5.1 ` and a `6.4.12b ` label tick; an indented step ticks; `tick` without `--note` writes no Log line.
   - Failures (each exit 2 and `snapshot` unchanged unless noted): unknown or empty label (message lists the labels on the card); a label on two lines (both lines named); an unlabelled step (`- [x] Finish`) and a phase-line box are not matched; unknown card `#N`; two Steps or two Log headings on the card, with or without `--note` (the rule in "Step commands"); `--label` with `tick`, `--note` with `untick`, empty `--note`. Already ticked / unticked without `--note`: exit 0, says so, nothing written, `updated` not touched; with `--note`: exit 2, `snapshot` unchanged, message says already ticked/unticked.
   - Invariant: the 12-step card and a #93-shaped card (phase line, 17 numbered, 2 unnumbered) have bodies byte-identical except the one box (comparison rule; with `--note`, the one box plus exactly one Log line); the phase line is never a match.
   Trivial stakes: no

4. **`step <N> add "<title>" [--label L]`** (`next_label`, `add_step`) — done when the new add checks pass.
   - Expected: after `A1.`..`A3.` the new line is `- [ ] A4. <title>` right after the last box line, before the blank line and `**Log**`; with `1.`..`3.` it is `4.`; after `5.1 ...` it is `6.`; with no labelled step it is `1.`; `--label X9` is used as given; a card with no Steps section gets `**Steps**`, a blank line and the step, above `**Log**` (or at the end), with one blank line before the heading; a step with an indented non-box continuation line under it gets the new line after that continuation, not between; a heading with no box line gets the step under it, with one blank line inserted between when the heading had none (the second stated exception to "exactly the one added line", Invariants); the 11th and each later step prints `warning: #N now has <k> steps; ...split it into smaller cards` after the changed line, exit 0, line written; a card with 12 steps, a phase line and indented sub-steps keeps every other line byte-for-byte (comparison rule: body bytes, front matter by parsed fields, `updated` excepted; the body differs by the one added line only).
   - Failures (exit 2, `snapshot` unchanged): empty title, title with a newline, `--label` already on the card (any case), `--label` with no digit or with white space; unknown card; two Steps or two Log headings (the rule in "Step commands"); `--note` with `add`.
   Trivial stakes: no

5. **`show` gives each card's steps and NOW's current step** (`render`) — done when the new show checks pass.
   - Expected: both tables carry `| Steps |` after `Status`, cell `2/4` for a card with 4 steps and 2 ticked, `7/7` when all ticked, empty with none, the phase line not counted (a #93-shaped card shows `19/19`-style counts without it); NOW reads `NOW: #20 <title> (doing, owner main) - step 3 of 4: A3. <text>`, cut at 80 characters with `...`; all ticked gives `- all 4 steps ticked`; a NOW card with no steps is exactly the old line.
   - Failures: a NOW card whose steps are all unlabelled still names its first open step by its text; a card with two Steps headings still shows (counts the first section only, ending at the second heading; no crash).
   - `## Steps` card (a copy of llm-wiki-bootstrap #188's shape: `## Steps`, four boxes, `**Log**`): `step add` adds a fifth box in that section (no second heading, rule 7 clean), `show` counts `n/5`, `set --replace-details` keeps the list and Log.
   - Invariant: lines 147, 148, 167, 176, 208 stay green and unedited (the line still starts `NOW: #<id> `; the backlog row prefix `| 5 | Swap the embedding model | main |`).
   Trivial stakes: no

6. **`check` lists cards over 10 steps as a warning only** (`STEP_LIMIT`, `SPLIT_ADVICE`, `Stack.size_warnings`) — done when the new size checks pass.
   - Expected: with a 12-step current card and a 12-step backlog card, `check` prints `warning: <file>: 12 steps (more than 10): ...` for each, after `ok: ...`, exit 0; a card of exactly 10 is not listed; a `list: done` card of 20 steps is not listed; with a rule-7 error present the errors print, exit 1, warnings after; `step add` past 10 still writes (step 4); the lint prints `**Task cards (`tasks/`)**: 0` with the 12-step card present.
   - Failures: a hand-edited 93-step card (the investment-agent shape) never makes any command refuse or `check` exit non-zero; a write is never refused for size.
   - Invariant: line 377.
   Trivial stakes: no

7. **The skill, usage page, wiki-lint texts, inventory and changelog say what changed** (`blocked by: 1-6`) — done as `manual: step 7`.
   - `skills/task-list/SKILL.md`: the `description` (line 3) gains the triggers "tick a step", "add a step", "steps done/total"; the `step` commands in the command block and the "From what the user said" table (`tick`, `untick`, `add a step`); lines 47-48's sentence "Everything else (the why, the steps, file names, the evidence) goes in `--details`" is rewritten so the steps are not in it: steps go through `step <N> add "<title>"` and ticks through `step <N> tick`, never `--details` (that sentence is how #84 stacked); the body paragraph says to use `step` to tick or add a step; hand edits of Steps still work (Mark #108) but never `--details` text with a Steps/Log line; "seven rules"; the size rule in Mark's words ("a task is a small piece, easily defined, tested and understood; at most about 8-10 steps; more means too much detail or the task should be split into smaller cards") and the card's Steps line format `- [ ] <label>. <title>`; `show` now gives steps done/total and NOW the current step.
   - `skills/task-list/wiki-seed/task-list.md`, three lines: line 14 (Trigger: tick a step, add a step, steps done/total); line 16 (Input / Output, where `show` is described: the Steps column and NOW's current step); line 30 (one paragraph: its "Editing a card by hand … ticking a step, adding one" sentence rewritten so steps go through `step`, never `--details`, and "A check covers six rules" becomes seven, with the over-10 warning). The `--details` sentence ("Everything else … goes in `--details`") exists only in `SKILL.md`, so it is not repeated here. The pack pages `wiki-seed/commands.md` (line 24), `wiki-seed/llm-wiki.md` (line 36) and `wiki-seed/user-guide.md` (line 33), which list what `/task-list` does, gain the step verbs (tick a step, add a step, steps done/total). `skills/wiki-lint/SKILL.md` and `wiki-seed/wiki-lint.md`: "six rules" to seven (the usage page's list gains "no card has two Steps or two Log sections"). `INSTALL-INVENTORY.md` lines 107, 117, 123: "six" to "seven"; row 117 (the `wiki-tasks.py` row, read whole) also gains `step <N> add\|tick\|untick` in its command list, after `log <N>`. `CHANGELOG.md`: one entry for #258.
   Trivial stakes: yes — documentation only; no behaviour a test could catch

8. **Eval cases for the skill, red then green on both models** (`blocked by: 1-7` for the green run; the paid runs `blocked by: Mark's go`) — done as `manual: step 8`.
   - Written by `eval-case-writer` from the requirement (never the skill or the diff), saved unchanged: a new seed `fixtures/card-project-steps/` (cards with labelled steps such as `A1.`; `card-project`'s card 3 has `Section 1.` labels without a digit and every existing case reads it, so it is not edited), four cases in `cases.json` in three new kinds, one kind per check (`check.py`'s format): tick step A2 of a card (`step-tick-by-command`) and tick it with a note (`step-tick-note-in-log`), both kind `card-step-tick`; add a step to a card (`step-add-by-command`, kind `card-step-add`); "what's on my list" showing the current step (`step-show-current-step`, kind `card-step-show`, `shown` holds `2/4`-style cells). `check.py` gains these three kinds: files only, the box or the new line landed, nothing in the body lost (word tokens, #108), every other card and field untouched, the rules hold, plus the two rows Mark confirmed (K3 (a)): no Write/Edit on the card (`_hand_edits(run)`), and, with a note, the Log holds `step <label>: <note>`. The eval checker's `_card_rules` covers seven rules (rule 7: no card has two Steps or two Log sections, a heading read as the script reads it) and its row is `the seven rules hold`, renamed in both baselines (a name change, values unchanged; review round 1, standards-1).
   - Expected: run on a scratch worktree of b173e0f carrying only the new cases, seed and `check.py` (the skill and script as they are today), each new case goes red on both models, the failing row named in `implement-log.md`; on the final tree each is green; the baselines gain the four cases, no old row changes value; the re-install (`-RefreshOnly`, `--mode status`, the toolset committed by path) is task #269, not this run.
   - Failures: a new case that is green on the old tree proves nothing and goes back to the writer; an old case regressing is a fix round, not a baseline edit; the full suite runs only on Mark's yes.
   Trivial stakes: no

## Risks

- **Heading recognizer:** a prose line starting `**Log**`, or `# Steps` / `## Log` style, in details is refused and ends the details; accepted (Decision 1, confirmed).
- **Wording:** the over-10 text is one shared constant, so `check`'s warning tail reads like `add`'s rather than the shorter line in requirements Decision 10; both keep `split it into smaller cards`.
- **Not run by me:** I read `test_task_cards.py` and the scripts; I ran no test and no spike. I read `wiki-lint-mechanical.py` only at lines 520-534 and 980-994 (the `Stack.check()` use); the rest of it is unread.
- **Resume steps skipped:** I did not read the architect journal or the reading list this run (brief gave the inputs); the wiki was not consulted.
- **Agent-builder's pane** keeps its own count; telling agent-builder is the caller's, not a step here. It differs from `show` by more than the phase line: it also counts loose box lines before `**Steps**` (up to `**Log**`) and indented lines the same way, and does not read `5.1 ` / `6.4.12b ` labels; `show` counts only the Steps section's single-box lines.
- **Hand edits still work** (K3 (a)): the skill prefers `step`, so a session may still hand-tick; the eval rows grade the preference, the script never refuses a hand edit.
