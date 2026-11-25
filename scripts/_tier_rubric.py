"""The frontmatter spec's tier rubric and confidence scale, read verbatim from the spec (the only place they are
defined) and printed where a session is about to choose --tier and --confidence: after `wiki-update.py --fetch-only`
and `--check-duplicate`, and after `wiki-fetch-repo.py` saves a raw (task #244, fix round 4: Sonnet skipped
`--check-duplicate`, the step that printed it, in 4 of 5 repo runs)."""
from __future__ import annotations

import re
from pathlib import Path

SPEC_NAME = "wiki-frontmatter-best-practices.md"


def tier_rubric_text() -> tuple[str | None, str]:
    """The frontmatter spec's tier rubric and confidence scale, read verbatim from the spec (the only
    place they are defined), with the path it came from: the global toolset's copy, else this repo's
    framework-docs/ beside scripts/. (None, where it looked) when neither is there."""
    from _wiki_config import TOOLSET_FRAMEWORK_DOCS, toolset_location
    places = [toolset_location()[0] / TOOLSET_FRAMEWORK_DOCS / SPEC_NAME,
              Path(__file__).resolve().parent.parent / "framework-docs" / SPEC_NAME]
    for spec in places:
        if spec.is_file():
            text = spec.read_text(encoding="utf-8")
            m = re.search(r"^### tier rubric\n.*?(?=^### review cadence)", text, re.M | re.S)
            if m:
                return m.group(0).rstrip(), spec.as_posix()
    return None, " or ".join(p.as_posix() for p in places)


def print_tier_rubric() -> None:
    """Printed where the raw is about to be read and a tier chosen (after --fetch-only and
    --check-duplicate), so the rubric is in front of the session whatever it opens: told to open
    the spec, Sonnet set --tier without it in about 1 run in 5 (task #99, 2026-10-12)."""
    text, where = tier_rubric_text()
    if text is None:
        print(f"tier rubric: not found ({where}); open the frontmatter spec before choosing --tier")
        return
    print(f"\n--- tier rubric and confidence scale, from {where} (choose --tier and --confidence by it) ---")
    print(text)
    print("--- end of tier rubric ---")
