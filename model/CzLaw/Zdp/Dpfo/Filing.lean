import CzLaw.Zdp.Dpfo.IncomeTax

namespace CzLaw.Zdp.Dpfo

/-- § 38g odst. 1 ve zneni do konce roku 2026: mez hrubych rocnich zdanitelnych prijmu. -/
def filingIncomeLimit : Int := 50000

/-- § 38g odst. 2 ve zneni do konce roku 2026: mez dalsich prijmu zamestnance vedle mzdy. -/
def employeeOtherLimit : Int := 20000

/-- § 38g odst. 2 do roku 2022: ostatni prijmy zamestnance. -/
def earlierEmployeeLimit : Int := 6000

/-- § 38g odst. 1 ve zneni od ledna 2027: mez hrubych rocnich zdanitelnych prijmu. -/
def filingIncomeLimitFrom2027 : Int := 100000

/-- § 38g odst. 2 ve zneni od ledna 2027: mez dalsich prijmu zamestnance vedle mzdy. -/
def employeeOtherLimitFrom2027 : Int := 40000

/-- § 38g odst. 1: mez platna v obdobi vypoctu. -/
def Params.filingLimit (p : Params) : Int :=
  if p.period.year < 2023 then earlierIncomeLimit else if p.period.from2027 then filingIncomeLimitFrom2027 else filingIncomeLimit

/-- § 38g odst. 2: mez platna v obdobi vypoctu. -/
def Params.employeeLimit (p : Params) : Int :=
  if p.period.year < 2023 then earlierEmployeeLimit else if p.period.from2027 then employeeOtherLimitFrom2027 else employeeOtherLimit

inductive FilingReason where
  | lowIncome | employeeExemption | flatTax
  | solidarityTax | loss | grossIncome | otherIncome | concurrent | unsigned | failedFlat
  | needEmployers | needDeclarations
  deriving Repr, DecidableEq

/-- § 38g odst. 1 a 2 a od roku 2026 odst. 7: vysledek pro tuzemskeho rezidenta. Srazkove prijmy jsou
vyloucene pred pripadnou dobrovolnou volbou podle § 36 odst. 6. Prohlaseni zahrnuje i dodatecne
podle § 38k odst. 7. -/
-- MODEL: [annual.filing] bez zahranici, zvlastnich duvodu odstavcu 3 az 6 a dodaneni drivejsich osvobozeni.
-- MODEL: [annual.filing-separate] prijmy podle § 6 odst. 4 nezahrnute do priznani povinnost podat priznani nezakladaji ani od roku 2027, kdy uz nejsou zdaneny srazkou (doc/otazky.md, otazka 14).
def filingReason (t : Taxpayer) (concurrent signed : Option Bool)
    (flatTax : Option Bool := none) (p : Params := p2026) : FilingReason :=
  if flatTax == some true then .flatTax else
  if flatTax == some false && p.period.year ≥ 2026 then .failedFlat else
    if 0 < solidarity p t then .solidarityTax else
    if 0 < unusedLoss t p then .loss else
    if taxableIncome t p ≤ p.filingLimit then .lowIncome else
    if partial6 t = 0 then .grossIncome else
    if t.selfEmployed.income + otherTaxableIncome t p > p.employeeLimit then .otherIncome else
    if concurrent == some true then .concurrent else
    if signed == some false then .unsigned else
    if concurrent.isNone then .needEmployers else
    if signed.isNone then .needDeclarations else .employeeExemption

/-- § 38g odst. 1 a 2: meze pro povinnost podat priznani v letech 2020 az 2027. -/
theorem filing_limits :
    Params.all.map Params.filingLimit = [15000, 15000, 15000, 50000, 50000, 50000, 50000, 100000] ∧
    Params.all.map Params.employeeLimit = [6000, 6000, 6000, 20000, 20000, 20000, 20000, 40000] := by decide +kernel

/-- § 38g odst. 1: priznani zaklada az prijem nad mezi, nebo i mensi ztrata. -/
theorem filing_income_examples :
    [({ rent := { income := 50000 } } : Taxpayer), { rent := { income := 50001 } },
      { selfEmployed := { trade := 10000, mode := .actual, actualExpenses := 10001 } }].map
      (fun t => filingReason t none none) = [.lowIncome, .grossIncome, .loss] := by decide +kernel

/-- § 38g odst. 2: zamestnanec s podepsanym prohlasenim u vsech postupnych platcu a s dalsimi prijmy do 20 000 Kc
priznani nepodava. Soubeh platcu, nepodepsane prohlaseni nebo vyssi dalsi prijem povinnost zakladaji. -/
theorem filing_employee_examples :
    let worker (rent : Int) : Taxpayer := { employment := 600000, rent := { income := rent } }
    [20000, 20001].map (fun rent => filingReason (worker rent) (some false) (some true)) = [.employeeExemption, .otherIncome] ∧
    [(some true, some true), (some false, some false), (none, some true), (some false, none), (none, some false)].map
      (fun (concurrent, signed) => filingReason (worker 0) concurrent signed) =
      [.concurrent, .unsigned, .needEmployers, .needDeclarations, .unsigned] := by decide +kernel

/-- § 38g odst. 7: od roku 2026 podava priznani kazdy, kdo byl v pausalnim rezimu a jeho dan neni pausalni. Dan rovna
pausalni dani povinnost nezaklada. V roce 2020 zakladalo povinnost i solidarni zvyseni dane. -/
theorem filing_special_examples :
    let t : Taxpayer := { employment := 2100000 }
    [(some true, p2026), (some false, p2026), (some false, p2025), (none, p2020), (none, p2021)].map
      (fun (flat, p) => filingReason t (some false) (some true) flat p) =
      [.flatTax, .failedFlat, .employeeExemption, .solidarityTax, .employeeExemption] ∧
    [1672080, 1672081].map (fun wage => filingReason { employment := wage } (some false) (some true) none p2020) =
      [.employeeExemption, .solidarityTax] := by decide +kernel

attribute [law_rule] filingIncomeLimit employeeOtherLimit earlierEmployeeLimit filingIncomeLimitFrom2027 employeeOtherLimitFrom2027
  Params.filingLimit Params.employeeLimit filingReason

end CzLaw.Zdp.Dpfo
