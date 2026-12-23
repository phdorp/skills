# Inheritance: sharing between model variants

Read when two models should share declarations or equations - one base class, several
bases, or copying between variants - or when omc fails with "Too many equations" after a
second `extends`. Facts verified with omc 1.27.2 (2026-12-23, scratch probes during a
library review); the minimal probe models are at the end, re-run them before relying on
a fact on another version.

## One extends is the readable default

A partial base with the shared interface and equations, one `extends` per variant, reads
in one pass. When variants differ along two axes (e.g. 5-DOF/6-DOF and flat/round earth),
a single-inheritance hierarchy can share along one axis only; the other axis is copied by
design. Share along the axis with the heavier or more reused content, and guard the
copied side with a cross-check test (the locked variant must reproduce the other's
trajectory).

## What multiple extends does on omc 1.27.2

- `extends A; extends B;` with A and B sharing no ancestor: works; models check and
  simulate.
- A diamond - the same base reached through two extends paths - merges declarations (the
  common base's variables appear once) but NOT `equation`, `algorithm` or `when`
  sections: those written in the common base arrive once per path, even byte-identical
  ones. checkModel reports success and counts the duplicates; a closed model fails only
  at build with "Too many equations, over-determined system". A checkModel-only gate is
  blind to this; only a gate that compiles catches it. Declaration bindings
  (`Real a = 2.0;`) and `connect` equations merge, so a diamond over a base holding only
  those simulates; a duplicated `initial equation` builds, with an "initial conditions
  are over specified" warning.
- A mixin - a partial class that re-declares the signals it consumes, identically, and
  carries the shared equations referencing them, combined by multiple extends with the
  class that provides those signals - works end-to-end: declarations merge, the mixin's
  equations apply to the merged signals, the simulation matches the analytic value. The
  mixin may only reference the re-declared signals it does not own; if both paths
  constrain the same merged variable (the owner's `s = 0.5 * time` and a mixin
  `der(s) = 1.0`), the build fails over-determined.
- Same-name members from two bases merge into one variable even when the declarations
  differ (start, description); which attributes win is not defined by these probes, so
  do not rely on non-identical re-declarations.
- Modify a merged element identically on every path. A `start` that differs between
  paths is taken from the first `extends`, without a warning: `a(start = 5.0)` on one
  path and the base's `start = 1.0` on the other give 5.0 or 1.0 by `extends` order. A
  differing value (`k = 5.0` against `k = 1.0`) is an error already in checkModel:
  "Duplicate elements (due to inherited elements) not identical".

A mixin defers the model's meaning to the flattening: a reader must merge two bases to
know its variables. Whether that trade is taken is the architect's decision; record it
where the project records design decisions, not here.

## Probes

Diamond (checks fine, fails at build):

    package P
      class Base
        Real a;
      equation
        a = 2.0;
      end Base;
      class Left
        extends Base;
        Real b(start = 0.0);
      equation
        der(b) = a;
      end Left;
      class Right
        extends Base;
        Real c;
      equation
        c = a + 1.0;
      end Right;
      class Diamond
        extends Left;
        extends Right;
        Real d(start = 0.0);
      equation
        der(d) = c;
      end Diamond;
    end P;

checkModel(P.Diamond) reports success, 5 equations, 4 variables; simulate(P.Diamond)
fails: "Too many equations, over-determined system".

Mixin (simulates; y(2) = 2.0000000002 against the analytic 2.0):

    package Q
      partial class Mixin
        Real s "shared signal";
        Real y;
        parameter Real y0 = 1.0;
        Real acc_s;
      equation
        der(acc_s) = s;
        y = acc_s + y0;
      end Mixin;
      class Owner
        Real s "shared signal";
        Real o;
      equation
        s = 0.5 * time;
        o = 3.0;
      end Owner;
      class Combined
        extends Owner;
        extends Mixin;
      end Combined;
    end Q;
