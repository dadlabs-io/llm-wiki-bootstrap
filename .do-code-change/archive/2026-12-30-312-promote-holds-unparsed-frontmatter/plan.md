# Plan: wiki-promote holds an entry whose frontmatter does not parse (task #312)

Classification: vertical slice, one step of code and one of wording. Size: small.

## Problem Statement
`wiki-promote.py` judges a staged entry by its sidecar only. An entry whose own frontmatter does not parse is promoted, and only the lint finds it afterwards.

## Solution
Both places that judge a staged entry, `--check` and the promote loop, also run the lint's frontmatter check on the entry. An entry with an error is held the way a bad sidecar is: it stays staged, the reason is printed, `--check` exits 1 and a promotion exits 4.

## Implementation Decisions
- One small function in the promote script: `_frontmatter_problem(md_path) -> str | None`. It returns None when the shared `frontmatter_errors` gives nothing, else one string: `the entry's frontmatter does not parse (<code>: <detail>)`, the findings joined by `; ` when there are several.
- One shared function in the entry checks, `frontmatter_errors(text) -> list[str]`: the ERROR findings of `check_frontmatter_loadable` as `<code>: <detail>`, a WARNING left out. It replaces the same expression in the promote script, in wiki-update (the frontmatter it writes, and the re-gate) and in the installer, which loads it from the package as it loads the check today. Each caller keeps its own message; no behaviour changes.
- It is asked only when the sidecar gives no problem, so an entry with both faults shows the sidecar's first, as today.
- The held line for this reason ends `correct the entry's frontmatter and re-run`, never "fix the sidecar". The existing hints for the other reasons are unchanged.
- The hold comes before the unsure question, the `--review` prompt and any write, like the other problems. `--reject-all` still rejects such an entry.
- A file that cannot be read raises, as it does today at promotion: that is the catch-all.

## Testing Decisions
- Seam: `wiki-promote.py` run as a command on a throwaway notebook with a stand-in qmd, read from its exit code, its output and the files on disk (the seam `tests/scripts/test_checker_hold.py` uses).
- Seam (step 3): `frontmatter_errors` called directly; `wiki-update.py` run as a command (filing and `--regate`); `install_tooling`, dry, on a copy of the package with one broken skill and one broken agent, under a temporary home; `_load_gpu_check` on a folder without the GPU script.
- manual: step 3 — a search of `scripts/` for the error-list expression finds it once, in `_entry_checks.py`; a test that reads the source for its wording would fail a correct rewrite
- manual: step 2 — each changed line read against step 1's tests, and the install status

## Out of Scope
- Repairing the frontmatter, other entry checks at promotion, and entries already in the wiki.
- The lint and `check_frontmatter_loadable` itself; behaviour changes in `wiki-update.py` or the installer. In those two files the round changes the one repeated expression, what the lint of the changed files forces (no behaviour change), and one fault that lint reported: the installer's GPU-check fallback crashed instead of reporting no GPU.

## Scope
- scripts/wiki-promote.py
- scripts/_entry_checks.py
- scripts/wiki-update.py
- scripts/_install_tooling.py
- tests/scripts/test_frontmatter_hold.py
- tests/scripts/test_refresh_prunes.py
- tests/scripts/test_search_mode.py
- skills/wiki-promote/SKILL.md
- skills/wiki-cycle/SKILL.md
- skills/wiki-update/SKILL.md
- agents/wiki-ingester/AGENT.md
- skills/wiki-promote/wiki-seed/wiki-promote.md
- agents/wiki-ingester/wiki-seed/wiki-ingester.md
- INSTALL-INVENTORY.md
- CHANGELOG.md
- tests/skills/PENDING.md

## Docs
- skills/wiki-promote/wiki-seed/wiki-promote.md: an entry whose frontmatter does not parse is held too, and how to release it
- INSTALL-INVENTORY.md: the promote script's description, what it holds; the shared checks' description, `frontmatter_errors`
- CHANGELOG.md: the change, the shared function, and the unused imports and lint markers removed from the promote script
- tests/skills/PENDING.md: a row for each skill or agent whose wording changes; the script test is the proof, no suite run
- agents/wiki-ingester/wiki-seed/wiki-ingester.md: what the promote script's check catches before the worker reports done, frontmatter included
- wiki:project/architecture/00-system-overview.md: who calls the shared rule module, the promote script included
- wiki:project/architecture/20-ingesting-a-source.md: the real problems that win over an unsure mark
- wiki:project/architecture/95-testing-the-skills.md: the number of script tests
- wiki:project/architecture/30-the-research-cycle.md: Step 2.5, what `--check` names
- wiki:project/architecture/50-quality-and-promotion.md: three places: who uses the frontmatter check (Loadability), what `--check` and the promote loop judge (the `_load_sidecar()` item), and what the promote script never promotes
- wiki:project/decisions/decision-frontmatter-loadability-gate-2026-09-08.md: a dated line, the same check now also holds a staged entry

## Invariants
- An entry with a bad sidecar or an uncorrected checker `fix` is still held, with its present hint: pinned by step 1's sidecar check and `tests/scripts/test_checker_hold.py`.
- An unsure repo entry is still held until the user's yes: pinned by `tests/scripts/test_unsure_hold.py`.

## Decisions needed
none

## Steps
1. An entry whose frontmatter does not parse is held, and the others go through — done when `uv run python tests/scripts/test_frontmatter_hold.py` passes with checks for:
   - Expected: of two staged entries, one titled with unescaped inner double quotes, `--auto` promotes the good one
   - Expected: an entry whose frontmatter gives only a WARNING (an unquoted ` #` in a value) is promoted
   - Failures: the badly titled entry → `--check` exits 1 and names it with `frontmatter-yaml-parse`; `--auto` exits 4, its held line says to correct the entry's frontmatter and does not say "fix the sidecar", the entry and its sidecar are still staged, and nothing of it is in the wiki
   - Failures: `--review` holds it without asking about it
   - Expected: once its title is corrected, `--check` exits 0 and `--auto` promotes it
   - Invariant: an entry with a sidecar that is not valid JSON is still held and its line still says "fix the sidecar"
   - The script's own help text and docstring name the new reason
   - uses: check_frontmatter_loadable, in the shared entry checks. New function `_frontmatter_problem`, searched for: frontmatter, loadable, "does not parse", found the same call in wiki-update's filing gate, the lint and the installer; each formats its own message, around the same list of errors, which step 3 moves into one shared function
   - Loop over live data: one parse per staged entry, 113 at the most seen; no nested loop
   Trivial stakes: no
2. `/wiki-promote`'s section on held entries names the new reason and how to release it — done when the section, the three other texts below and each `## Docs` entry are read against step 1's tests; after `install-wiki.ps1 -RefreshOnly`, `uv run python scripts/new-wiki.py --mode status` says installed and current; and the refreshed `notebooks/global-toolset` is committed in project-notebooks, by path.
   - The release bullet names the usual cause, since the parser's text for it ("while parsing a block mapping") names no field: a double quote inside a double-quoted title, to be written `\"`
   - `/wiki-cycle`'s, `/wiki-update`'s and the `wiki-ingester` agent's text on `--check` each gain one clause: the fault it names may be in the entry's frontmatter, to be corrected there, not in the sidecar
   - The skill's Don't line on modifying an entry during promotion gains the exception "except to release a held entry, as above"
   - The sentences in `/wiki-update` and the `wiki-ingester` agent on what exit 0 proves also name the entry's frontmatter
   Trivial stakes: yes — wording only; no behaviour changes
3. The list of frontmatter errors is built in one place, `frontmatter_errors`, and its four look-alikes call it — done when `uv run python tests/scripts/test_frontmatter_hold.py` passes with a check on the function (an ERROR gives `<code>: <detail>`, a WARNING gives nothing, clean text gives an empty list), a search of `scripts/` finds the expression once, and the existing tests that run wiki-update's filing gate, its re-gate and the installer's frontmatter gate pass with no check changed. One stand-in does change: `tests/scripts/test_refresh_prunes.py` fakes the installer's loader, so its forced finding becomes the string the new function returns (in `## Scope` for that). `tests/scripts/test_search_mode.py` is in `## Scope` for the check on the installer's GPU-check fallback, a fault in `_install_tooling.py` that the lint of the changed files reported.
   - Failures: an entry wiki-update refuses today is still refused with the same text; a skill the installer refuses today is still refused with the same text; an agent the installer refuses today is still refused with the same text (its own call, its own check)
   Trivial stakes: no
