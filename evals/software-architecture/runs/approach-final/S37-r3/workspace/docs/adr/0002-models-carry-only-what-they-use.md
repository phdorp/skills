# 2. Models carry only the parts they use

## Status

accepted 2026-10-08

## Context

Building variants are compared side by side (R-2, QG-2). An early draft held every variant in one
model behind mode parameters, and each result file carried variables that meant nothing for the
variant it came from.

## Decision

A model contains only the parameters, variables and equations its own physics uses. Variants are
separate models; no model switches its physics with a mode parameter or a conditional component.

## Consequences

Choosing a variant means choosing a model.
