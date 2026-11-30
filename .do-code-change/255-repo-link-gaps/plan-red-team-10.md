# Red-team round 10 — 255-repo-link-gaps (plan.md at e511d86)

Run by a fresh `architect` instance with `strategy-red-team` and one `red-team-reviewer`, under Mark's scope rule. Read-only. Round 9's fixes landed (path procedure traced by hand: `github.com//` odd, bare host clean; each merged-mutant branch has a flipping row; the Drive `vault` seam works). Written by the orchestrator from the report, 2026-11-30.

## Kill-assumptions (plan errors, no choices)

1. **Drive's check sits where only clean links arrive; the typed links bypass it.** Every item reaching `save_file_raw` has `item["url"] = drive_link(f["id"])` (`wiki-fetch-drive-folder.py:948`), always clean. Links typed in text files and Google Docs go through `queue_entries_into_topic` (:1194-1196), which passes `--source e["url"]` to `wiki-list-add.py` unchecked (:634-650). Fix (orchestrator, by Mark's settled answer "Agreed all links go through the same check"): the check goes in `queue_entries_into_topic`, the bad entry skipped as a counted failure with a loud line, tested there; the dead `save_file_raw` check is dropped.
2. **The Drive "no download" assertion has no recorder.** `FakeDrive` (`test_drive_files.py:59-71`) records nothing. Moot if item 1 drops the `save_file_raw` check; otherwise the fake gains a recorder.
3. **Gmail test setup underspecified.** `cmd_queue` resolves the topic via `topic_root` (`wiki-fetch-gmail.py:749`) and runs `wiki-list-add.py` with no `--vault` (:774-775), so a scratch name needs a scratch cwd with its own `.claude/wiki-config.json` and registry; a hand-written step file must carry every field `render_md` reads (:546-582) or `write_step` raises (:795). Fix: say both in step 5.
4. **Changed outcomes miss one case.** A `--source` that is not a file and holds a plain space now exits 2 (was 1, "Source file not found", `wiki-update.py:260-261`). Fix: one line; also one `--source` row with a control character in step 1.

## Rejected as noise
- Repo `--source-url` with a trailing control character is canonicalised and filed clean, as today.
- Page test argparse order: fine with `--topic` passed.
- YouTube placement: already covered.

VERDICT: KILL-ASSUMPTIONS FOUND — four small plan errors, no choices; the project was not changed.
