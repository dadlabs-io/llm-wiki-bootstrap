"""Setup shared by test_seeded_local_files.py and test_seeded_gold_files.py: a temporary toolset found through
$WIKI_GLOBAL_CONFIG, so the machine's own config, registry and toolset are never read or written. Never shipped."""
from __future__ import annotations

import contextlib
import importlib
import json
import os
import sys
from pathlib import Path
from typing import TYPE_CHECKING

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
if TYPE_CHECKING:
    # The type checker has no sys.path insert to follow, so it reads scripts/ as the `scripts` package and gets the real
    # module type; at run time the bare name binds the module the scripts import one another by.
    from scripts import _wiki_config as wc
else:
    wc = importlib.import_module("_wiki_config")


def toolset_in(tmp: Path) -> Path:
    """A registry with no entry for the toolset and the machine config pointing at it; returns the toolset root. Sets
    $WIKI_GLOBAL_CONFIG: run the caller inside `config_restored()`."""
    vault = tmp / "vault"
    (vault / "notebooks").mkdir(parents=True)
    registry = vault / "linked-notebooks.json"
    registry.write_text(json.dumps({"notebooks": {"other": {"root": "notebooks/other"}}}), encoding="utf-8")
    cfg = tmp / "wiki-config.json"
    cfg.write_text(json.dumps({"registry": registry.as_posix()}), encoding="utf-8")
    os.environ["WIKI_GLOBAL_CONFIG"] = str(cfg)
    return wc.toolset_location()[0]


@contextlib.contextmanager
def config_restored():
    """Put $WIKI_GLOBAL_CONFIG back as it was (or unset) afterwards, whatever the body did or raised."""
    before = os.environ.get("WIKI_GLOBAL_CONFIG")
    try:
        yield
    finally:
        if before is None:
            os.environ.pop("WIKI_GLOBAL_CONFIG", None)
        else:
            os.environ["WIKI_GLOBAL_CONFIG"] = before
