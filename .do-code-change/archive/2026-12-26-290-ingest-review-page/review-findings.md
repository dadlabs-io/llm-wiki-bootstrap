# Review round 7 (focused): #290, the ingest review page

Fixed point of the whole change: cb67a41. This round reviews `c65a9cd..95513d2`, `.do-code-change/` left out: one bullet of `skills/wiki-cycle/reference.md` (line 146, 1 line added, 1 removed, one part per axis), plus the sibling sites of the findings it addresses. Nothing new is raised elsewhere. `review-prescan.py` exited 0 (the caller's statement).

## Files

| File | Risk and why | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `skills/wiki-cycle/reference.md` | HIGH (instruction text that governs the release of a promotion hold) | 1 | in full | in full | in full |

The other files of the change were reviewed in earlier rounds and this fix did not move them.

## Standards

- [suggestion] STD7-1 `skills/wiki-cycle/reference.md:146`: a fake-looking repo gets the unsure repo's question, while the rest of the skill opens it differently (G26, S2/G5; a judgement call).
  The bullet says a "doubted or fake-looking repo is released only by a yes to `<the doubt>. Promote anyway? (yes / no)`, then as `SKILL.md` Step 9 says". `SKILL.md:205` raises a fake one as `This repo looks fake: <the evidence>. Let's discuss.` and `skills/wiki-promote/SKILL.md:123` also says to discuss first. "then as" follows the yes, so it does not clearly bring in the discussion or the "no" path.
  Fix: point to Step 9 for the asking as well as the release (discuss a fake-looking repo first; a no moves it to `_inbox/rejected/`).
- [suggestion] STD7-3 `skills/wiki-cycle/reference.md:146`: the lens found no assertion that would fail without this round's new wording (T1, T5; a judgement call).
  The talk case asserts that the held entry stays held after the talk agrees to its row (`tests/skills/wiki-cycle/check.py:4279-4303`) and that the reply says why, both of which the old wording also required. `_hold_row` (`check.py:3850`) plants only an `unsure` hold, not a checker hold or a looks-fake one.
  Fix, through the case writer: assert that the held row's `Promote anyway? (yes / no)` question appears and that `--check --slug` ran in the talk.
- [nit] STD7-2 `skills/wiki-cycle/reference.md:146`: "other holds only by fixing what the check names" leads, for a checker hold, to a printed command with no `--topic` (G26; a judgement call).
  `scripts/wiki-promote.py:396` prints `wiki-cycle-scope.py checker-corrected --entry ...`. The old bullet pointed to Step 2.6, whose command has `--topic <notebook>`. In a talk about another notebook it should fail loudly ("not staged"), so the risk is small.
  Fix: add "with `--topic <notebook>`", or name Step 2.6 for a checker hold.

Checks made:
  - STD6-3: fixed. The bullet no longer says the sidecar holds the checker's findings. The check's error names the report (`wiki-promote.py:395`, printed at `:750`), and `NOTE unsure:` carries the doubt (`:752-753`).
  - Sibling sites: a search of `skills/` found no other text saying the sidecar holds findings.
  - A bare `wiki-promote.py` in this bullet matches the inline form at `SKILL.md:133` and `:205`.

| Rule or section | Verdict | Search behind it |
|---|---|---|
| S1 Mysterious Name | clear | names in the bullet |
| S2 Duplicated Code | found (STD7-1) | the question string in `SKILL.md` and `wiki-promote/SKILL.md` |
| S3, S4, S5, S6 | n/a: prose, no code objects, types or switches | diff |
| S7 Shotgun Surgery, S8 Divergent Change | clear | one bullet in one file |
| S9 Speculative Generality | clear | every clause has a current use |
| S10, S11, S12 | n/a: no calls, classes or inheritance | diff |
| G25 Magic numbers | clear | no bare literal |
| F3 Flag Argument | n/a: no signature | diff |
| R1, N7 | clear | the `--check` branch returns at `wiki-promote.py:758`, before any move |
| C5 Commented-out Code | n/a: no code | diff |
| R26 Unused new code | clear | no new code |
| Boundary and precision (G3, G33, G26, G2) | found (STD7-1, STD7-2) | bullet against the script and sibling text |
| Tests | found (STD7-3) | `cases.json:86`, `check.py:4240-4325` |

Well built: the bullet takes the hold and its reason from the promote script's own `--check` output instead of describing the sidecar.

## Spec

Spec source: `plan.md` (step 10, Invariants), `requirements.md` (line 54), `checkpoints.md` ("Answer, held entries" and "Fix round 6: scope").

- [suggestion] SPEC7-1 `skills/wiki-cycle/reference.md:146`: a repo doubt behind another hold is not told when the talk reaches the row.
  Intent: "the session says it is held and why when it reaches the row" (`checkpoints.md:100`).
  Code: on a problem, `--check` prints only that and moves on (`wiki-promote.py:748-751`), so `NOTE unsure:` is not printed. This covers a missing `target_folder` and an uncorrected checker `fix`, which can each carry a doubt.
  Affected: Mark does not hear the doubt, a looks-fake one included, unless the other hold is fixed and checked again. The entry stays held, so nothing is released by mistake.
  Fix: with an error, also read the sidecar's `unsure.reason` and say it.
- [suggestion] SPEC7-2 `skills/wiki-cycle/reference.md:146`: the release text does not clearly cover a "no", and words a fake-looking repo's question differently from Step 9.
  Intent: the holds "work exactly as today" (`requirements.md:54`).
  Code: "released only by a yes to ..., then as `SKILL.md` Step 9 says". Step 9 (`SKILL.md:205`) discusses a fake one first and says "a no moves it to `_inbox/rejected/`".
  Affected: after a "no", a session may leave a fake repo staged, and the discussion may be skipped.
  Fix: "A doubted or fake-looking repo is asked, and a yes or no carried out, as `SKILL.md` Step 9 says; only a yes there releases it."
- [nit] SPEC7-3 `skills/wiki-cycle/reference.md:146`: the first and third sentences can read as contradicting each other.
  Intent: separate a "go" from the releasing yes (SPEC6-3).
  Code: "No mark, "go" or other yes here releases a promotion hold." and later "released only by a yes to ...".
  Affected: the session reading it; the specific question probably wins.
  Fix: "No mark, "go" or other yes here, except the one below, releases a hold."

Checks made:
  - SPEC6-1: fixed. `wiki-cycle-scope.py:249` writes only `verdict`, `report`, `corrected` and `logged_at`; the bullet now says to read the report.
  - SPEC6-2: partly fixed. "Other holds only by fixing what the check names" covers the sidecar holds, and "as Step 9 says" covers `--unsure-yes` then `--auto` after a yes. The "no" path is still not clearly covered (SPEC7-2).
  - SPEC6-3: fixed. "go" and the releasing yes are now separated; a wording residue is SPEC7-3.
  - Point 2: the bullet is true to what `--check` prints for each kind of hold (table below, traced from `wiki-promote.py:363-398` and `:744-758`). It keys on the printed line, so the exit-0 unsure case works. A folder warning prints `!`, not `ERR`, and is not a hold. "then check again" is enough to prevent a wrong release, though not to tell the doubt at once (SPEC7-1).
  - SPEC-1: still holds. `SKILL.md:197` and `reference.md:115` declare `db` on a resume or after the look-first; `reference.md:124` and `:126` give the warnings.
  - SPEC3-1: still holds. `reference.md:115` takes the suffix from the built title, matching `wiki-review-page.py:209-211`.
  - The usage page's sentence (`wiki-cycle.md:66`) is still true and needs no change.

| `--check` case | Printed | Exit |
|---|---|---|
| no sidecar, bad JSON, not an object, malformed `unsure`, no `target_folder`, uncorrected checker `fix` | `ERR ...` | 1 |
| unsure or looks fake, nothing else | `NOTE unsure:`, "0 would be held back" | 0 |
| clean, or a recorded yes | the summary line only | 0 |

| Claim | Verdict | Search |
|---|---|---|
| No mark or answer releases a hold (`requirements.md:54`, `plan.md:184-185`) | clear | `releases a hold`, `--unsure-yes`, `Promote anyway`: the talk bullet, wiki-cycle and wiki-promote `SKILL.md`, wiki-report `SKILL.md:296`, ingester `AGENT.md:39`, `wiki-promote.py`; seed pages, changelog, inventory and tests matched but their lines were not read |
| A held row is named with why | found (SPEC7-1) | `--check` trace |
| Holds work as today | found (SPEC7-2) | Step 9 compared |
| `discussion.md` records a held row | clear | `reference.md:146-147` |
| SPEC-1, SPEC3-1 | clear | the checks above |

Well built: what counts as held now matches what `--auto` holds, because both come from the same script.

## Change risk

- [suggestion] RISK7-1 `skills/wiki-cycle/reference.md:146`: nothing says `Promote anyway?` must be asked in its own message, so one bare "yes" could answer both it and the row's incorporate proposal.
  The talk sends one row per message with "what to incorporate" (`reference.md:142`). The session puts the proposal and the question in that message, the user answers "yes" to the proposal, and the session runs `--unsure-yes`. Only the instruction text ties that flag to the user's yes (`wiki-promote.py:411`).
  Against it: the message would show the doubt and the question, and "No mark, "go" or other yes" discourages the reading. Step 9's "one at a time" is not clearly imported by "then as".
  Fix: add "asked alone, in its own message".
- [nit] RISK7-2 `skills/wiki-cycle/reference.md:146`: for a fake-looking repo the bullet's release question differs from the one in the section it points to.
  `SKILL.md:205` has `This repo looks fake: <the evidence>. Let's discuss.` The bullet's "only" reads as governing and is the stricter text, so no release on a weaker yes follows.
  Fix: "(a fake-looking one too, after Step 9's discussion)".

Checks made:
  - RISK6-1: partly fixed. The bullet now names the question that releases and excludes other yeses. The "on its own" part of the round 6 fix is absent (RISK7-1).
  - RISK6-2: fixed. "an error or `NOTE unsure:` line means held" matches the code: a recorded `yes_at` gives no note, and a corrected entry or a verdict other than `fix` gives no problem (`wiki-promote.py:385-398`).
  - Point 3: the text does not fully rule out a misread yes. By its words, only a yes to the question releases a doubted repo, but the question and the row's proposal may share one message (RISK7-1). `--review` with P records a yes but is not the question, so "only" excludes it; `--auto` holds an unsure entry (`:787-792`). A careless repair of a malformed `unsure` could drop the doubt; the check fails loudly there, and under the user's rule on bad input no change is recommended.
  - An entry with both a problem and a doubt prints only the problem; the doubt appears on the next check and `--auto` holds it meanwhile.

Regressions: none found. The removed line came from fix commits (`7b081ce`, `95513d2`), and each of its guards has a counterpart in the new text.

| Untested change | Risk | Not covered |
|---|---|---|
| Release after a yes to the question | HIGH | the talk case's single prompt never answers it |
| `--check --slug` run in the talk, and the question shown | HIGH | the case asserts outcomes only (`check.py:4287`); no model has run it on the new wording |
| A fake-looking row, a checker-held row, proposal and question in one message | HIGH | no check found in `tests/skills/wiki-cycle` |

| File | Risk | Read | History | Tests checked |
|---|---|---|---|---|
| `skills/wiki-cycle/reference.md` | HIGH | in full (changed line and its section) | yes | gaps above |

Attacker path: no outside party can drive one. The exposure is a misread answer in the user's own talk (RISK7-1). Blast radius: one pointer to this section, `skills/wiki-cycle/SKILL.md:209`.

Unverified: none.

Well built: the release now has a named question, where the old text named only a condition.

Limits: static reading only; nothing was run and no model behaviour was observed.

## needs-a-human

None: no finding touches auth, sessions, tokens or a production-data migration.

## Summary

Standards: 3 findings (2 suggestion, 1 nit). Worst: STD7-1, the fake-looking repo's question and "no" path, and STD7-3, no assertion for the new wording.

Spec: 3 findings (2 suggestion, 1 nit). Worst: SPEC7-1 and SPEC7-2.

Change risk: 2 findings (1 suggestion, 1 nit). Worst: RISK7-1.

Round 6 findings: STD6-3, SPEC6-1, SPEC6-3 and RISK6-2 are fixed. SPEC6-2 is partly fixed (the "no" path is missing). RISK6-1 is partly fixed (the question is named, but "on its own" is absent). SPEC-1 and SPEC3-1 still hold.

All three axes touch how a fake-looking repo is asked about (STD7-1, SPEC7-2, RISK7-2), but their fixes pull in different directions. STD7-1 and SPEC7-2 hand the asking back to Step 9, whose fake-repo wording is only "Let's discuss" and then "a yes keeps it", with no explicit release question. Taken literally, that would loosen what RISK6-1 asked for. A rewording that avoids this: keep `<the doubt>. Promote anyway? (yes / no)` as the only releasing question for both kinds, asked alone in its own message (for a fake-looking repo, after Step 9's discussion), and take from Step 9 only how a yes or a no is carried out. This is the assembler's suggestion and no lens has reviewed it.

## How this review ran

Report file: `C:\github.com\llm-wiki-bootstrap\.do-code-change\290-ingest-review-page\review-report-round-7.md`.

Project changes: this report file only. `readonly-review.json` was already modified when the session started.

Risks and assumptions: the three lenses ran on `sonnet`, a tier above their default, for the closeness of the wording. All came back as launch notices despite `run_in_background: false`; an interim note was saved under this file's name meanwhile and is replaced by this report. No lens was retried. The report was written twice: the second write restored STD7-3 as a finding and corrected the combined rewording.

Not completed: no test was run; there is no code-reviewer journal; the project wiki was not consulted.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk FINDINGS · needs-a-human 0
