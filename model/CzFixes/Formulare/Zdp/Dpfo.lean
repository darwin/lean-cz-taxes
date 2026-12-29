import CzLaw.Zdp.Dpfo.ForeignCredit

/-! Pozorovani formulare EPO. Zmeny se zapisuji pri vypoctu, jeste pred zaokrouhlenim dane. -/

namespace CzFixes.Formulare.Zdp.Dpfo

open CzLaw CzLaw.Zdp.Dpfo

structure Rule where
  id : String
  reason : String
  evidence : Nat → String := fun year =>
    if year == 2020 then "validation/formulare/dpfdp5-prilohy.json" else
    if year ≤ 2023 then "validation/formulare/dpfdp6-prilohy.json" else "validation/formulare/dpfdp7-prilohy.json"
  periods : List Nat

def businessRule : Rule := {
  id := "formular.vydaje-7"
  periods := [2020, 2021, 2022, 2023, 2024, 2025, 2026]
  reason := "EPO zaokrouhluje procentní výdaje každé činnosti na celé koruny před součtem na ř. 102." }

def rentRule : Rule := {
  id := "formular.vydaje-9"
  periods := [2020, 2021, 2022, 2023, 2024, 2025, 2026]
  reason := "EPO na ř. 202 zaokrouhluje procentní výdaje z nájmu na celé koruny." }

def ratioRule : Rule := {
  id := "formular.koeficient-zapoctu"
  periods := [2020, 2021, 2022, 2023, 2024, 2025, 2026]
  reason := "EPO zaokrouhlí na ř. 324 procentní podíl na dvě desetinná místa a na ř. 325 strop zápočtu na haléře." }

def separateRule : Rule := {
  id := "formular.zapocet-samostatny"
  periods := [2021, 2022, 2023, 2024, 2025, 2026]
  reason := "EPO v příloze č. 4 omezí zápočet na 15 % zahraničních příjmů, za roky 2021 a 2022 v celých Kč." }

def rules : List Rule := [businessRule, rentRule, ratioRule, separateRule]

structure Change where
  rule : Rule
  row : String
  exact : Rat
  adjusted : Rat
  state : Option String := none
  index : Option Nat := none

def nearest (x : Rat) : Int := (x + 1/2).floor

/-- Sazby i stropy prebira kazdy radek ze stejne definice jako cisty vypocet. -/
def businessLines (s : SelfEmployed) : List (String × SelfEmployed) := [
    ("osvc.remeslo", { craft := s.craft }), ("osvc.zivnost", { trade := s.trade }),
    ("osvc.najemObchodni", { bizRent := s.bizRent }), ("osvc.jine", { other := s.other })]

def businessChanges (s : SelfEmployed) : List Change :=
  if s.mode != .flat || s.originalFlatExpenses.isSome || s.income == 0 then [] else
  (businessLines s).filterMap fun line =>
    let x := line.2.flatExpenses
    if x.den == 1 then none else
      some { rule := businessRule, row := "102 / " ++ line.1, exact := x, adjusted := nearest x }

def rentChanges (r : Rent) : List Change :=
  let x := r.expenses
  if r.mode != .flat || r.originalFlatExpenses.isSome || x.den == 1 then []
  else [{ rule := rentRule, row := "202 / najem", exact := x, adjusted := nearest x }]

/-- Castky rozdelene spolupraci se jiz podruhe nezaokrouhluji. -/
def prepare (t : Taxpayer) : Taxpayer × List Change :=
  let s := t.selfEmployed
  let business := businessChanges s
  let rent := rentChanges t.rent
  let corrected := if business.isEmpty then s else
    { s with originalFlatExpenses := some (s.flatExpenses + (business.map fun c => c.adjusted - c.exact).sum) }
  let lease := match rent with
    | [] => t.rent
    | c :: _ => { t.rent with originalFlatExpenses := some c.adjusted }
  ({ t with selfEmployed := corrected, rent := lease }, business ++ rent)

def roundedRatio (x : Rat) : Rat := (nearest (x * 10000) : Rat) / 10000

/-- Radek 325 v halerich z podilu, ktery ukazuje radek 324. -/
def creditCap (liability share : Rat) : Rat := (nearest (liability * roundedRatio share * 100) : Rat) / 100

/-- Strop v priloze 4 vychazi primo ze zahranicniho prijmu, dan na r. 410 az ze zakladu zaokrouhleneho na cela sta dolu.
Vic nez tuto dan zapocist nelze. -/
def separateCap (year : Nat) (base : Int) (liability share : Rat) : Rat :=
  let cap := percent separateRate (share * base)
  min liability (if year ≤ 2022 then nearest cap else cap)

/-- Dan uznana k zapoctu za jeden stat. Bez zmeny zustane, omezila-li ji uz zaplacena dan nebo smlouva. -/
def creditChange (rule : Rule) (row : String) (cap : Rat → Rat → Rat) (liability base : Rat) (f : ForeignIncome)
    (state : String) (index : Nat) : Option Change := do
  let exact := simpleCredit liability base f
  let adjusted := simpleCredit liability base f cap
  guard (exact != adjusted)
  return { rule, row, exact, adjusted, state, index }

def generalChange : Rat → Rat → ForeignIncome → String → Nat → Option Change := creditChange ratioRule "326" creditCap

/-- Za rok 2021 mela priloha 4 o radek mene a uznanou dan na r. 412. -/
def separateChange (year : Nat) (base : Int) : ForeignIncome → String → Nat → Option Change :=
  creditChange separateRule (if year == 2021 then "412" else "413") (separateCap year base) (separateTax base) base

end CzFixes.Formulare.Zdp.Dpfo
