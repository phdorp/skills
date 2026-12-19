# Word filters spec

Status: ready-for-agent
Map: .scratch/word-filters-map/map.md

## Problem Statement

`tally` counts every word, so common words such as "the" and "and" crowd the top of the list and
the words a user cares about are hard to find.

## Solution

Filters that leave words out before they are counted: an ignore list, a stop-word file, a
built-in English stop-word list, and minimum and maximum word lengths. A `.tallyrc` file holds a
user's usual filters.

## Implementation Decisions

- Filters live in `tally/filters.py`; `tally/cli.py` builds them from the command line.
- A filtered word never reaches the counts (map decision 03).
- `--stop-words FILE` reads one word per line, skipping blank lines and `#` comments (map
  decision 02).

## Issues

01 ignore list, 02 stop-word file, 03 minimum length, 04 built-in English list, 05 comments in
stop-word files, 06 maximum length, 07 `.tallyrc`, 08 README section for the filters.
