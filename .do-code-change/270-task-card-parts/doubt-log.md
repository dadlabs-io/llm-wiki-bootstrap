# Doubt log

Step 1: no non-trivial decision (one new `_apply` branch: digits-only parse, `""` pops the key; behaviour pinned by the frozen tests).

## Step 2: parent_of and rule 8
CLAIM: "parent_of accepts a link only for a real int naming another existing card that has no part_of key, and rule 8 reports exactly the other links with a message built from the card's own file name and value, so an unrelated edit never adds or changes a rule 8 string and a breach on disk never blocks a write."
Cycle 1: `id: true` on a card file is read as id 1 by the existing Card.id (isinstance), so a link to 1 resolves to it — trade-off (pre-existing Card.id/rule 3-4 behaviour, outside this change; a bool id is not a part_of case); duplicate ids make the verdict depend on by_id's first-seen file — trade-off (rule 3 already reports the duplicate; by_id semantics are existing); a link to an unparseable card is reported as "must name another card that is not itself a part", not the parse error — trade-off (rule 4 reports the parse error on that card; the message text is fixed by the plan); the message also depends on the target's id/part_of, so editing those is not "unrelated" — contract misread (the plan's unrelated edits are title, status, next and other non-link fields; the tests edit next, status and title).
STOP: trivial findings (no artifact change; reviewer one tier down, haiku, no different family available)
