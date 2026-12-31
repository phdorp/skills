# Question rounds

How to ask when many questions are open. Used by [design-dialogue](../SKILL.md) for design
decisions and by [quality-requirements](../../quality-requirements/SKILL.md) for the requirements
interview.

Work in **rounds**. The **frontier** is every open question whose prerequisites are settled: what
you can ask now without guessing at an answer you have not heard. Ask the whole frontier in one
round, then wait. Number the questions on across rounds, and format each one:

```
❓ **Q1** - **<question title>**: <question body, including choices when useful>

➡️ <your recommended answer>
```

Word each question so "yes" accepts the recommendation.

Recompute the frontier from the answers and ask the next round. A question whose answer depends
on another question still open belongs to a later round.
