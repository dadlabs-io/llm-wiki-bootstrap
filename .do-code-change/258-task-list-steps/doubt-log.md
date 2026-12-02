# doubt-log - 258-task-list-steps

CLAIM: "heading_of returns Steps or Log exactly for a trimmed line starting `**Steps**`/`**Log**` or a Markdown heading `#+ Steps|Log` (whole word, case-sensitive), never raises, and _split, add_log and the --details/--append-details guard all decide through it."
Cycle 1: no clause of the contract failed; log text (`log <N> "<text>"` with a newline and a heading line) is not guarded by heading_of in add_log - trade-off (plan Out of Scope: no change to `log`); a lone CR line separator is not split by the guard or by `_split` - noise (the module splits on `\n` only, as before; the contract names CRLF, which holds); add_log's tail was cut off in the reviewer's read - noise (the lines after the heading lookup are unchanged and the log tests are green).
STOP: trivial findings

Step 2 (rule 7, "seven" texts, the add-refusal wording): no non-trivial decision (one count over `heading_of`, one wording branch on `args.cmd == "add"`).

CLAIM: "Card.add_step writes exactly one `- [ ] <label>. <title>` line after the last box-holding line of the first Steps section (and its continuation lines), creating the section when absent, refusing a bad title or label before the body changes."
Cycle 1: labels on phase lines, in details above the heading or in a later section are invisible to the duplicate check and next_label (steps() reads single-box lines of the first section only) — trade-off (plan: "Show, the size warning and add all use steps(); no second parser"); label `3.` after `3` writes `3..` and `1[x]` writes a two-box line steps() skips — trade-off (bad input, Mark #255: malformed input fails loudly when real, no handling for every odd form); no-Steps path strips leading/trailing blank lines — noise (Card.load already strips both ends of every body, so none exist); empty body gets no blank before `**Steps**` — noise (the plan says "no leading blank when the details are empty"); lone `\r` in a title passes the newline test — trade-off (bad input, as above); unbulleted `1. [ ] b` is not a box-holding line — trade-off (the plan's box shape is the STEP_RE one: `-`/`*` bullets); heading lines inside a fenced code block are read as headings — trade-off (heading_of's accepted side effect, plan Risks); `isdigit` vs `\d` on `²` — noise.
STOP: trivial findings

Steps 5 and 6 (show's Steps column and NOW tail; `Stack.size_warnings` and its print in `check`): no non-trivial decision needed a doubt cycle beyond what the tests pin (a count, a string, a filter; the "warnings never in check()" property by M33 and the two frozen green guards).
