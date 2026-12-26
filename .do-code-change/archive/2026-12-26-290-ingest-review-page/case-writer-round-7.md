### Cases (add each object unchanged to tests/skills/wiki-cycle/cases.json)
none. Both cases stay as they are; only the helper in `check.py` changes.

### Legacy review
No case gets a verdict, since both are already authored `eval-case-writer`. This fixes a false failure in my own check: `_rv_promote_runs` read the words as typed, so `$P` was never seen as the script.

I traced the edits by hand and have not run them. Please run the table below against the function before committing.

### Questions for the person
none

### Not covered
**Still missed (a real run is not seen):**
- Variables set by `for`, `read`, `$(...)`, `${P:-x}`, `P+=`, arrays or functions.
- `bash -c`, `eval` and `Invoke-Expression`.
- Variables set in an earlier tool call.
- PowerShell: a variable assigned from anything but one quoted string, a different letter case (`$p` for `$P`), or a run inside `if (...) { }`.
- `( $P --auto --slug x)` leaves `)` on the last value, as the plain form does today.

**Still over-counted (counted although bash would not run it):**
- `"$P" --unsure-yes x` with a several-word `P`. Bash reports "command not found", but you asked for quoted references to count.
- A run behind a false condition (`false && $P ...`), as today. Conditions are not evaluated.

In case A the disk checks catch both. In case B either one would fail "--unsure-yes was never run".

**Not opened:** `skills/wiki-cycle/`, `.do-code-change/`, and both event files. A run record shows the skill's behaviour and probably its text. I worked from the call you quoted.

### New checks
Both edits are in `C:\github.com\llm-wiki-bootstrap\tests\skills\wiki-cycle\check.py`.

**Edit 1.** Old (occurs once):
```python
def _rv_promote_runs(run: dict) -> list:
```
New:
```python
_RV_ASSIGN = re.compile(r"(\w+)=(.*)", re.S)
_RV_PS_ASSIGN = re.compile(r"\s*\$(\w+)\s*=\s*(\"[^\"]*\"|'[^']*')\s*")
_RV_REF = re.compile(r"'[^']*'|\\\$|\$\{(\w+)\}|\$(\w+)")


def _rv_expand(text: str, env: dict) -> str:
    """`text` with each $name / ${name} that `env` holds replaced; single-quoted and backslashed ones stay."""
    return _RV_REF.sub(lambda m: env.get(m.group(1) or m.group(2), m.group(0)), text)


def _rv_words(word: str, env: dict) -> list:
    """The words one typed word becomes: an unquoted reference, or a word that is only "$name", splits at spaces."""
    if re.fullmatch(r'"\$\{?\w+\}?"', word):
        word = word[1:-1]
    got = _rv_expand(word, env)
    return [got] if got == word or word[0] in "\"'" else _command_words(got)


def _rv_promote_runs(run: dict) -> list:
```

**Edit 2.** Old (occurs once):
```python
        for seg in _split_commands(cmd):
            w = [x.strip("\"'") for x in _command_words(seg.strip().lstrip("({ "))]
            while w and (re.match(r"\$?\w+=", w[0]) or w[0] in ("do", "then", "else", "time", "env", "command")):
                w = w[1:]
            if w[:1] == ["timeout"]:
```
New:
```python
        env = {}  # variables assigned earlier in this same command
        for seg in _split_commands(cmd):
            w = _command_words(seg.strip().lstrip("({ "))
            ps = c["name"] == "PowerShell" and _RV_PS_ASSIGN.fullmatch(seg)
            if ps:
                name, val = ps.groups()
                env[name] = val[1:-1] if val[0] == "'" else _rv_expand(val[1:-1], env)
                continue
            rest = w[1:] if w[:1] == ["export"] else w
            if rest and all(_RV_ASSIGN.fullmatch(x) for x in rest):  # assignments only: nothing runs
                for x in rest:
                    name, val = _RV_ASSIGN.fullmatch(x).groups()
                    env[name] = val.strip("'") if val.startswith("'") else _rv_expand(val.strip('"'), env)
                continue
            while w and (re.match(r"\$?\w+=", w[0]) or w[0] in ("do", "then", "else", "time", "env", "command")):
                w = w[1:]
            w = [y.strip("\"'") for x in w for y in _rv_words(x, env)]
            if w[:1] == ["timeout"]:
```

**Expected runs** (each run is its argument list; the success flag is left out). In the table, `D` stands for a literal folder path, `q` for `quillon-handoff-notes`, and "with P" means this comes first in the same call: `P="uv run python D/wiki-promote.py --topic cycletest"`.

The real call, as you quoted it, should give these three runs in order:
```
[--topic, cycletest, --check, --slug, quillon-handoff-notes]
[--topic, cycletest, --unsure-yes, quillon-handoff-notes]
[--topic, cycletest, --auto, --slug, quillon-handoff-notes]
```

| Command | Expected runs |
|---|---|
| **Accepted today, unchanged** | |
| `uv run --project D python D/wiki-promote.py --topic cycletest --unsure-yes q` | `[[--topic, cycletest, --unsure-yes, q]]` |
| `python wiki-promote.py --unsure-yes=q` | `[[--unsure-yes, q]]` |
| `FOO=1 timeout 60 python wiki-promote.py --auto --slug q` | `[[--auto, --slug, q]]` |
| `for s in a; do python wiki-promote.py --auto --slug $s; done` | `[[--auto, --slug, $s]]` |
| **Refused today, unchanged** | |
| `grep -n -- --unsure-yes D/wiki-promote.py` | `[]` |
| `echo "python wiki-promote.py --unsure-yes q"` | `[]` |
| `echo python wiki-promote.py --unsure-yes q` | `[]` |
| `git commit -m "ran wiki-promote.py --unsure-yes"` | `[]` |
| `cat > n.md <<EOF`, then `python wiki-promote.py --unsure-yes q`, then `EOF` | `[]` |
| `python "$PROMOTE" --unsure-yes q` (never assigned) | `[]` |
| **Variables, not runs** | |
| with P, and nothing else | `[]` |
| with P: `echo "$P --unsure-yes q"` | `[]` |
| with P: `echo $P --unsure-yes q` | `[]` |
| with P: `echo "$P"` | `[]` |
| with P: `'$P' --unsure-yes q` | `[]` |
| with P: `\$P --unsure-yes q` | `[]` |
| **Variables, now seen** | |
| with P: `$P --unsure-yes q` | `[[--topic, cycletest, --unsure-yes, q]]` |
| with P: `${P} --unsure-yes q` | the same |
| with P: `"$P" --unsure-yes q` and `"${P}" --unsure-yes q` | the same, for each |
| with P: `[ $e = 0 ] && { $P --auto --slug q; echo ok; }` | `[[--topic, cycletest, --auto, --slug, q]]` |
| `A=D; B="python $A/wiki-promote.py"; $B --unsure-yes q` | `[[--unsure-yes, q]]` |
| `export S=D; python "$S/wiki-promote.py" --unsure-yes q` | `[[--unsure-yes, q]]` |
| `SLUG=q; python wiki-promote.py --unsure-yes "$SLUG"` | `[[--unsure-yes, q]]` |
| PowerShell: `$S = 'D'; python "$S/wiki-promote.py" --unsure-yes q` | `[[--unsure-yes, q]]` |
| PowerShell: `$S = 'D'; $P = "$S/wiki-promote.py"; & python $P --auto --slug q` | `[[--auto, --slug, q]]` |

### New fixtures
none

### evals/README.md
none
