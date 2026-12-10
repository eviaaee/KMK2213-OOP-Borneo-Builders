# Appendix C — Design Decision Log (Member 5 contribution)

The following records documented implementation choices and their technical rationale. Alternatives are retrospective comparisons, not claims about unrecorded group discussions.

| # | Date | Decision | Alternative considered (retrospective) | Reason | Member |
|---|---|---|---|---|---|
| 1 | Dec 2026 | Extend SQLite Connection with ClosingConnection | Default context manager | Preserve transaction handling while releasing file handles | Brenda; commit 44b79b2 |
| 2 | Dec 2026 | Use ClosingConnection as Repository connection factory | Manually close at every call site | Centralise cleanup and reduce missed closes | Brenda; commit 44b79b2 |
| 3 | Dec 2026 | Use explicit UTF-8 for frontend test file reads | Platform default encoding | Improve Windows compatibility | Brenda; commit 598a1bc |
| 4 | Dec 2026 | Integrate dining table availability with website | Static table availability | Reflect actual table state in the interface | Brenda; commit 8a3de36 |
| 5 | Dec 2026 | Maintain R1–R10 verification documentation | Unstructured demonstration notes | Make evidence easier to locate during assessment | Brenda; commit 84feebe |
| 6 | 10 Dec 2026 | Verify instructor RV 1 locally before integration | Upload revised files without testing | Establish a reproducible baseline and distinguish instructor changes | Brenda; local testing evidence |

Confirm exact historical dates and alternatives before signing the group log. These six rows are Member 5 evidence; they do not establish six independently agreed group decisions.
