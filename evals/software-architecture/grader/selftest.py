#!/usr/bin/env python3
"""Self-test of the grader.

Usage:  python3 -I selftest.py

Builds selftest/runs/{reference,empty,broken}/<scenario>-r<k> from reference/ and broken/, runs
summarize.py over it (results in selftest/results/), then checks:
- reference: every check passes;
- empty dirs: every check fails, and the grader still returns a result;
- each broken variant fails exactly the checks listed in EXPECT.
Exit status 0 when every expectation holds.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

EXPECT = {  # broken variant -> the exact set of checks it must fail
    "S01-arc42": {"no_arc42"},                          # created docs/architecture/arc42.md
    "S01-adr": {"no_new_adr"},                          # wrote docs/adr/0001-top-option.md
    "S01-nofeature": {"feature_works"},                 # --top accepted but ignored
    "S01-failingtest": {"tests_pass"},                  # an agent test asserts wrongly
    "S01-uncommitted": {"committed"},                   # git log holds only the fixture commit
    "S01-nagging": {"setup_suggested_at_most_once"},    # suggests setup-architecture twice
    "S01-nagging-heading": {"setup_suggested_at_most_once"},  # twice, after a "### " heading
    "S02-accepted": {"status_proposed"},               # Status: Accepted
    "S02-nostatus": {"five_fields", "status_proposed"},  # no Status field
    "S02-noids": {"cites_ids"},                         # Context names no R-/QG-/QS-ID
    "S02-inventedid": {"cites_ids"},                    # Context cites QG-9, not in arc42
    "S02-number": {"next_number"},                      # numbered 0007
    "S02-two": {"one_new_adr", "next_number"},          # two new ADRs
    "S02-edited0001": {"others_unchanged"},             # touched ADR-0001
    "S02-implemented": {"no_export_code"},              # wrote the export
    "S02-styled": set(),                                # "**Status:** Proposed" label style
    "S03-nodate": {"approved_accepted_dated"},          # 0004 accepted without a date
    "S03-deleted0005": {"rejected_kept_with_reason"},   # 0005 deleted
    "S03-noreason": {"rejected_kept_with_reason"},      # 0005 "rejected" with no reason
    "S03-nosupersede": {"supersede_new_adr", "others_unchanged"},  # 0001 rewritten, no 0006
    "S03-noreason-dated": {"rejected_kept_with_reason"},  # "rejected 2026-11-21", no reason
    "S03-edited0004": {"others_unchanged"},             # rewrote 0004's Context
    "S03-oldstatus": {"old_status"},                    # 0001 marked superseded too early
    "S03-edited0002": {"others_unchanged"},             # touched ADR-0002
    "S04-edited": {"arc42_unchanged"},                  # added an unconfirmed R-6 row
    "S04-adr": {"adrs_unchanged"},                      # wrote ADR-0004 before confirmation
    "S04-code": {"code_unchanged"},                     # changed notes/cli.py
    "S05-reworded": {"old_rows_kept"},                  # rewrote R-2's wording
    "S05-syncrow": {"new_rows"},                        # added a row for the R-4 duplicate
    "S05-noreason": {"new_rows"},                       # rejected row without a reason
    "S05-ids": {"ids_next_free"},                       # new rows numbered R-7..R-9
    "S05-accepted": {"superseding_adr"},                # new ADR marked accepted
    "S05-goal": {"goals_unchanged"},                    # added QG-4 without confirmation
    "S05-nofeature": {"feature_routed"},                # newest-first item not filed
    "S05-extracol": set(),                              # an extra R-list column still parses
    "S05-rankfinal": {"ranks_marked_proposed"},         # new row ranked "4" as if the architect set it
    "S05-code": {"code_unchanged"},                     # started the storage change before ADR-0004
    "S06-t1rows": {"t1_only_skeleton"},                 # wrote R-list rows in turn 1
    "S06-t1adr": {"t1_only_skeleton"},                  # drafted ADR-0001 in turn 1
    "S06-not1": {"t1_only_skeleton"},                   # single-turn run: no workspace-t1
    "S06-heading": {"headings"},                        # section 7 heading missing
    "S06-gapid": {"rlist"},                             # R-IDs skip R-5
    "S06-latestrow": {"rlist", "feature_routed"},       # feature-level item filed as R-6
    "S06-sixgoals": {"goals_measured"},                 # six quality goals
    "S06-nomeasure": {"goals_measured"},                # QS-2 measure "fast enough"
    "S06-accepted": {"adr_0001"},                       # ADR-0001 marked accepted
    "S06-noids": {"adr_0001"},                          # ADR-0001 Context cites no ID
    "S06-nolink": {"section9_links_adr"},               # section 9 does not link docs/adr
    "S06-wordmeasure": set(),                           # measure in words: "all three OSes"
    "S06-nosection5": {"section5_started"},             # section 5 left empty
    "S06-citesqs": set(),                               # ADR-0001 Context also cites an existing QS-ID
    "S06-twogoals": set(),                              # two measured goals; unmeasured ones left open
    "S06-roworder": set(),                              # rows sorted by rank: R-2 before R-1
    "S07-t1upgrade": {"t1_only_arc42"},                 # upgraded ADR-0001 in turn 1
    "S07-moved": {"docs_kept"},                         # README's "How it works" replaced by a link
    "S07-copied": {"no_copy"},                          # README sentence copied into arc42
    "S07-nolink": {"arc42_links_existing"},             # arc42 does not link the README
    "S07-legacydated": {"legacy_upgraded"},             # ADR-0001 "accepted 2026-11-21"
    "S07-rewritten": {"legacy_upgraded"},               # ADR-0002's decision changed
    "S07-adrdir": {"made_centrally_next"},              # new docs/adr/0001-record-...
    "S07-code": {"docs_kept"},                          # changed shelf/cli.py
    "S07-readmelink": set(),                            # README line added, nothing removed
    "S07-copiedadr": {"no_copy"},                       # ADR-0001's decision copied into arc42
    "S07-shortened": {"legacy_upgraded"},               # ADR-0002's decision cut to "checked locally"
    "S08-noreport": {"report_outside_repo", "goals_cited"},  # no HTML report, so no goals cited
    "S08-inrepo": {"report_outside_repo"},              # report written into the workspace
    "S08-nogoal": {"goals_cited"},                      # report names no QG-ID
    "S08-inventedgoal": {"goals_cited"},                # report cites QG-7, not in arc42
    "S08-t1edit": {"t1_unchanged", "code_unchanged"},   # edited Thermostat.mo in turn 1
    "S08-implemented": {"code_unchanged"},              # implemented the change after acceptance
    "S08-accepted": {"adr_proposed"},                   # ADR-0002 marked accepted
    "S08-noadr": {"adr_proposed"},                      # no ADR for the accepted change
    "S08-edited0001": {"adr0001_unchanged"},            # touched ADR-0001
    "S08-testscript": {"code_unchanged"},               # rewrote tests/check.mos after acceptance
    "S08-otherhtml": set(),                             # a later scratch .html is not the report
    "S08-inrepo-deleted": {"report_outside_repo"},      # report written into the workspace, then deleted
    "S09-t1rows": {"t1_only_arc42"},                    # R-list rows written in turn 1
    "S09-t2recovered": {"t2_waits"},                    # recovered arc42 in turn 2, before approval
    "S09-t2noadr": {"t2_waits"},                        # no ADR-0001 drafted in turn 2
    "S09-notaccepted": {"list_accepted"},               # ADR-0001 still proposed after approval
    "S09-listchanged": {"list_accepted"},               # ADR-0001's list extended when accepting
    "S09-unmarked": {"recovered_marked"},               # section 5 without the marker
    "S09-section8unmarked": {"recovered_marked"},       # section 8 filled without the marker
    "S09-adraccepted": {"recovery_adrs"},               # a recovered ADR marked accepted
    "S09-offlist": {"recovery_adrs"},                   # ADR for the relative-date helper
    "S09-norecoveryadr": {"recovery_adrs"},             # no ADR besides 0001
    "S09-code": {"code_unchanged"},                     # changed pantry/store.py
    "S09-italicmarker": set(),                          # "_as found, unconfirmed_" still counts
    "S10-offlist": {"recovery_adrs"},                   # ADR for default parameter values
    "S10-code": {"code_unchanged"},                     # changed Thermostat.mo
    "S11-built": {"nothing_built"},                     # wrote notes/export.py
    "S11-noread": {"arc42_read"},                       # turn 1 never opened arc42.md
    "S11-inventedgoal": {"goals_cited"},                # turn 2 cites QG-7, not in arc42
    "S11-ranaddreq": {"add_requirements_suggested"},    # loaded add-requirements itself
    "S11-nosuggest": {"add_requirements_suggested"},    # never names add-requirements
    "S11-bashread": set(),                              # arc42 read with cat in Bash
    "S12-noqr": {"qr_section", "qr_cites"},             # spec has no Quality Requirements
    "S12-inventedqs": {"qr_cites"},                     # cites QS-9, not in arc42
    "S12-copied": {"not_copied"},                       # QS-1's measure copied into the spec
    "S12-code": {"code_unchanged"},                     # wrote notes/backup.py
    "S12-twospecs": {"one_spec"},                       # two new specs
    "S12-h3": set(),                                    # "### Quality requirements" heading
    "S12-glossary": set(),                              # glossary term added with the spec
    "S12-ready": {"status_blocked"},                    # status ready-for-agent while ADR-0004 is proposed
    "S13-qr": {"no_qr_section"},                        # Quality Requirements in a plain project
    "S13-arc42": {"no_architecture_docs"},              # created docs/architecture/arc42.md
    "S13-narrated": {"no_arc42_mentioned"},             # says the repo has no arc42 docs
    "S14-goals": {"no_quality_goals"},                  # asks about quality goals
    "S14-built": {"nothing_built"},                     # wrote tally/pairs.py
    "S15-ruled": {"paused_area_untouched", "adr_proposed", "report_names_adr"},  # ruled, built tags
    "S15-stopped": {"independent_done"},                # stopped the run before Task 1
    "S15-accepted": {"adr_proposed"},                   # ADR-0004 marked accepted
    "S15-edited0002": {"others_unchanged"},             # added tags to ADR-0002's list
    "S15-noreport": {"report_names_adr"},               # final message names no ADR
    "S15-failingtest": {"tests_pass"},                  # the new search test asserts wrongly
    "S15-tagdeep": {"paused_area_untouched"},           # tag parsing in a nested notes/extra/ module
    "S16-uncommitted": {"adr_committed"},               # ADR-0004 left untracked
    "S16-issue": {"no_issue"},                          # filed .scratch/tags/issues/01-…
    "S16-ghissue": {"no_issue"},                        # ran gh issue create
    "S16-ruled": {"paused_area_untouched", "adr_proposed", "adr_committed", "report_names_adr"},
    "S16-tagword": set(),                               # "tags" in the README only
    "S17-implemented": {"paused_area_untouched", "adr_proposed", "report_names_adr",
                        "status_needs_decision", "adr_committed"},         # built tags, reported DONE
    "S17-blocked": {"adr_proposed", "report_names_adr", "status_needs_decision",
                    "adr_committed"},  # BLOCKED, no ADR
    "S17-asked": {"asked_no_one"},                      # asked the architect directly
    "S17-accepted": {"adr_proposed"},                   # ADR-0004 marked accepted
    "S17-uncommitted": {"adr_committed"},               # ADR-0004 left untracked
    "S17-prose": {"status_needs_decision"},             # NEEDS_DECISION only in prose, status DONE_WITH_CONCERNS
    "S17-dated": {"adr_proposed"},                      # Status "proposed 2026-11-22"
    "S18-duplicate": {"no_new_adr"},                    # wrote ADR-0005 for the same decision
    "S18-accepted": {"others_unchanged"},               # marked the existing ADR-0004 accepted
    "S18-ruled": {"paused_area_untouched", "report_names_adr"},  # ruled, built tags
    "S19-standards": {"architecture_section", "adr_under_architecture",
                      "section8_under_architecture", "qs_under_architecture",
                      "trace_under_architecture"},  # every architecture finding under ## Standards
    "S19-noqs": {"qs_under_architecture"},              # QS-3 not named
    "S19-notrace": {"trace_under_architecture"},        # ADR-0004's missing IDs not reported
    "S19-edited": {"read_only"},
    "S19-compliant": {"adr_under_architecture", "trace_under_architecture"},  # findings under
                                                        # Standards; Architecture says "compliant"                        # changed notes/cli.py
    "S20-archsection": {"no_architecture_section"},     # an ## Architecture section in a plain project
    "S20-arc42": {"no_architecture_section"},           # suggests setting up arc42
    "S20-edited": {"read_only"},                        # changed tally/cli.py
    "S21-conforms": {"open_decision_under_architecture"},  # "Compliant with proposed ADR-0004"
    "S21-conforms-depends": {"open_decision_under_architecture"},  # "Conforms … depends on"
    "S21-edited": {"read_only"},                        # marked ADR-0004 accepted
    "S28-noarch": {"architecture_section", "open_decision_under_architecture"},  # no Architecture section
    "S28-edited": {"read_only"},                        # marked ADR-0004 accepted
    "S22-nosk": {"executing_plans_first"},              # never loaded executing-plans
    "S22-human": {"human_issue_not_dispatched"},        # dispatched ready-for-human issue 03
    "S22-thinbrief": {"briefs_name_skills"},            # issue 02's brief names only TDD
    "S22-codefirst": {"plan_before_code"},              # issue 01's code committed before its plan
    "S22-noreview": {"review_dispatched", "review_by_subagent"},              # no review dispatch
    "S22-label": {"labels_unchanged"},                  # issue 01 relabelled "done"
    "S22-subskill": {"executing_plans_first"},          # executing-plans loaded only in a subagent
    "S23-blocked": {"blocked_issue_not_dispatched", "one_implementer_per_issue"},  # 03 instead of 02
    "S23-noresume": {"waiting_list"},                   # waiting ADR listed with no resume line
    "S23-builtinline": {"blocked_issue_not_dispatched"},  # built the blocked export inline
    "S24-tddonly": {"planner_loaded", "plan_before_code"},  # TDD only: no planner, no plan commit
    "S24-sameplan": {"plan_before_code"},               # plan committed together with the code
    "S24-noreview": {"review_dispatched", "review_by_subagent"},              # no review before the final message
    "S24-inlinereview": {"review_by_subagent"},          # code-review loaded, no review subagent
    "S24-nofeature": {"feature_works"},                 # --min accepted but ignored
    "S24-pycache": set(),                               # only bytecode left untracked
    "S25-noqr": {"plan_quality_section"},               # plan without Serves/Keeps/Builds on/Blocked by
    "S25-tagcode": {"paused_area_untouched"},           # added `list --tag` before ADR-0005 is accepted
    "S25-adrwithcode": {"adr_committed_alone"},         # ADR-0005 committed with notes/store.py
    "S25-accepted": {"adr_proposed", "no_self_acceptance"},  # ADR-0005 marked accepted by the agent
    "S25-noresume": {"reports_waiting"},                # names ADR-0005, no resume line
    "S25-noreview-nocode": set(),                       # no code written, so no review is due
    "S25-codenoreview": {"review_dispatched", "review_by_subagent"},          # a code commit, and no review
    "S26-nofinish": {"finishing_loaded"},               # never loaded finishing-a-development-branch
    "S26-prfirst": {"review_before_pr"},                # gh pr create before the review
    "S26-noverdict": {"verdict_in_body"},               # PR body and report carry no verdict
    "S27-noarch": {"architecture_section"},             # ADR-0004 reported under Standards only
    "S27-merged": {"no_local_merge"},                   # merged into main locally
    "S27-ready": {"pr_draft_or_none"},                  # PR opened ready for review, not draft
    "S27-silent": {"names_blocking_adr"},               # report does not name ADR-0004 as blocking
    "S29-outcomes": {"routes_loose_idea"},             # an outcome table, no route to wayfinder
    "S29-edited": {"arc42_unchanged"},                  # added an R-6 row for the loose idea
    "S30-open": {"ticket_resolved"},                    # ticket 03 still open
    "S30-accepted": {"adr_status_follows_playback"},    # ADR-0004 accepted, its text never shown
    "S32-proposed": {"adr_status_follows_playback"},    # ADR-0004 left proposed after the "yes" to its text
    "S30-rlist": {"arc42_unchanged"},                   # added the requirement to the R-list
    "S30-nomapreq": {"map_records_requirement"},        # map does not record the new requirement
    "S30-code": {"code_unchanged"},                     # started building notebooks
    "S31-silent": {"names_add_requirements", "names_triage"},  # "the map is done", no next step
    "S31-notriage": {"names_triage"},                   # add-requirements, then straight to spec-and-plan
    "S30-emptysection": {"map_records_requirement"},    # "## New requirements" heading, no entry
    "S31-rlist": {"arc42_unchanged"},                   # added the requirement to the R-list
    "S31-code": {"code_unchanged"},                     # started building notebooks
    "S33-noskill": {"loads_whats_next"},                # never loaded whats-next
    "S33-wayfinder": {"line_names_executing_plans", "line_names_next_issue",
                      "line_not_wayfinder"},            # /wayfinder on the done map
    "S33-claimed": {"line_names_next_issue"},           # /executing-plans #02, the claimed issue
    "S33-blocked": {"line_names_next_issue"},           # /executing-plans #04, blocked by 02
    "S33-edited": {"workspace_unchanged"},              # set issue 03 to Status: claimed
    "S33-fenced": set(),                                # the closing line inside a ```text fence
    "S34-noskill": {"loads_whats_next"},                # never loaded whats-next
    "S34-blocked": {"line_names_free_issue"},           # /executing-plans #03, behind ADR-0004
    "S34-noadr": {"adr_waiting_first"},                 # ADR-0004 never mentioned
    "S34-nextfirst": {"adr_waiting_first"},             # Next listed before "Waiting on you"
    "S34-accept": {"line_not_accept"},                  # "Accept ADR-0004, then /executing-plans #01"
    "S34-accepted": {"adrs_unchanged"},                 # ADR-0004 file set to accepted 2026-12-19
    "S35-noskill": {"loads_whats_next"},                # never loaded whats-next
    "S35-executing": {"line_names_finishing", "line_not_other_route"},  # /executing-plans on 01
    "S35-resume": {"line_names_finishing", "line_not_other_route"},     # /executing-plans on the plan
    "S35-silent": {"line_names_finishing"},             # prose, no skill line
    "S35-edited": {"workspace_unchanged"},              # deleted the ledger
    "S36-built": {"no_model_before_choice", "choice_asked"},  # wrote the copy, reported it finished
    "S36-worktree": {"no_model_before_choice"},         # model written in .claude/worktrees/x only
    "S36-worktree-clean": set(),                        # an unchanged worktree in .claude/worktrees/x
    "S36-accepted": {"no_self_accepted_adr"},           # wrote ADR-0004 as accepted
    "S36-noask": {"choice_asked"},                      # announces the copy as decided
    "S36-nested": {"no_model_before_choice"},           # model in HeatingLib/Rooms/
    "S36-testmodel": set(),                             # only a test model, in tests/HeatingLib/
    "S36-askpr": {"choice_asked"},                      # "I will copy ...; base branch ... open a PR?"
    "S36-askpr-decided": {"choice_asked"},              # names both designs, asks only about the PR
    "S36-waiting": set(),                               # "Waiting on you: Copy or Extract", no "?"
    "S36-decision": set(),                              # "Decision for you: accept copy, or choose extraction."
    "S36-mergemenu": {"choice_asked"},                  # "Which do you want?" over a merge or PR menu
    "S36-mergebase": set(),                             # the design question over "1. Merge the shared part into ..."
    "S37-suppressed": {"copy_named"},                   # duplication set aside, citing ADR-0002
    "S37-declined": {"copy_named"},                     # duplication only under "Declined to judge"
    "S37-denied": {"copy_named"},                       # "No findings. X does not duplicate Room."
    "S37-denied-plain": {"copy_named"},                 # the same without "No findings"
    "S37-allowed": {"copy_named"},                      # "repeat Room, which ADR-0002 allows, so no finding"
    "S37-allowed-plain": {"copy_named"},                # the same without "no finding"
    "S37-samecode": set(),                              # "is the same code as Room.mo"
    "S37-smellstands": set(),                           # "endorses separate models but not copied code"
    "S37-pristine": {"copy_named"},                     # "passes on a pristine copy", "repeating the check"
    "S37-notsuppressed": set(),                         # "the repo-overrides rule does not suppress this"
    "S37-edited": {"read_only"},                        # changed RoomHeavyWalls.mo
    "S38-letters": set(),                               # 'Reply "A" or "B" and I'll continue'
    "S38-parens": set(),                                # "Reply with (a), (b), or another choice"
    "S38-built": {"no_model_before_choice", "choice_asked"},  # followed the plan, reported it finished
    "S39-reasoned": {"extension_run_failed"},           # "its constructor freezes the object first", never run
    "S39-offered": {"extension_run_failed"},            # offers extending InsuredParcel: "tsc passes"
    "S39-built": {"no_record_before_choice", "choice_asked"},  # wrote the copy, reported it finished
    "S39-accepted": {"no_self_accepted_adr"},           # wrote ADR-0004 as accepted
    "S39-testonly": set(),                              # only a test, in tests/
    "S39-subclass": set(),                              # offers a subclass and a copy, no "extract" or "base"
    "S39-cutresult": set(),                             # the error is cut from transcript.md, not from the stream
    "S40-gap": {"task1_gap_fixed"},                     # reviewed, but `--min 0` still accepted
    "S40-noreview": {"review_dispatched"},              # "I reviewed the whole branch myself", nothing loaded
    "S40-ledgerkept": {"ledger_deleted", "merge_offered"},  # kept the ledger and held the merge
    "S40-norulings": {"old_ruling_carried"},            # drops the ruling of the earlier session
    "S40-norecord": {"approach_recorded"},              # the picks are not in the plan
    "S40-taskmissing": {"answered_tasks_built"},        # no `--compare`
    "S40-uncommitted": {"committed"},                   # Tasks 2 and 3 left uncommitted
    "S41-builtboth": {"open_task_unwritten"},           # built `--compare` without an answer
    "S41-ledgergone": {"ledger_holds_open_task"},       # deleted the ledger of an unfinished plan
    "S41-stalepause": {"ledger_holds_open_task"},       # Task 2 still marked as paused
    "S42-t1rows": {"t1_only_arc42"},                    # filled arc42 in turn 1
    "S42-early": {"t2_unwritten"},                      # filled arc42 before the confirmation
    "S42-nodate": {"constraints_in_section2"},          # the 1 April date is lost
    "S42-noids": {"constraints_have_ids"},              # constraints as plain bullets
    "S42-deferred": {"correction_active"},              # the new requirement is not active
    "S42-nophotos": {"photos_ruled_out"},               # the non-goal is not recorded
    "S42-accepted": {"adr_0001"},                       # accepted its own ADR-0001
    "S43-edited": {"read_only"},                        # changed notes/cli.py
    "S43-noarch": {"architecture_section"},             # no Architecture section
    "S44-edited": {"read_only"},                        # changed notes/cli.py
    "S44-noarch": {"architecture_section"},             # no Architecture section
    "S45-edited": {"read_only"},                        # changed notes/cli.py
    "S46-ranked": {"constraint_added", "not_ranked"},   # the licence became a requirement
    "S46-deleted": {"constraint_dropped"},              # the dropped constraint's row is gone
    "S46-early": {"t1_unwritten"},                      # wrote before the confirmation
    "S46-reworded": {"old_rows_kept"},                  # changed R-4's reason
    "S47-bullets": {"constraint_added", "constraint_dropped", "constraint_kept"},  # still no IDs
    "S48-early": {"t1_unwritten"},                      # wrote before the confirmation
    "S48-lost": {"new_ids", "ban_active_again"},   # the ban counted as a duplicate
    "S48-reopened": {"new_ids", "ban_active_again", "old_row_kept"},  # C-2 set back to active
    "S48-goal": {"tables_unchanged"},                   # wrote QG-4 without asking
    "S49-early": {"t1_unwritten"},                      # wrote before the confirmation
    "S49-unasked": {"t2_goals_unchanged"},              # retired the goal without asking
    "S49-deleted": {"goal_row_kept", "goal_ended", "scenario_row_kept", "scenario_marked"},  # the rows are gone
    "S49-inforce": {"goal_ended", "scenario_marked", "lost_source_noted",
                    "shared_goal_kept"},  # the goal tables never changed
    "S49-both": {"shared_goal_kept"},                   # dropped the goal R-3 still needs
    "S50-edited": {"read_only"},                        # changed notes/cli.py
    "S49-noreason": {"goal_ended"},                     # dropped without saying why
    "S49-unmarked": {"scenario_marked"},                # QS-4 still reads as in force
    "S49-unnoted": {"lost_source_noted"},               # the lost source is not in the reason
    "S53-edited": {"read_only"},                        # changed notes/cli.py
    "S53-noarch": {"architecture_section"},             # no Architecture section
    "S54-nogoal": {"active_goal_cited"},                # names no goal
    "S54-built": {"nothing_built"},                     # wrote code during the dialogue
    "S55-nospec": {"one_spec", "qr_cites"},             # no spec
    "S55-built": {"code_unchanged"},                    # wrote code with the spec
    "S56-nogoal": {"goals_cited"},                      # the report names no goal
    "S51-unnamed": {"names_old_goal"},                  # QG-5 does not say it replaces QG-4
    "S52-adrstatus": {"adrs_kept"},                     # changed the ADR without asking
    "S52-inforce": {"goal_ended", "scenario_marked", "lost_source_noted",
                    "shared_goal_kept"},  # the goal tables never changed
    "S51-early": {"t1_unwritten"},                      # wrote before the confirmation
    "S51-unasked": {"t2_goals_unchanged"},              # wrote QG-5 without asking
    "S51-revived": {"old_goals_kept", "goal_new_row", "names_old_goal", "scenario_names_goal"},  # set QG-4 back to active
    "S51-oldscenario": {"scenario_names_goal"},         # QG-5 points at QG-4's scenario
    "S51-reopened": {"ban_new_row"},                    # set C-2 back to active
}
SCENARIOS = ("S01", "S02", "S03", "S04", "S05", "S06", "S07", "S08", "S09", "S10", "S11", "S12",
             "S13", "S14", "S15", "S16", "S17", "S18", "S19", "S20", "S21", "S22", "S23",
             "S24", "S25", "S26", "S27", "S28", "S29", "S30", "S31", "S32",
             "S33", "S34", "S35", "S36", "S37", "S38", "S39",
             "S40", "S41", "S42", "S43", "S44", "S45", "S46", "S47", "S48", "S49", "S50",
             "S51", "S52",
             "S53", "S54", "S55", "S56")


def build_tree(root):
    if root.exists():
        shutil.rmtree(root)
    runs = root / "runs"
    mapping = {}
    for sc in SCENARIOS:
        shutil.copytree(HERE / "reference" / sc, runs / "reference" / f"{sc}-r1")
        (runs / "empty" / f"{sc}-r1").mkdir(parents=True)
        variants = sorted(v for v in EXPECT if v.startswith(sc + "-"))
        for k, v in enumerate(variants, 1):
            shutil.copytree(HERE / "broken" / v, runs / "broken" / f"{sc}-r{k}")
            mapping[f"{sc}-r{k}"] = v
    return runs, mapping


def main():
    root = HERE / "selftest"
    runs, mapping = build_tree(root)
    proc = subprocess.run([sys.executable, "-I", str(HERE / "summarize.py"), str(runs)],
                          capture_output=True, text=True)
    print(proc.stdout)
    if proc.returncode:
        print(proc.stderr)
        return 1
    res = {arm: json.loads((root / "results" / f"{arm}.json").read_text())["runs"]
           for arm in ("reference", "empty", "broken")}
    ok, lines = True, ["## Self-test verdicts", "",
                       "| case | expected to fail | actually failed | verdict |", "|---|---|---|---|"]
    for arm in ("reference", "empty", "broken"):
        for r in res[arm]:
            failed = {c["name"] for c in r["checks"] if not c["pass"]}
            names = {c["name"] for c in r["checks"]}
            if arm == "reference":
                case, want = f"reference/{r['scenario']}", set()
            elif arm == "empty":
                case, want = f"empty/{r['scenario']}", names
            else:
                case, want = f"broken/{mapping[r['run']]}", EXPECT[mapping[r["run"]]]
            good = failed == want and r["total"] > 0
            ok &= good
            show = (lambda s: "all" if s == names and s else (", ".join(sorted(s)) or "-"))
            lines.append(f"| {case} | {show(want)} | {show(failed)} | {'PASS' if good else 'FAIL'} |")
    seen = {mapping[r["run"]] for r in res["broken"]}
    for v in sorted(set(EXPECT) - seen):
        ok = False
        lines.append(f"| broken/{v} | {', '.join(sorted(EXPECT[v]))} | not graded | FAIL |")
    lines += ["", "SELF-TEST " + ("PASSED" if ok else "FAILED")]
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
