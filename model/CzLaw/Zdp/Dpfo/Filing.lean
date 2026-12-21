import CzLaw.Zdp.Dpfo.Model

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

attribute [law_rule] filingIncomeLimit employeeOtherLimit earlierEmployeeLimit filingIncomeLimitFrom2027 employeeOtherLimitFrom2027
  Params.filingLimit Params.employeeLimit filingReason

end CzLaw.Zdp.Dpfo
