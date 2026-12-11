import CzLaw.Zdp.Dpfo.Model

namespace CzLaw.Zdp.Dpfo

/-- § 38g odst. 1: mez hrubych rocnich zdanitelnych prijmu. -/
def filingIncomeLimit : Int := 50000

/-- § 38g odst. 2: mez dalsich prijmu zamestnance vedle mzdy. -/
def employeeOtherLimit : Int := 20000

inductive FilingReason where
  | lowIncome | employeeExemption | flatTax
  | loss | grossIncome | otherIncome | concurrent | unsigned | failedFlat
  | needEmployers | needDeclarations
  deriving Repr, DecidableEq

/-- § 38g odst. 1 a 2 a od roku 2026 odst. 7: vysledek pro tuzemskeho rezidenta. Srazkove prijmy jsou
vyloucene pred pripadnou dobrovolnou volbou podle § 36 odst. 6. -/
-- MODEL: [annual.filing] bez zahranici, zvlastnich duvodu odstavcu 3 az 6 a dodaneni drivejsich osvobozeni.
def filingReason (t : Taxpayer) (concurrent signed : Option Bool)
    (flatTax : Option Bool := none) (p : Params := p2026) : FilingReason :=
  if flatTax == some true then .flatTax else
  if flatTax == some false && p.period == .tax2026 then .failedFlat else
    if 0 < unusedLoss t then .loss else
    if taxableIncome t ≤ filingIncomeLimit then .lowIncome else
    if partial6 t = 0 then .grossIncome else
    if t.selfEmployed.income + otherTaxableIncome t > employeeOtherLimit then .otherIncome else
    if concurrent == some true then .concurrent else
    if signed == some false then .unsigned else
    if concurrent.isNone then .needEmployers else
    if signed.isNone then .needDeclarations else .employeeExemption

attribute [law_rule] filingIncomeLimit employeeOtherLimit filingReason

end CzLaw.Zdp.Dpfo
