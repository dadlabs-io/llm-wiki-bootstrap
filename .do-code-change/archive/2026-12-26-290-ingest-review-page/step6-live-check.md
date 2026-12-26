# Step 6 — live check, 2026-12-23

## Setup
- Throwaway notebook `review-test` in the session scratchpad (`step6/site/`, made by `step6/setup.py`), with its own
  registry and project config.
- Deviation from the plan: 8 of the 2026-12-12 run's 38 entries were copied, not all 38. These 8 cover the mechanics:
  six target folders, the longest slug (the Power of Ten `-cl-2` entry, 82 characters), and one entry rejected since
  (`-cl`, with its sidecar). The other 30 would add only more rows of the same kinds.
- The rows (`review-page-data.txt`) were written by the session after reading each of the 8 entries in full. This is
  not a real ingest. The real one is step 12.
- Built with `wiki-review-page.py --templates seed/best-practices-local` → "built …review-page.html: 8 rows", exit 0.

## Artifact
- slug f923ed6e-aa6a-4a46-a341-4836fae79ddf, https://claude.ai/artifact/XmNARJVxzHNfXd84gxzr5U, read: owner.
- `list_artifacts` with the title as the query, before the first publish: no match.
- Versions: 1797989243-161e (created), then 1797989253-9c42 (`declare_capabilities {db:{}}`), then 1798010270-d94c
  (the rebuild, `publish_files` with `base_version` 1797989253-9c42, capabilities still `{"db":{}}`).

## Evidence
1. Mark marked the Hermes row and reloaded. He also closed and reopened the tab, and the mark was still there
   ("yup, I even closed and reopened the tab and still saved").
2. `db_list answers` before the rebuild returned count 1: id
   `frisk-byamaad-on-instagram-letting-hermes-write-every-model-s-prompt-split-work`, choice Discuss, note set,
   version 2.
3. Rebuilt and published as a new version of the same artifact (1798010270-d94c). `db_list` after the rebuild still
   returned the same document.
4. `list_artifacts` with the query "Ingest review — review-test 2026-12-12-01" found exactly this artifact.
5. Mark reloaded the new version and marked the longest-slug row ("lookms good"). `db_list` returned count 2, with no
   paging (nextCursor ""): the Hermes document, plus
   `steffen-corecodevibes-on-instagram-five-of-nasa-jpl-s-power-of-ten-rules-as-a-cl-2`, choice Card, note set.

## Result
Passed. No mark was lost on the new version, and the rebuild rule (a new version with `base_version`, never a new
artifact) holds.

The developer's three open questions were not answered by this check:
- whether the first snapshot can omit stored documents
- which ids are rejected
- whether a rejected write can be applied later

None of them showed up in use: every write landed and stayed. They stay as noted gaps.
