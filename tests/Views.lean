import CzViews
import CzFixes.Formulare.Zdp.Dpfo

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

namespace Credit
open CzViews.Zdp.Dpfo.ForeignCredit CzFixes.Formulare.Zdp.Dpfo

private def down : Policy := ⟨.down, false⟩
private def up : Policy := ⟨.up, false⟩

-- Dividenda na hranici cele stovky samostatneho zakladu, bez zahranicni srazky.
private def separate (p : Policy) :=
  let f := p.source ⟨999995/10, 0, 0⟩ 15
  (computeCredited p2026 {} (some f.income) [] [f]).result.annualNet

example : separate up - separate down = 15 := by decide +kernel

-- Hranice koeficientu 49,995 % v radku 324 pri nezmenenem obecnem zakladu.
private def general (p : Policy) (cap : Rat → Rat → Rat := (· * ·)) :=
  let f := p.source ⟨1999799/2, 0, 300000⟩ 30
  computeCredited p2026 { capital.other := 2000000 } none [f] [] cap

example : (general down).result.annualNet - (general up).result.annualNet = 1 := by decide +kernel
example : (general down creditCap).result.annualNet - (general up creditCap).result.annualNet = 32 := by decide +kernel
example : (general up creditCap).generalCredit - (general down creditCap).generalCredit = 3190/100 := by decide +kernel

end Credit
