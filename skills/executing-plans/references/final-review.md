# Final Review and Finish

Part of [executing-plans](../SKILL.md). Every task is complete. This is the whole-branch review for subagent-driven mode and the closing review for task-graph mode; inline mode's variant is in [inline.md](inline.md).

Give the review a package: `bash scripts/review-package PLAN_FILE MERGE_BASE HEAD` (MERGE_BASE = the commit the branch started from, e.g. `git merge-base main HEAD`). Include the printed path in the dispatch so the reviewer reads one file instead of re-deriving the branch diff with git commands.

Dispatch the `reviewer-final` role, using the `code-review` skill's review method: standards plus spec compliance. Give it the package path, the plan and spec paths, the plan's Review Focus and Approach sections verbatim if it has them, and the ledger's deferred-minor, parked, and `Ruling:` lines so it can triage what must be fixed before merge.

## One Fix Wave

Settle the review's open questions first ([Settle open questions](../../code-review/SKILL.md#settle-open-questions)); those the code gets wrong join the findings list.

If that leaves findings, dispatch ONE fix subagent in the `implementer` role with the complete findings list — not one fixer per finding. Per-finding fixers each rebuild context and re-run suites; a real session's final fix wave cost more than all its tasks combined. Each fix is verified by TDD: the failing test first, then the fix, then the suite.

Then run exactly one scoped re-review of the fix wave: `bash scripts/review-package PLAN_FILE FIX_BASE HEAD` over the fix range, with [../re-review-prompt.md](../re-review-prompt.md).

Adjudicate any residual finding as the fix loop's breaker does ([fix-loop.md](fix-loop.md)): park it with a ruling, or rule on the load-bearing ones and ledger what you decided. Only the stops in SKILL.md's Continuous Execution stop you here. There is no second fix wave — residual load-bearing findings surface to your human partner when `finishing-a-development-branch` presents the options.

## Finish

Follow [SKILL.md's Completion](../SKILL.md#completion).
