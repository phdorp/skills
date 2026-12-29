# Install the project ADR check

Run from the target project's root after the first ADR is written. Keep the validation independent
of the agent's installation.

1. Copy the [checker](../../domain-modeling/scripts/check-adrs.py) to `scripts/check-adrs.py` in the
   project. Reuse an existing installation, reviewing differences before updating it. Preserve
   unrelated scripts and use the actual path in the build.
2. Write `.adr-contexts.json` in the project root. Map stable lowercase kebab-case names to distinct
   repository-relative directories. Use `system` for the shared records. Include every context from
   `GLOSSARY-MAP.md` and update this file when adding or moving a context. For example:

   ```json
   {
     "system": "docs/adr",
     "billing": "src/billing/docs/adr"
   }
   ```

   Discovery checks for unregistered numbered records under any `docs/adr` directory. For fixtures,
   examples or vendored projects, commit a root `.adrignore` with one literal repository-relative
   directory per line (for example `tests/fixtures/`). Blank lines and lines starting with `#` are
   ignored. Exclusions affect discovery only. Registered contexts are always checked.

3. Add `python3 scripts/check-adrs.py --ci "$BASE"` to the project's normal validation job on
   pull requests and pushes. Check out the actual branch head with history through the merge base.
   Use the target SHA on pull requests and the previous tip on pushes. For new branches and pushes whose previous tip is unavailable after a history rewrite,
   compare against the default branch. On the default branch itself when that tip is missing use `--ci` alone (strict, no inherited warnings).
   On GitHub use the [workflow template](adr-checks.yml) as the job source or copy it to
   `.github/workflows/adr-checks.yml` if there is no existing validation job. For a local-only
   project wire the same command into the build's check target, using strict mode without a baseline.
4. Include the script, map and build changes with the architecture setup. After committing, run
   the project's check against the intended base. Verify the job runs automatically on the next PR.
   Report any missing CI access or unverified trigger. For edits outside commits the
   [branch finishing check](../../finishing-a-development-branch/SKILL.md#step-3-confirm-the-base-branch)
   still runs locally.
