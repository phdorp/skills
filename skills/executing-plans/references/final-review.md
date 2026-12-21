# Final Review and Finish

Part of [executing-plans](../SKILL.md). Every task is complete. This is the whole-branch review for subagent-driven mode and the closing review for task-graph mode; inline mode's variant is in [inline.md](inline.md).

Give the review a package: `bash scripts/review-package PLAN_FILE MERGE_BASE HEAD` (MERGE_BASE = the commit the branch started from, e.g. `git merge-base main HEAD`). Include the printed path in the dispatch so the reviewer reads one file instead of re-deriving the branch diff with git commands.

When final-review delegation is available and permitted, dispatch the `reviewer-final` role, using the `code-review` skill's review method: standards plus spec compliance. Give it the package path, the plan and spec paths, the plan's Review Focus section verbatim if it has one, and the ledger's deferred-minor, parked, and `Ruling:` lines so it can triage what must be fixed before merge.

When final-review delegation is unavailable or prohibited, use [inline.md](inline.md#final-review) through its fix pass for the review, fix pass, and disclosure instead, reusing the package above. Then skip One Fix Wave and go to [Finish](#finish) — in mode 3, continue at step 2 of [task-graph.md's Review and Finish](task-graph.md#review-and-finish) instead.

## One Fix Wave

If the review returns findings and fix and re-review dispatches are permitted, dispatch ONE fix subagent in the `implementer` role with the complete findings list — not one fixer per finding. Per-finding fixers each rebuild context and re-run suites; a real session's final fix wave cost more than all its tasks combined. Each fix is verified by TDD: the failing test first, then the fix, then the suite.

After that delegated fix wave, run exactly one scoped re-review: `bash scripts/review-package PLAN_FILE FIX_BASE HEAD` over the fix range, with [../re-review-prompt.md](../re-review-prompt.md).

After that re-review, adjudicate any residual finding as the fix loop's breaker does ([fix-loop.md](fix-loop.md)): park it with a ruling, or rule on the load-bearing ones and ledger what you decided. Only the stops in SKILL.md's Continuous Execution stop you here. There is no second fix wave — residual load-bearing findings surface to your human partner when `finishing-a-development-branch` presents the options.

If findings need fixes and either fix or re-review delegation is unavailable or prohibited, use the fix pass in [inline.md](inline.md#the-one-fix-pass) instead, then proceed to Finish. With no findings, proceed directly to Finish. In mode 3, either way, continue at step 2 of [task-graph.md's Review and Finish](task-graph.md#review-and-finish) instead of Finish.

## Finish

Before you delete anything, collect every ledger line containing `Ruling:` — preflight rulings, parked findings, breaker adjudications, all of them — into your final message under "Rulings I made", in the order you made them, each with what it costs if wrong. Collect every `minor (deferred)` line under "Deferred minors". Both lists are exhaustive: if the ledger holds a ruling, the list holds it. That list is the only place the decisions you took on your human partner's behalf reach them — they read it and rework whatever you got wrong. A ruling that dies with the workspace was a decision made in secret.

When the final review is clean and its fixes are merged, delete this plan's workspace (`rm -rf <workspace>`) — the git history is the record now. Sibling directories belong to other plans; leave them alone.

Use `finishing-a-development-branch`.
