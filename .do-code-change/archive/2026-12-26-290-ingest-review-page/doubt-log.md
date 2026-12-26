# Doubt log

## Steps 1 and 3: lookup, substitution, refusals (reviewer: doubt-reviewer, haiku, one tier down)

CLAIM: "wiki-review-page.py refuses every input plan.md lists, writing nothing, and fills the layout in one pass so no inserted text is read again."
Cycle 1: a data file that is not UTF-8 crashes instead of being refused as not JSON — actionable (fixed: red then green, one case added to test_a_bad_data_file_is_refused); data with no figs, blanks not an object, an entry with no title, or a broken sidecar crashes with exit 1 — trade-off (plan.md names no refusal for these and says the skill treats every non-zero exit, a crash included, the same way; named to the orchestrator as a gap); the <title> suffix is inserted before the pass, so a %X% in a notebook or run folder name would be read — noise (notebook names and run ids cannot hold %); a lone surrogate in the data makes the write raise a non-OSError — trade-off (exit 1, nothing half written); the script's t, url, group, n overwrite row keys — contract misread (plan.md: the script owns those four fields); the legacy `_proposed_metadata.json` sidecar name is not read, and target_folder is not normalised as wiki-promote does — trade-off (plan.md says "its sidecar's target_folder"; wiki-update writes the dot form with a validated folder; named to the orchestrator); a rejected README.md or _x.md is a lookup candidate — noise (no row carries such a slug).
Cycle 2: covered by the step 4 cycle below, whose artifact is the same script with this fix in it.
STOP: see the step 4 block.

## Step 4: report HTML and link safety (reviewer: doubt-reviewer, haiku)

CLAIM: "Only the converter's own tags come out of the run report: no raw HTML, no image, no link but https, and no %...% in it or in any inserted text is read again."
Cycle 1 (cycle 2 for the builder): a %NAME% in a notebook or run folder name is read by the pass, through the <title> suffix — noise (as above: neither name can hold one; an unknown one would exit 1 with nothing written); a report that is not UTF-8 crashes with exit 1 — trade-off (plan.md names only the missing report; the cycle writes the report itself; named to the orchestrator); validateLink is off, so https_links_only is the only scheme guard — trade-off (plan.md's design, so a refused link keeps its text; test_markup_in_the_report_is_shown_as_text pins the anchors); trailing full stop and README.md unsettled by the reviewer — noise (test_a_bare_https_url_is_a_link runs both and passes).
STOP: no actionable finding.

## Step 5: saving the marks (reviewer: doubt-reviewer, haiku)

CLAIM: "Nothing is written before the saved marks are loaded or after the page gave up, one write per row is under way, the latest mark wins and a snapshot never overwrites an unsaved edit."
Spawn 1: returned nothing usable (the brief named the file instead of quoting it). Resent with the script quoted.
Cycle 1: two rows sharing one document id — noise (the builder requires unique, non-empty slugs; an overnight page has no slugs and unique numbers); a synchronous throw from doc()/set() would leave the row busy and unreported — trade-off (ids are entry file stems; only the live check, plan step 6, can show what the real database rejects); a first snapshot lacking a stored document, then a full-replacement set — trade-off (depends on the real database; for step 6); controls rendered after enable() — contract misread (all rows render before it); the "not saved" banner stays after a later write succeeds — trade-off (plan.md asks only that a rejected write is reported); an out-of-order snapshot repaints an older value — noise.
STOP: no actionable finding.
Afterwards an advisor review called two of the trade-offs actionable (the warning staying after a successful retry; a synchronous throw leaving the row busy). Both got a red test and a fix in flush.
Cycle 2, on the changed flush: a failure followed by 'off' leaves the old warning — noise (off() writes its own message over it); an edit made during a write that then fails waits for the next edit — trade-off (the warning stays and says to change it again); edits during loading or a return to loading — contract misread (controls are disabled, state never returns); a throwing banner() — noise; a rejected write applied later by the database — trade-off (for step 6).
STOP: no actionable finding.

## Steps 9 and 10: the skill text (2026-12-23)

CLAIM: the Step 7.5/8.5 and Post-ingest discussion text meets plan steps 9 and 10, publishes at most one artifact per run and never stops a run.
Cycle 1 (doubt-reviewer, haiku), 10 findings, reconciled against the text:
- 1, 2, 3 (resume gates only in reference.md, so Step 7.5/8.5 read literally would rewrite, rebuild or build on an old scratchpad): valid, fixed in SKILL.md.
- 4 (no rule for an unreadable ingest-review.md): valid, a rule added.
- 5 (db-not-declared pointed at the "not published" wording): valid, its own lines written.
- 7 (describe_capabilities not named): valid and cheap, added.
- 9 (closing message silent on refused or unpublished): valid, reworded.
- 10 ("both" undefined): valid, reworded.
- 6 (link written before db is declared; plan lists declare first): kept on purpose. Writing the link first means a run that dies at the declare call cannot publish twice.
- 8 (rebuild: getting the artifact from the recorded link): noted, not changed. UNVERIFIED: step6-live-check.md does not show a rebuild that started from the link, and its new version was published with `publish_files` and `base_version`, while the plan and the skill name `publish_version`. No model run covers it (no case can publish).
STOP: one cycle; the fixes are wording that moves rules already in reference.md into the steps.

## For Mark in the morning

No existing check needed changing and no existing case uses a denied server, so nothing was held back for that.

1. Rebuild tool name. The skill (as the plan) says `read_declaration` then `publish_version` with `base_version`; the step 6 live check published the new version with `publish_files` and `base_version`. Recommendation: at step 12's real run, ask for a rebuild and see which tool the session uses; if `publish_version` does not exist, change the two lines in reference.md.
2. Link written before `db` is declared (the plan lists declare first). Recommendation: keep it; a run that dies between the two cannot then publish twice.
3. Case writer: should a build failure also go in the report's Fallbacks section? The requirement names only "Needs you". Recommendation: no; Fallbacks is for a step that used a substitute, and a failed build used none.
4. Case writer: when marks cannot be read, should the first talk message still show row 1? Recommendation: leave it open, as now (say so and ask).
5. Case writer: after a failed publish, should the closing message still offer the discussion? Recommendation: yes (the skill text does, saying the page is not published).

## Fix round 1 (review round 1, 2026-12-23)

No new cycle. The new branching (the data file's shapes, the two layout markers, the group name) is behavioural and pinned by failing tests written first, then a hand mutation pass (28 mutants). The skill text changes (resume declares `db`, exact title, notebook rules, the holds sentence) are wording the findings prescribe; no model run covers them yet (the paid run follows).

## Fix round 2: the resume `db` wording (doubt-reviewer, haiku)

CLAIM: "On a resume with a recorded link the report says marks will not save only when declaring `db` failed, and says it could not check otherwise, without rebuilding or publishing a second artifact."
Cycle 1: the Rebuild bullet could be reached from a resume — contract misread (it sits under Post-ingest discussion, run only when the user asks); the no-file path skips the look-first (two findings, second about an edited title) — contract misread (the excerpt left out SKILL.md's "publish it as reference.md says: it covers the look for an earlier publish"); a `read_declaration` result without `db` has no branch — noise (that is "not declared", so declare); a declare that errors after applying still says "will not save" — trade-off (plan.md: "Published but `db` not declared" takes these lines; no run can force it); "failed publish" and the header line undefined — contract misread (defined under "Not published" and Step 0's fallbacks rule, outside the excerpt); a ` | ` in `<why>` — contract misread (SKILL.md's fallbacks rule forbids it); declare's tool not named — noise (the section lists `declare_capabilities`).
STOP: trivial findings.

The builder's and the layout's new branches are pinned by tests seen red first and by the hand mutants, so no cycle for them.

## Fix round 3

No non-trivial decision: the look-first wording, the resume line, the checker's rules and the fallback badge are what the
findings prescribe. The checker's new branches were probed offline (scratch script, no model); the badge is pinned by
browser tests.

## Fix round 4

No non-trivial decision beyond what tests pin: the title suffix's one branch (tests seen red, hand mutants), the badge
word, and skill wording the findings and the plan prescribe (no model run covers it).

## Fix round 5

No non-trivial decision beyond what tests pin: the title name's one line (rule fixed in plan.md, tests seen red, hand
mutants) and skill wording the findings and the plan prescribe (no model run covers it).
