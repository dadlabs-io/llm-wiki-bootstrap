# Red-team round 2 — 255-repo-link-gaps (plan.md revised, 470dca9)

Run by a fresh `architect` instance with `strategy-red-team` and one `red-team-reviewer`; read-only guard PASS (790 files, HEAD unchanged). Written by the orchestrator from the report, 2026-11-30.

## Kill-assumptions (ranked)

### R2-1 — All-dot paths go from refused to filed (Fix class: plan error)
- **Claim:** "A final `.` is kept only when it is the owner or the name segment … GITHUB_NAME already refuses it", with "drop each `.` segment that is followed by another segment".
- **Fails if:** every segment is a dot. Probed read-only: today `https://github.com/./.` gives `github_repo_link = ('.', '.')`, refused with no command (`wiki-update.py:940-943`). After the plan it tidies to `https://github.com/.`, one segment: `github_repo_link` None, `unreadable_github_link` False, filed as an owner page (exit 0). The frozen dots test (`test_repo_link_forms.py:395`) has only `/example/..`, `/../demo`, `/example/.`.
- **Cheapest test:** `https://github.com/./.` and `https://github.com/././` expect exit 2, "Refusing", no command.
- **Fix:** proposed by the red-team: when every segment after the host is `.`, leave the path untouched.

### R2-2 — A dot beside an empty segment goes from refused to filed (Fix class: plan error)
- **Claim:** "Leading and interior empty segments are never touched", with the dot drop.
- **Fails if:** `https://github.com/.//demo` or `//./demo`: refused today (`unreadable_github_link` drops empties, counts `.` and `demo`, two); after the dot drop `//demo`, one segment, filed as a page. Against Decision 4. Reasoned from `_source_identity.py:112-115`, not run.
- **Fix:** proposed: drop dot segments only when no empty segment stands in the path.

### R2-3 — The whitespace-after-host test's placement is unstated (Fix class: plan error)
- **Fails if:** the pattern sits after `GITHUB_HOST_LINK.match` in `unreadable_github_link`: the host regex needs `$ / : ? #` straight after `github.com` (line 99), so `https://github.com o/r` fails the match and returns False early (`:108-109`), filed as a page.
- **Fix:** state that the after-host test runs before the host-regex early return, and the in-path test after the repo-link read.

### R2-4 — Whitespace or `..` anywhere in a path refuses working page links (Fix class: choice)
- `https://github.com/o/r/blob/main/a b.md` (named in Risks) and `https://github.com/o/r/blob/main/../x.md` (not named) are filed as pages today and refused after. A U+2028 or U+0085 in a github.com page path is also refused by the generic unreadable sentence rather than the control-character sentence (`\s` matches them; the unreadable check runs first). Decision 4 names whitespace and `..` as not obvious; none of the 414 filed links is odd.
- **Options:** (a) as planned, refuse anywhere in the path; (b) refuse only when the odd character makes a two-segment repo-shaped link unreadable. At least add `..` to Risks.

### R2-5 — Undisclosed changed outcomes (Fix class: plan error, contract gap)
- `https://github.com/o/r/.` and `/o/r/./`: pages today, repo refusals after. `https://github.com/example/a\b`: refused today by the name rule, the page `example/a/b` after the `\` read. Name these in Risks.

## What holds up
- K3's `\` before the scheme repair, with query/fragment split off first.
- The frozen line-break test (break in the query) stays a repo refusal with one canonical command.
- The frozen dots test stays green; `/example/..` and `/../demo` are read as repo links first so the name refusal wins.
- `…/example/de mo` stays refused; `//ORGS/x`, `/orgs/example//`, `/pull/5//` stay pages.
- Non-github inputs unchanged.
- An interior `\n` in a path is stripped by `urlsplit`, so it goes down the repo route today and after (probed): noise.
- The `./demo` owner-page change is disclosed and requirement-backed.

## Could not assess
- No standing rule found: the dot drop, the final-`.` keep, the `..` and whitespace refusals (Decision 4 is the only governing text).
- Interior empties in 3+ segment paths: Decisions needed 7, already put to Mark.
- Colon and port paths (`git@github.com:<path>`, `ssh://…:22//`): the plan does not say whether it splits on `/` only or on `/` and `:`.
- Frozen suites not run against an implemented tidy.

VERDICT: KILL-ASSUMPTIONS FOUND — one reviewer run, five ranked items (two probed read-only against the existing identity functions); the project was not changed.
