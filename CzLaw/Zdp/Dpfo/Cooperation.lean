import CzLaw.Zdp.Dpfo.Model

namespace CzLaw.Zdp.Dpfo

/-- § 13 odst. 3 pism. a): nejvetsi podil jedineho spolupracujiciho manzela. -/
def spouseSharePercent : Int := 50
/-- § 13 odst. 3 pism. b) bod 1: nejvetsi rocni prevedeny zisk. -/
def spouseShareAnnualLimit : Int := 540000
/-- § 13 odst. 3 pism. b) bod 2: mez za zapocaty kalendarni mesic. -/
def spouseShareMonthlyLimit : Int := 45000

/-- Prirazeni stejne castky od podnikatele a ke spolupracujicimu manzelovi. -/
def splitActivity (owner partner : SelfEmployed) (income : Int) (cost : Rat) : SelfEmployed × SelfEmployed :=
  ({ owner with allocated := some (owner.income - income, (owner.allocated.map Prod.snd).getD 0 - cost) },
   { partner with allocated := some (partner.income + income, (partner.allocated.map Prod.snd).getD 0 + cost) })

theorem split_conserves (o p : SelfEmployed) (i : Int) (e : Rat) :
    let (a,b) := splitActivity o p i e
    a.income + b.income = o.income + p.income ∧ a.expenses + b.expenses = o.expenses + p.expenses := by
  cases ho : o.allocated <;> cases hp : p.allocated <;>
    simp [splitActivity, SelfEmployed.income, SelfEmployed.expenses, SelfEmployed.flatExpenses, ho, hp] <;> grind

/-- § 13 odst. 1 az 4: jediny spolupracujici manzel, shodny podil na prijmech a vydajich. -/
-- MODEL: prijmy v priznani maji cele Kc. Nevysvetleny zlomek prijmu se nezaokrouhluje.
def cooperate (owner partner : Taxpayer) (share : Rat) (months : Nat) (deceased flat : Bool) :
    Except String (SelfEmployed × SelfEmployed) := do
  if deceased then throw "§ 13/4: zemrely poplatnik"
  if flat then throw "§ 13/4: dan rovna pausalni dani"
  if spouseCredit owner.personal > 0 then throw "§ 13/4: uplatnena sleva na manzela"
  if months < 1 || months > 12 then throw "pocet zapocatych mesicu musi byt 1 az 12"
  if share < 0 || share > (spouseSharePercent : Rat) then throw "§ 13/3: podil mimo rozmezi 0 az 50 %"
  let i := percent share owner.selfEmployed.income
  let e := percent share owner.selfEmployed.expenses
  if i - e > (spouseShareAnnualLimit : Rat) then throw "§ 13/3: prekrocen rocni limit"
  if i - e > (spouseShareMonthlyLimit : Rat) * (months : Int) then throw "§ 13/3: prekrocen limit za mesice"
  if i ≠ (i.floor : Rat) then throw "pridelene prijmy musi byt vyjadritelne v celych Kc"
  return splitActivity owner.selfEmployed partner.selfEmployed i.floor e

attribute [law_rule] spouseSharePercent spouseShareAnnualLimit spouseShareMonthlyLimit cooperate

end CzLaw.Zdp.Dpfo
