import CzLaw.Zdp.Dpfo.Model

/-!
# CzLaw.Zdp.Dpfo.ForeignCredit — prosty zapocet dane zaplacene v zahranici (§ 38f)

Zapocet se pocita zvlast za kazdy stat a zvlast v obecnem a v samostatnem zakladu dane. Smluvni sazbu
statu zdroje potvrzuje vstup, text smluv model nenese.
-/

namespace CzLaw.Zdp.Dpfo

/-- § 38f odst. 3, 5 a 8: prijmy ze zdroju v jednom state po souvisejicich vydajich, dan tam zaplacena
a nejvyssi sazba, kterou smlouva statu zdroje dovoluje. -/
structure ForeignIncome where
  income : Int
  taxPaid : Int
  treatyRatePct : Rat
  deriving Repr

/-- § 38f odst. 3: zapocitatelna je jen dan, ktere prijem podleha v zahranici v souladu se smlouvou. -/
def ForeignIncome.eligibleTax (f : ForeignIncome) : Rat :=
  min (f.taxPaid : Rat) (percent f.treatyRatePct (f.income : Rat))

/-- § 38f odst. 2: prosty zapocet za jeden stat. Strop je soucin danove povinnosti a podilu prijmu ze zdroju
v zahranici na zakladu dane. -/
def simpleCredit (liability : Int) (base : Rat) (f : ForeignIncome) (ratio : Rat → Rat := id) : Rat :=
  if base ≤ 0 then 0 else min f.eligibleTax ((liability : Rat) * ratio ((f.income : Rat) / base))

/-- § 38f odst. 2 a 8: zapocet se provede samostatne za kazdy stat a nejvyse do vzniklé danove povinnosti. -/
def foreignCredit (liability : Int) (base : Rat) (sources : List ForeignIncome) (ratio : Rat → Rat := id) : Rat :=
  match sources with
  | [] => 0
  | fs => min (liability : Rat) (fs.map fun f => simpleCredit liability base f ratio).sum

/-- Rocni vypocet se zapoctem a jeho casti: zapocet v obecnem a v samostatnem zakladu a dan zaplacena
v zahranici, kterou zapocist nelze. -/
structure CreditedResult where
  result : Result
  generalCredit : Rat
  separateCredit : Rat
  unclaimed : Rat
  deriving Repr

/-- § 16ab, § 35ba, § 35c, § 38b a § 38f: rocni vypocet se zapoctem dane zaplacene v zahranici. Zapocet snizuje
dan podle § 16 pred slevami a dan podle § 16a pred odectem nevycerpaneho bonusu. -/
-- MODEL: [foreign-credit.base] danovou povinnosti pro strop je dan podle § 16 pred slevami, v samostatnem zakladu dan
-- podle § 16a. Cisty model pocita podil presne. Vychozi vystup zaokrouhli procentni podil v obecnem zakladu
-- na dve desetinna mista podle EPO za roky 2025 a 2026. Dan po zapoctu zaokrouhli oba na cele koruny nahoru
-- (§ 146 odst. 1 danoveho radu).
-- MODEL: [foreign-credit.scope] prijem po souvisejicich vydajich, zaplacenou dan a smluvni sazbu prebirame ze vstupu.
-- Metodu vynetí, staty bez smlouvy, zahranicni prijmy ze zamestnani (§ 38f odst. 4) a pozdejsi uplatneni
-- nezapoctene dane jako vydaje nepocitame.
def computeCredited (p : Params) (t : Taxpayer) (separateIncome : Option Int)
    (general separate : List ForeignIncome) (generalRatio : Rat → Rat := id) : CreditedResult :=
  let rb := reducedBase t p
  let d16 := tax16 p rb
  let generalCredit := foreignCredit d16 (taxBase t) general generalRatio
  let c := credits35ba t.personal
  let after := pos (((d16 : Rat) - generalCredit).ceil - c)
  let cb := childBenefit t.personal
  let cc := min cb after
  let raw := cb - cc
  let bonus := if bonusIncomeThreshold p ≤ bonusIncome t ∧ bonusMin ≤ raw then raw else 0
  let separateCredit := match separateIncome with
    | none => 0
    | some amount => foreignCredit (separateTax amount) (amount : Rat) separate
  let (calculated, bonus) := match separateIncome with
    | none => (after - cc, bonus)
    | some amount => offsetSeparate (after - cc) bonus (((separateTax amount : Rat) - separateCredit).ceil)
  let income := match separateIncome with | none => taxableIncome t | some amount => taxableIncome t + amount
  let due := assessedTax t.withheld income calculated
  { result := {
      partial6 := partial6 t, partial7 := partial7 t, partial8 := partial8 t, partial9 := partial9 t,
      partial10 := partial10 t, unusedLoss := unusedLoss t, taxBase := taxBase t, deductions := deductions t p,
      reducedBase := rb, tax16 := d16, credits35ba := c, taxAfterCredits := after,
      childBenefit := cb, childCredit := cc, annualBonus := bonus, taxComputed := calculated, taxDue := due,
      annualNet := due - bonus }
    generalCredit, separateCredit
    unclaimed := (((general ++ separate).map (·.taxPaid)).sum : Rat) - generalCredit - separateCredit }

/-- Bez zahranicnich prijmu dava vypocet se zapoctem stejny vysledek jako bezny rocni vypocet. -/
theorem computeCredited_nil (p : Params) [p.Enacted] (t : Taxpayer) (s : Option Int) :
    (computeCredited p t s [] []).result = compute p t s := by
  have whole : ∀ x : Int, ((x : Rat) - 0).ceil = x := by
    intro x
    have h : (x : Rat) - 0 = (x : Rat) := by grind
    rw [h]
    exact Rat.ceil_intCast x
  cases s <;> simp [computeCredited, compute, foreignCredit, whole]

/-- § 38f odst. 2: dividenda 100 000 Kc v samostatnem zakladu se srazenou dani 15 000 Kc ma ceskou dan po
zapoctu nulovou. Ze srazenych 30 000 Kc se pri smluvni sazbe 15 % zapocte 15 000 Kc a zbytek zustane. -/
theorem separate_credit_example :
    let a := computeCredited p2026 {} (some 100000) [] [⟨100000, 15000, 15⟩]
    let b := computeCredited p2026 {} (some 100000) [] [⟨100000, 30000, 15⟩]
    (a.separateCredit, a.result.taxComputed, a.unclaimed) = (15000, 0, 0) ∧
    (b.separateCredit, b.result.taxComputed, b.unclaimed) = (15000, 0, 15000) := by decide +kernel

/-- § 38f odst. 2: v obecnem zakladu urci strop podil zahranicniho prijmu na zakladu dane. Mzda 600 000 Kc
a zahranicni dividenda 100 000 Kc davaji dan 105 000 Kc, na dividendu z ni pripada 15 000 Kc. -/
theorem general_credit_example :
    let t : Taxpayer := { employment := 600000, capital := { other := 100000 } }
    let r := computeCredited p2026 t none [⟨100000, 20000, 25⟩] []
    (r.result.tax16, r.generalCredit, r.unclaimed, r.result.taxAfterCredits) = (105000, 15000, 5000, 59160) := by
  decide +kernel

attribute [law_rule] ForeignIncome ForeignIncome.eligibleTax simpleCredit foreignCredit computeCredited

end CzLaw.Zdp.Dpfo
