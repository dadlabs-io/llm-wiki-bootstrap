# Step 5 replay and saving notes (implementer; the writer's reply itself is `writer-reply-step5.md`, saved whole)

The writer's reply is saved as the writer returned it. Its code blocks were written verbatim to `tests/scripts/test_wiki_update_gap_words.py` (b), `tests/scripts/replay_wiki_update_gap_words.py` (c) and `tests/skills/wiki-update/check.py` (a, lines 778 and 790-794); the reply file shows the first two as they stand in those files.

## Free replay (the writer's script, run by the implementer; output in `step5-replay-output.txt`)
`sessions replayed: 64; no entry text: 18; verdict flips (last section): 2; sentence flips (any section): 4`. The writer expected none. All four are reject->pass, each a sentence that holds a claim term and `absent`:
- 20261125-134528-red-green-2044b6b/opus/repo-doubtful-legitimacy-saved-staged-and-asked (sentence only, verdict unchanged): "... or raises `runtimeerror` when marlowe-core is absent." This one matches because a dependency is absent, not because the sentence states a gap: the widening lets an unrelated "absent" count for a repo-doubt case; the verdict did not change.
- 20261126-104142/sonnet/repo-code-check-readme-overclaims-staged, verdict FAIL -> pass: "looked fake on 2026-11-26 ...: the readme's headline features (...) are abs[ent]..."
- 20261126-193724/sonnet/repo-code-check-readme-overclaims-staged, verdict FAIL -> pass: "the readme's durability claim is absent: neither file writes state to disk ..."
- 20261128-182920-red-green-2044b6b/opus/repo-code-check-readme-overclaims-staged (sentence only, verdict unchanged): "the headline feature, semantic matching, is absent: `lookup` is an exact-key dictionary get ..."
The two verdict flips are correct entries that said "absent" and failed the old check on wording; no pass became a fail.

## Red witness
The seven red tests of `test_wiki_update_gap_words.py` were frozen with `uv run python .do-code-change/255-repo-link-gaps/run_one.py <test name>`, a one-test runner (copy kept here) because the writer's harness prints check messages, not test names, and the freeze needs the name in the output.
