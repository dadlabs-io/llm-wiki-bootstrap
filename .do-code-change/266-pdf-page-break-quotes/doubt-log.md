# Doubt log — 266-pdf-page-break-quotes

no non-trivial decision, steps 1-6. The one new branching function (`drop_page_breaks`) implements a matching rule the plan pinned
line by line ("the implementer does not choose it"), every branch of it is behaviour-tested (a test red first, or a guard whose
bite the hand mutation pass proved: 22 of 27 mutants killed, the 5 survivors named in implement-log.md), and where the drop sits
(`check_quotes`, after `split_transcriptions`) was decided and argued in the plan and confirmed by the requester.
