import CzLaw.Zdp.Dpfo.Model

namespace CzLaw.Zdp.Dpfo

/-- § 13 odst. 3 pism. a): nejvetsi podil jedineho spolupracujiciho manzela. -/
def spouseSharePercent : Int := 50
/-- § 13 odst. 3 pism. b) bod 1: nejvetsi rocni prevedeny zisk. -/
def spouseShareAnnualLimit : Int := 540000
/-- § 13 odst. 3 pism. b) bod 2: mez za zapocaty kalendarni mesic. -/
def spouseShareMonthlyLimit : Int := 45000

/-- § 13 odst. 2 a 3: stejny podil v kazdem druhu prijmu i ve vydajich. Procentni vydaje
vychazeji z vlastni cinnosti pred rozdelenim, aby se stropy po prevodu neuplatnily podruhe. -/
def splitActivity (owner partner : SelfEmployed) (share : Rat) : SelfEmployed × SelfEmployed :=
  let move (s : SelfEmployed) (op : Rat → Rat → Rat) : SelfEmployed := {
    s with craft := op s.craft (percent share owner.craft), trade := op s.trade (percent share owner.trade)
           bizRent := op s.bizRent (percent share owner.bizRent), other := op s.other (percent share owner.other)
           originalFlatExpenses := some s.flatExpenses
           sharedExpenses := op s.sharedExpenses (percent share owner.expenses) }
  (move owner (· - ·), move partner (· + ·))

theorem split_conserves (o p : SelfEmployed) (share : Rat) :
    let (a,b) := splitActivity o p share
    a.income + b.income = o.income + p.income ∧ a.expenses + b.expenses = o.expenses + p.expenses := by
  simp only [splitActivity, SelfEmployed.income, SelfEmployed.expenses, SelfEmployed.flatExpenses,
    Option.getD_some]
  grind

/-- § 13 odst. 1 az 4: jediny spolupracujici manzel, shodny podil na prijmech a vydajich. -/
def cooperate (owner partner : Taxpayer) (share : Rat) (months : Nat) (deceased flat : Bool) :
    Except String (SelfEmployed × SelfEmployed) := do
  if deceased then throw "§ 13/4: zemřelý poplatník"
  if flat then throw "§ 13/4: daň rovná paušální dani"
  if spouseCredit owner.personal > 0 then throw "§ 13/4: uplatněna sleva na manžela"
  if months < 1 || months > 12 then throw "počet započatých měsíců musí být 1 až 12"
  if share < 0 || share > (spouseSharePercent : Rat) then throw "§ 13/3: podíl mimo rozmezí 0 až 50 %"
  let i := percent share owner.selfEmployed.income
  let e := percent share owner.selfEmployed.expenses
  if i - e > (spouseShareAnnualLimit : Rat) then throw "§ 13/3: překročen roční limit"
  if i - e > (spouseShareMonthlyLimit : Rat) * (months : Int) then throw "§ 13/3: překročen limit za měsíce"
  return splitActivity owner.selfEmployed partner.selfEmployed share

attribute [law_rule] spouseSharePercent spouseShareAnnualLimit spouseShareMonthlyLimit splitActivity cooperate

end CzLaw.Zdp.Dpfo
