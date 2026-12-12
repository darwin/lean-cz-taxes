import CzLaw.Zdp.Dpfo.Advances
import CzLaw.Zdp.Dpfo.ForeignCredit

/-! Pozorovani formulare EPO. Zmeny se zapisuji pri vypoctu, jeste pred zaokrouhlenim dane. -/

namespace Formulare.Zdp.Dpfo

open CzLaw.Zdp.Dpfo

structure Rule where
  id : String
  reason : String
  evidence : String := "examples/formulare/dpfdp7-prilohy.json"
  periods : List Nat := [2025]

def businessRule : Rule := {
  id := "formular.vydaje-7"
  reason := "EPO zaokrouhluje procentní výdaje každé činnosti na celé koruny před součtem na ř. 102." }

def rentRule : Rule := {
  id := "formular.vydaje-9"
  reason := "EPO na ř. 202 zaokrouhluje procentní výdaje z nájmu na celé koruny." }

def ratioRule : Rule := {
  id := "formular.koeficient-zapoctu"
  reason := "EPO počítá na ř. 324 procentní podíl na dvě desetinná místa před určením stropu zápočtu." }

def advanceRule : Rule := {
  id := "formular.zalohy-po-zapoctu"
  reason := "Stránka Zálohy v EPO vychází z daně po zápočtu zahraniční daně a slevách." }

def rules : List Rule := [businessRule, rentRule, ratioRule, advanceRule]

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

def ratioChange (base : Rat) (f : ForeignIncome) (state : String) (index : Nat) : Option Change := do
  guard (0 < base)
  let x := (f.income : Rat) / base
  let y := roundedRatio x
  guard (x != y)
  return { rule := ratioRule, row := "324 (%)", exact := x * 100, adjusted := y * 100, state, index }

/-- Vstup nerozlisuje puvod jednotlivych zahranicnich prijmu. Pri vylouceni § 10
nelze rozhodnout, ktere z nich by zustaly v zakladu pro zalohy. -/
def advanceLimitation (t : Taxpayer) (foreignIncome : Int) (separate : Bool) : Option String :=
  if separate || otherTaxableIncome { other := t.other } > 0 then
    some "Zálohy zůstávají před zápočtem. Pro souběh s § 10 nebo samostatným základem chybí doklad EPO."
  else if foreignIncome > partial8 t then
    some "Zálohy zůstávají před zápočtem. Doložené běhy EPO pokrývají jen zahraniční příjmy z kapitálu."
  else none

/-- Dolozeny je zapocet v obecnem zakladu bez dalsich uprav posledni zname dane. -/
def advanceChange (p : Params) (t : Taxpayer) (tax : Result) : Option Change :=
  let exact := lastKnownLiability p t
  if exact == tax.taxComputed then none else
    some { rule := advanceRule, row := "zalohy § 38a: posledni znama povinnost",
           exact, adjusted := tax.taxComputed }

end Formulare.Zdp.Dpfo
