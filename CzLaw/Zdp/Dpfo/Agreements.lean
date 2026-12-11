import CzLaw.Zdp.Dpfo.Payroll

namespace CzLaw.Zdp.Dpfo

/-- Obdobi, pro ktera sdeleni vyhlasilo castku rozhodnou pro ucast z dohody o provedeni prace. -/
inductive AgreementYear where
  | y2025 | y2026
  deriving Repr, DecidableEq

instance : LawPeriod AgreementYear := ⟨fun | .y2025 => 2025 | .y2026 => 2026⟩

/-- § 7a zakona c. 187/2006 Sb. a rocni sdeleni c. 476/2024 Sb. a c. 396/2025 Sb.: mesicni hranice ucasti. -/
def AgreementYear.threshold : AgreementYear → Int
  | .y2025 => 11500
  | .y2026 => 12000

/-- Sdeleni pro rok 2027 ve zdrojich neni, obdobi proto vyhlasenou castku nema. -/
def Period.agreementYear? : Period → Option AgreementYear
  | .tax2025 => some .y2025
  | .tax2026 => some .y2026
  | .tax2027 => none

/-- § 7a zakona c. 187/2006 Sb.: hranice podle sdeleni pro obdobi, pokud uz vyslo. Predpoklad ji nahrazuje. -/
def agreementThreshold? (p : Params) : Option Int :=
  match p.assumed with
  | some a => some a.agreementThreshold
  | none => p.period.agreementYear?.map (·.threshold)

/-- § 7a zakona c. 187/2006 Sb.: hranice ucasti v obdobi vypoctu. -/
-- MODEL: [agreements.unpublished] bez vyhlasene castky model dohody nepocita, prikazova radka takovy vstup odmitne. Nula je jen nahradni hodnota.
def agreementThreshold (p : Params) : Int := (agreementThreshold? p).getD 0

abbrev agreementThreshold2026 := agreementThreshold p2026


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
def AgreementMonth.insured (a : AgreementMonth) (p : Params := p2026) : Bool := agreementThreshold p ≤ a.earnings.sum

/-- § 6 odst. 4 pism. a): druh dane se posuzuje pred volbou rezidenta podle § 36 odst. 6. -/
def AgreementMonth.finalWithholding (a : AgreementMonth) (p : Params := p2026) : Bool := !a.signed && !(a.insured p)

/-- § 36 odst. 2 a 3 do konce roku 2026: srazka z uhrnu odmen v celem mesici, zaokrouhlena dolu.
§ 6 odst. 4 a 18 a § 38h odst. 2 od roku 2027: zaloha zakladni sazbou ze samostatneho zakladu,
zaokrouhlena na cele Kc nahoru. -/
-- MODEL: [agreements.rate] uhrn pod rozhodnou castkou nedosahne hranice vyssi mesicni sazby, zaloha se pocita zakladni sazbou.
def AgreementMonth.withheld (a : AgreementMonth) (p : Params := p2026) : Int :=
  if !a.finalWithholding p then 0
  else if p.period.from2027 then (percent rateBasic a.earnings.sum).ceil
  else a.earnings.sum * agreementWithholdingRate / 100

/-- § 38h a § 35d: DPP podrobena zalohove dani. -/
def AgreementMonth.slip (a : AgreementMonth) (p : Params := p2026) : Payslip :=
  if a.finalWithholding p then ⟨0, 0, 0⟩ else payslip p a.earnings.sum a.signed a.personal

/-- § 38h odst. 1: pri soubehu s beznou mzdou u tehoz platce se do mesicniho zakladu
prictou jen odmeny podlehajici zaloze. Naroky z prohlaseni se pouziji jednou. -/
def AgreementMonth.slipWithWage (a : AgreementMonth) (wage : Int) (personal : Personal) (p : Params := p2026) : Payslip :=
  let base := wage + if a.finalWithholding p then 0 else a.earnings.sum
  payslip p base a.signed personal

/-- § 36 odst. 6: jedina rocni volba pro vsechny podporovane prijmy podle § 6 odst. 4. -/
def agreementWages (months : List AgreementMonth) (includeWithholding : Bool) (p : Params := p2026) : Int :=
  ((months.filter fun a => includeWithholding || !(a.finalWithholding p)).map fun a => a.earnings.sum).sum

attribute [law_rule] agreementThreshold agreementThreshold? AgreementYear.threshold agreementThreshold2026
  agreementWithholdingRate AgreementMonth.insured
  AgreementMonth.finalWithholding AgreementMonth.withheld AgreementMonth.slip
  AgreementMonth.slipWithWage agreementWages

end CzLaw.Zdp.Dpfo
