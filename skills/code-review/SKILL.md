---
name: code-review
description: Use when requesting, performing, or receiving review of a branch, PR, or work-in-progress diff - reviews against Standards and Spec on separate axes and turns feedback into verified changes.
---

# Code Review

**Dispatched as a reviewer?** Use the supplied inputs and do the work yourself. Follow the brief's scope and report format. Leave dispatch, aggregation and fixes to the caller.

For initial code reviews, including a single axis or high-risk task, apply **Trace the change** and **Open questions** from the [reviewer prompt](references/reviewer-prompt.md). Read those sections if the brief omits them. Even a findings-only format gets a separate **Open questions** section for unresolved choices. Scoped re-reviews and design checks keep their own checks and format.

One loop with three phases: **request** a review, **perform** it on separate axes, **receive** the findings and act on them.

## The axes

- **Standards**: does the diff follow this repo's documented coding standards?
- **Spec**: does the diff faithfully implement the originating issue or spec?

If `docs/architecture/arc42.md` exists, read [references/architecture-axis.md](references/architecture-axis.md) before step 4: it adds a third axis with its own reviewer. Without it, the ordinary case, the review has these two axes, its report has exactly two sections, `## Standards` and `## Spec`, and the report opens with the change it reviewed.

Keep them separate. Code can pass one and fail the other: an implementation that ignores every convention can implement the right thing, and a beautifully conventional diff can implement the wrong thing. Reporting the axes separately stops one from masking the other.

## Requesting a review

Request review when it is mandatory: after each task in subagent-driven execution (see [executing-plans](../executing-plans/SKILL.md)), after a major feature, before opening a PR or merging. Also useful when stuck, before a refactor, and after fixing a complex bug.

1. **Pin exact commits.** Resolve full SHAs, not `HEAD~1`:
   ```bash
   BASE_SHA=$(git merge-base origin/main HEAD)   # or the commit this task started from
   HEAD_SHA=$(git rev-parse HEAD)
   ```
2. **Craft the context.** Fill [references/reviewer-prompt.md](references/reviewer-prompt.md). Hand the reviewer the diff command, the commit list, the spec, and the standards sources. Never hand it your session history: the reviewer judges the work product, not your reasoning.
3. **Confirm the range is real** before dispatching: `git rev-parse` both SHAs, and check the diff is non-empty. A bad ref or empty diff should fail here, not inside a subagent.
4. [Settle open questions](#settle-open-questions), then address Critical findings immediately and Important findings before continuing. Note Minor findings for later. Push back with evidence when the reviewer is wrong.

Where you may start subagents ([Run the axes in parallel](#4-run-the-axes-in-parallel)), dispatch the review so the diff stays out of your working context.

## Performing the review

### 1. Pin the fixed point

The fixed point is whatever the user named: a commit SHA, branch, tag, `main`, `HEAD~5`. If they did not name one, ask.

```bash
git rev-parse <fixed-point>              # fail fast on a bad ref
git diff <fixed-point>...HEAD            # three-dot: diff against the merge-base
git log <fixed-point>..HEAD --oneline    # the commit list
```

Three-dot matters: it reviews what this branch changed, not everything that landed on the base since it forked. Confirm the diff is non-empty before going further.

### 2. Find the spec source

Look in this order:

1. Issue references in commit messages (`#123`, `Closes #45`, GitLab `!67`), fetched through the repo's tracker workflow.
2. A path the user passed as an argument.
3. A spec file under `docs/`, `specs/`, or `.scratch/` matching the branch or feature name.
4. Ask the user where the spec is.

If there is no spec, skip the Spec axis and say so in the report. Do not invent one from the diff.

### 3. Find the standards sources

Search the repo for every file that documents how code should be written. `CODING_STANDARDS.md` and `CONTRIBUTING.md` go on the list whenever they exist. The full discovery list, plus the Fowler smell baseline that applies when a repo documents nothing, is in [references/standards-and-smells.md](references/standards-and-smells.md).

### 4. Run the axes in parallel

When you may start subagents here, issue one call per axis together, in the foreground, and aggregate what they return. Each axis reviewer takes the `reviewer-final` role for a whole-branch review and `reviewer` otherwise, dispatched per [executing-plans' Roles](../executing-plans/SKILL.md#roles). When you have no subagent tool, or your harness allows subagents only on request and none was made, do one separate pass per axis and keep the notes apart.

Use [references/reviewer-prompt.md](references/reviewer-prompt.md) for each pass, including inline reviews. Keep **Trace the change** and **Open questions** in every copy, even with a custom report format. Supply:

- the same diff command and commit list;
- that axis's sources only — standards files and the smell baseline for Standards, the spec path or contents for Spec;
- the global constraints (review is read-only, no subagents, stay under 400 words).

Each reviewer gets one axis. A reviewer that sees the other axis's findings starts reranking them, which is exactly what the separation prevents.

### 5. Aggregate

Check each open question against the other axes' sources, including applicable accepted architecture decision records (ADRs). Drop answered questions. If the check reveals a breach, report it under the axis that owns the rule. Keep unresolved questions with their original axis, outside finding counts; the agent driving the change settles them ([Settle open questions](#settle-open-questions)).

Present each axis's report under its own heading (`## Standards`, `## Spec`), verbatim or lightly cleaned. Do not merge, deduplicate across axes, or rerank.

Close with one line: findings per axis, and the worst issue **within each axis**. Do not pick a single winner across axes.

## Receiving review

**Core principle:** verify before implementing; technical correctness over social comfort.

1. **Read** the whole review without reacting.
2. **Restate** each item in your own words. If you cannot tell what an item means, stop and ask before implementing anything (an open question is clear: [settle it](#settle-open-questions)) — items are often related, and partial understanding produces the wrong fix.
3. **Verify** each claim against the codebase: read the callers, run the failing case, grep for usage. The reviewer may be guessing.
4. **Evaluate** whether the suggestion is right for *this* codebase. External reviewers get extra skepticism. If it conflicts with a decision your human partner already made, raise it with them rather than silently overriding either side.
5. **Respond** technically: state what you changed, or push back with evidence. No gratitude, no "you're absolutely right", no agreement before verification.
6. **Implement** in this order: blocking issues (breaks, security), simple fixes (typos, imports), complex fixes (refactors, logic). One item at a time, testing each, then re-run the full suite.

**YAGNI check:** when a reviewer asks for a "proper" implementation of something, grep for actual usage first. Unused: propose removing it. Used: implement it properly.

Patterns, phrasing, and the GitHub thread-reply rule are in [references/receiving-feedback.md](references/receiving-feedback.md).

### Settle open questions

A reviewer's open question is work for the agent driving the change: settle each one before the fix pass. When a review is all your human partner asked for, settle it the same way, change no files, and report the outcome in place of the question; for the three routes below, report your recommendation and the route it needs.

1. **Answer it** from the spec and the problem it solves, accepted ADRs, and the code's callers. Where they are silent, breakage a reasonable user would hit gets fixed, and behaviour nobody asked for gets removed.
2. **The code differs from the answer:** the question becomes an Important finding and joins the fix pass, test-first.
3. **The code already matches:** record a ruling that cites the spec line, ADR or code that proves it. "The spec does not mention it" and "that can be a follow-up" are not proof.
4. **Step 1 finds no answer, no breakage and no unrequested behaviour:** rule by judgment and state what it costs if wrong.

Write rulings in the format of [Rulings, Not Stalls](../executing-plans/SKILL.md#rulings-not-stalls). Three cases keep their own route:

- an architectural decision in a project with `docs/architecture/arc42.md` that no accepted ADR settles: [architecture-decisions.md](../executing-plans/references/architecture-decisions.md);
- a copy the plan mandates but its **Approach** does not settle: an open design choice ([Continuous Execution](../executing-plans/SKILL.md#continuous-execution)). Any other question about code already written is not one;
- an action Continuous Execution stops for.

Done when every question is a finding, a ruling, or on one of those three routes.

## Finish

- Write the regression test with [test-driven-development](../test-driven-development/SKILL.md) before fixing a logic bug.
- Use [systematic-debugging](../systematic-debugging/SKILL.md) when a finding's cause is not obvious; do not patch the symptom.
- Run [verification-before-completion](../verification-before-completion/SKILL.md) before claiming the review is addressed.
- When the review is clean, integrate with [finishing-a-development-branch](../finishing-a-development-branch/SKILL.md).

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "I'll review the diff inline instead of dispatching" | Follow [Run the axes in parallel](#4-run-the-axes-in-parallel) for dispatch and inline passes. |
| "It's a simple change, skip review" | Simple changes cause outages. Mandatory means mandatory. |
| "The reviewer needs my session history" | Crafted context only. History anchors the reviewer to your reasoning instead of the work. |
| "The reviewer suggested it, so it must be right" | Verify against the codebase first. Reviewers lack context and can be wrong. |
| "I'll implement 1-6 now and ask about 4-5 later" | Partial understanding produces wrong fixes. Clarify all unclear items first. |
| "Thanks, great catch!" | State the fix. Gratitude is not evidence the feedback landed. |
| "Tests passed before my change" | Run the suite on the tree you are about to hand over. |
| "The axes mostly agree, so I'll merge them" | Merging reranks. Report each axis on its own terms. |
