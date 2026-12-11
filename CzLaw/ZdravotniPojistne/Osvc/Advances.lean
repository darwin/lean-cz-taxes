import CzLaw.ZdravotniPojistne.Osvc.Model

namespace CzLaw.ZdravotniPojistne.Osvc

open CzLaw.Zdp.Dpfo

/-- § 8 odst. 2: posledni prehled a pocet mesicu s vykonem alespon po cast mesice. -/
structure PreviousReport where
  annualBase : Rat
  worked : Nat
  deriving Repr

/-- § 7 odst. 2 a § 8 odst. 1 az 3: povinnost platit zalohu a dolni mez v danem mesici. -/
inductive AdvanceDuty where
  | exempt | fromReport | withMinimum
  deriving DecidableEq

def advanceDuty (p : Params) (minimum starting state secondaryToJob unableToWork : Bool) : AdvanceDuty :=
  if unableToWork then .exempt else
    match p with
    | .tax2026 => if minimum then .withMinimum else .exempt
    | .tax2025 =>
      if secondaryToJob || (starting && state) then .exempt
      else if minimum || starting then .withMinimum else .fromReport

/-- § 8 odst. 1 a 2: vyse zalohy z prehledu a pripadneho minima. -/
def ordinaryAdvance (p : Params) (minimum : Bool) (report : Option PreviousReport) : Int :=
  if p == .tax2026 && !minimum then 0 else
    let mean := report.elim 0 fun r => r.annualBase / (r.worked : Nat)
    (percent ratePct (max (if minimum then minimumBase p 1 else 0) mean)).ceil

/-- § 8 odst. 5: k vyporadani se pouziji skutecne platby na tento rok. -/
def advanceBalance (annual paid : Int) : Int := annual - paid

attribute [law_rule] advanceDuty ordinaryAdvance advanceBalance

end CzLaw.ZdravotniPojistne.Osvc
