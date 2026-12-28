import CzLaw.Zdp.Dpfo.Credits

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

/-- § 13 odst. 3 a 4: vysledek rozdeleni, nebo duvod, proc rozdelit nelze. -/
private def outcome (profit : Int) (share : Rat) (months : Nat) (deceased flat : Bool := false) (personal : Personal := {})
    (expenses : Int := 0) : String :=
  match cooperate { selfEmployed := { trade := profit + expenses, mode := .actual, actualExpenses := expenses }, personal } {}
    share months deceased flat with
  | .ok _ => "rozděleno"
  | .error reason => reason

/-- § 13 odst. 3: polovina zisku nejvyse do 540 000 Kc za rok a 45 000 Kc za zapocaty mesic. -/
theorem cooperation_limits :
    [outcome 1080000 50 12, outcome 90000 50 1, outcome 100 0 12, outcome 100 50 12, outcome 1080000 50 12 (expenses := 500000)] =
      List.replicate 5 "rozděleno" ∧
    outcome 1080002 50 12 = "§ 13/3: překročen roční limit" ∧
    [outcome 90002 50 1, outcome 180002 50 2] = List.replicate 2 "§ 13/3: překročen limit za měsíce" ∧
    [outcome 100 (101 / 2) 12, outcome 100 (-1) 12] = List.replicate 2 "§ 13/3: podíl mimo rozmezí 0 až 50 %" := by
  decide +kernel

/-- § 13 odst. 4: rozdelit nelze se zemrelym, v roce s dani rovnou pausalni dani ani pri sleve na manzela. -/
theorem cooperation_excluded :
    [outcome 100 50 12 true, outcome 100 50 12 false true, outcome 100 50 12 false false { claimSpouse := true }] =
      ["§ 13/4: zemřelý poplatník", "§ 13/4: daň rovná paušální dani", "§ 13/4: uplatněna sleva na manžela"] ∧
    [outcome 100 50 0, outcome 100 50 13] = List.replicate 2 "počet započatých měsíců musí být 1 až 12" := by
  decide +kernel

/-- § 13 odst. 2 a § 7 odst. 7: tricet procent z remeslne zivnosti s pausalnimi vydaji 800 000 Kc pribude manzelovi
k jeho vlastni zivnosti. Strop vydaju se po rozdeleni neuplatni podruhe. -/
theorem cooperation_split :
    let result (owner partner : SelfEmployed) (share : Rat) :=
      let (a, b) := splitActivity owner partner share
      [(a.income, a.expenses), (b.income, b.expenses)]
    result { craft := 1000000 } { trade := 500000 } 30 = [(700000, 560000), (800000, 540000)] ∧
    result { trade := 3000000 } {} 10 = [(2700000, 1080000), (300000, 120000)] ∧
    result { bizRent := 100000, other := 200000, mode := .actual, actualExpenses := 50000 } {} 50 =
      [(150000, 25000), (150000, 25000)] := by decide +kernel

attribute [law_rule] spouseSharePercent spouseShareAnnualLimit spouseShareMonthlyLimit splitActivity cooperate

end CzLaw.Zdp.Dpfo
