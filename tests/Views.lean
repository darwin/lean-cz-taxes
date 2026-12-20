import CzViews

open CzViews CzViews.Zdp.Dpfo.Derivatives
open CzLaw.Zdp.Dpfo

private def spec := Grouping.joint.spec
#guard (validate [spec, spec] (fun _ => true)).toOption.isNone
#guard (validate [{ spec with sources := [] }] (fun _ => true)).toOption.isNone
#guard (validate [spec] (fun _ => false)).toOption.isNone
#guard check 2026 none = .missing "volbaVykladu.seskupeni"
#guard check 2026 (some .joint) = .available
#guard check 2028 (some .separate) ≠ .available
#guard find? "derivatives.grouping.unknown" = none

private def sample : Facts :=
  ⟨2026, ⟨"a", "X", ⟨120000, 20000⟩⟩, ⟨"b", "Y", ⟨60000, 100000⟩⟩, by decide, false⟩

example : partial10 (applyTo {} sample .joint) = 60000 := by decide +kernel
example : partial10 (applyTo {} sample .separate) = 100000 := by decide +kernel
example : otherTaxableIncome (applyTo {} sample .separate) = 180000 := by decide +kernel
