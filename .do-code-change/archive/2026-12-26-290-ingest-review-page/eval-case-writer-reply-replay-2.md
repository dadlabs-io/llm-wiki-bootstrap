```python
def _reset_review(ctx: dict) -> None:
    """Every case starts from the pristine user templates and an `other` notebook without this task's plants.
    A ctx without "toolset" has no user templates, so only the `other` cleanup runs."""
    if "toolset" in ctx:
        local = _review_local(ctx)
        if "local_pristine" not in ctx:
            ctx["local_pristine"] = {p.name: p.read_bytes() for p in local.glob("*") if p.is_file()} if local.is_dir() else {}
        for name, data in ctx["local_pristine"].items():
            (local / name).write_bytes(data)
    for p in ctx.pop("other_planted", []):
        if p.is_dir():
            _rmtree(p)
        elif p.exists():
            p.unlink()
```

This replaces `_reset_review` in C:\github.com\llm-wiki-bootstrap\tests\skills\wiki-cycle\check.py. I have not run it or the test. I checked the function itself, but not whether `prompt()` reads `ctx["toolset"]` anywhere else on the path that test takes.