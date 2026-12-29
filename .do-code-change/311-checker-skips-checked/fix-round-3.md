# Fix round 3 (by the session): wording only

## spec-4: "reads none" becomes "reads no sidecar"
One-line correction, no new branch. Both places the finding names: the script's `checker` paragraph and CHANGELOG.md.
Docs: CHANGELOG.md corrected

## Notes
- From the second docs reader, not a ledger finding: INSTALL-INVENTORY.md's `wiki-checker` row said one checker per qualifying entry; it now leaves out an entry already passed or corrected.
- Searched `per staged entry`, `every staged entry`, `each staged entry`, `one per entry` in the shipped files: `agents/wiki-checker/AGENT.md:3` says the same and is outside the plan's scope (parked); `framework-docs/wiki-authoring-best-practices.md:214` ("reads every staged entry that has a raw ... before promotion") is still true.
