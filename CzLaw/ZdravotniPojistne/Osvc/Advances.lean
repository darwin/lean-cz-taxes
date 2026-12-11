import CzLaw.ZdravotniPojistne.Osvc.Model

namespace CzLaw.ZdravotniPojistne.Osvc

open CzLaw.Zdp.Dpfo

/-- § 8 odst. 2: posledni prehled a pocet mesicu s vykonem alespon po cast mesice. -/
structure PreviousReport where
  annualBase : Rat
  worked : Nat
  deriving Repr

/-- § 8 odst. 1 az 3: povinna zaloha pro mesic s minimem, jinak nula.
Pri zahajeni bez prehledu rozhoduje samotne minimum. -/
def ordinaryAdvance (p : Params) (minimum : Bool) (report : Option PreviousReport) : Int :=
  if !minimum then 0 else
    let mean := report.elim 0 fun r => r.annualBase / (r.worked : Nat)
    (percent ratePct (max (minimumBase p 1) mean)).ceil

/-- § 8 odst. 5: k vyporadani se pouziji skutecne platby na tento rok. -/
def advanceBalance (annual paid : Int) : Int := annual - paid

attribute [law_rule] ordinaryAdvance advanceBalance

end CzLaw.ZdravotniPojistne.Osvc
