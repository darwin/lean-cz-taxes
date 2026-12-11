import CzLaw.Zdp.Dpfo.Payroll

namespace CzLaw.Zdp.Dpfo

/-- § 7a zakona c. 187/2006 Sb. a sdeleni c. 396/2025 Sb.: ucast DPP v roce 2026. -/
def agreementThreshold2026 : Int := 12000

/-- § 36 odst. 2 pism. m): zvlastni sazba z prijmu podle § 6 odst. 4. -/
def agreementWithholdingRate : Int := 15

/-- DPP za jeden kalendarni mesic u jednoho platce, vcetne pripadnych slev tohoto mesice. -/
structure AgreementMonth where
  payer : Nat
  month : Nat
  earnings : List Int
  signed : Bool
  personal : Personal := {}
  deriving Repr

/-- § 7a odst. 1 a 3 zakona c. 187/2006 Sb.: uhrn vsech DPP u tehoz zamestnavatele. -/
def AgreementMonth.insured (a : AgreementMonth) : Bool := agreementThreshold2026 ≤ a.earnings.sum

/-- § 6 odst. 4 pism. a): druh dane se posuzuje pred volbou rezidenta podle § 36 odst. 6. -/
def AgreementMonth.finalWithholding (a : AgreementMonth) : Bool := !a.signed && !a.insured

/-- § 36 odst. 2 a 3: srazka z uhrnu odmen v celem mesici, zaokrouhlena dolu. -/
def AgreementMonth.withheld (a : AgreementMonth) : Int :=
  if a.finalWithholding then a.earnings.sum * agreementWithholdingRate / 100 else 0

/-- § 38h a § 35d: DPP podrobena zalohove dani. -/
def AgreementMonth.slip (a : AgreementMonth) : Payslip :=
  if a.finalWithholding then ⟨0, 0⟩ else payslip p2026 a.earnings.sum a.signed a.personal

/-- § 38h odst. 1: pri soubehu s beznou mzdou u tehoz platce se do mesicniho zakladu
prictou jen odmeny podlehajici zaloze. Naroky z prohlaseni se pouziji jednou. -/
def AgreementMonth.slipWithWage (a : AgreementMonth) (wage : Int) (personal : Personal) : Payslip :=
  let base := wage + if a.finalWithholding then 0 else a.earnings.sum
  payslip p2026 base a.signed personal

/-- § 36 odst. 6: jedina rocni volba pro vsechny podporovane prijmy podle § 6 odst. 4. -/
def agreementWages (months : List AgreementMonth) (includeWithholding : Bool) : Int :=
  ((months.filter fun a => includeWithholding || !a.finalWithholding).map fun a => a.earnings.sum).sum

attribute [law_rule] agreementThreshold2026 agreementWithholdingRate AgreementMonth.insured
  AgreementMonth.finalWithholding AgreementMonth.withheld AgreementMonth.slip
  AgreementMonth.slipWithWage agreementWages

end CzLaw.Zdp.Dpfo
