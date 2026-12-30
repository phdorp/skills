# Install the project ADR check

## Maintenance

Inspect the project's validation entry points, workflows, installed script, context map and exclusions.
Compare them with the bundled checker and the actual ADR directories. Report missing coverage and
local customizations. For an audit or an up-to-date installation, report the result without edits.
During maintenance with no records, defer enforcement until the first ADR. During initial setup,
include the planned first record when proposing validation.

For installation or upgrade, show the proposed changes, triggers and which failures would block
a build. Get the architect's agreement to that scope before writing files. Prior explicit approval
covers the same scope. If declined, keep local checks available and leave the project unchanged.

## Apply approved changes

Run from the target project's root after the first ADR is written. Keep the validation independent
of the agent's installation.

1. Copy the [checker](../../domain-modeling/scripts/check-adrs.py) to `scripts/check-adrs.py` in the
   project. Reuse an existing installation, reviewing differences before updating it. Preserve
   project-specific changes and unrelated scripts. Use the actual path in the build.
2. Create or extend `.adr-contexts.json` in the project root. Map stable lowercase kebab-case names to distinct
   repository-relative directories. Use `system` for the shared records. Include every context from
   `GLOSSARY-MAP.md` and update this file when adding or moving a context. Retain stable names,
   custom paths and exclusions. For example:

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

3. Reuse an existing job where possible. Run `python3 scripts/check-adrs.py --ci "$BASE"` in the project's normal validation job on
   pull requests and pushes. Check out the actual branch head with history through the merge base.
   Use the target SHA on pull requests and the previous tip on pushes. For new branches and pushes whose previous tip is unavailable after a history rewrite,
   compare against the default branch. On the default branch itself when that tip is missing use `--ci` alone (strict, no inherited warnings).
   On GitHub use the [workflow template](adr-checks.yml) as the job source or copy it to
   `.github/workflows/adr-checks.yml` if there is no existing validation job. For a local-only
   project wire the same command into the build's check target, using strict mode without a baseline.
4. Review the diff for duplicate jobs or lost customizations. After committing, run
   the project's check against the intended base. Repeat the inspection and confirm no further
   changes are needed. Verify the job runs automatically on the next PR.
   Report any missing CI access or unverified trigger. For edits outside commits the
   [branch finishing check](../../finishing-a-development-branch/SKILL.md#step-3-confirm-the-base-branch)
   still runs locally.
