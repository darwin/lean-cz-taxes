import CzLaw.Zdp.Dpfo.Payroll
import CzLaw.Zdp.Dppo.Periods
import CzLaw.SocialniPojistne.Zamestnanec.Model
import CzLaw.ZdravotniPojistne.Zamestnanec.Model
import CzLaw.ZdravotniPojistne.Obzp.Model

namespace CzLaw.Zdp.Dppo

/-- § 21 odst. 1: zakladni sazba bezne pravnicke osoby. -/
def corporateRate : Dpfo.Period → Int
  | .tax2020 | .tax2021 | .tax2022 | .tax2023 => 19
  | _ => 21
/-- § 20 odst. 11 a § 21 odst. 1: zaklad bezne pravnicke osoby se zaokrouhli na cele tisice dolu. -/
def corporateRounding : Int := 1000
/-- § 36 odst. 2 pism. b): vyplata podilu rezidentovi z ceske s.r.o. -/
def dividendRate : Int := 15

/-- § 23 odst. 2 pism. a) a § 21 odst. 1: po upravach a odpoctech.
-- MODEL: [company.profit] bezne ceske s.r.o. vede ucetnictvi v Kc, bez zadaneho omezeni smi rozdelit cely zisk po dani. -/
def corporateBase (profit : Int) : Int :=
  pos profit / corporateRounding * corporateRounding

/-- § 21 odst. 1: dan z upraveneho a zaokrouhleneho zakladu. -/
def corporateTax (profit : Int) (period : Dpfo.Period := .tax2026) : Int :=
  corporateBase profit * corporateRate period / 100

/-- § 36 odst. 2 pism. b) a odst. 3: zaklad jedne vyplaty podilu v s.r.o. v celych Kc dolu. -/
-- MODEL: [company.interest] podil neni predstavovan cennym papirem, bez soubehu vice podilu.
def dividendBase (amount : Rat) : Int := pos amount.floor

/-- § 36 odst. 2 pism. b) a odst. 3: jedna vyplata v celych Kc, srazka zaokrouhlena dolu. -/
def dividendWithholding (payout : Int) : Int := pos payout * dividendRate / 100

def netDistribution (profit : Int) (period : Dpfo.Period := .tax2026) : Int :=
  let payout := pos profit - corporateTax profit period
  payout - dividendWithholding payout

/-- § 21 odst. 4 ZDP. -/
def separateRate : Int := 15

structure Policy where
  adjustment : Rat := 0
  losses : List Loss := []
  separate : Int := 0
  distributable : Option Int := none
  payment : Option Int := none

structure Assessment where
  adjusted : Rat
  loss : Rat
  deduction : Rat
  base : Rat
  rounded : Int
  ordinary : Int
  separate : Int
  tax : Int

/-- § 21 odst. 1, 4 a 7, § 23 odst. 2, § 34 odst. 1 a § 38n odst. 1 ZDP.
Do vymereni vstupuje vysledek se znamenkem, pripadnou ztratu urcime az po upravach. -/
def assess (profit : Int) (policy : Policy) (period : Dpfo.Period) : Assessment :=
  let adjusted := (profit : Rat) + policy.adjustment
  let capacity := max adjusted 0
  let used := ((forward capacity policy.losses).map (·.used)).sum
  let base := capacity - used
  let ordinary := corporateTax base.floor period
  let separate := corporateBase policy.separate * separateRate / 100
  ⟨adjusted, max 0 (-adjusted), used, base, corporateBase base.floor, ordinary, separate, ordinary + separate⟩

theorem unchanged (profit : Int) (period : Dpfo.Period) : (assess profit {} period).tax = corporateTax profit period := by
  have zero : (0 : Rat).floor = 0 := rfl
  simp [assess, forward, Dpfo.applyLosses, Rat.sub_eq_add_neg, Rat.add_zero, corporateTax, corporateBase, pos]
  simp only [Rat.max_def, Rat.intCast_nonpos]
  split <;> simp [Rat.floor_intCast, zero, Int.max_def, corporateRate, corporateRounding] <;> split <;> omega

structure Payroll where
  gross : Int := 0
  companySocial : Int := 0
  employeeSocial : Int := 0
  companyHealth : Int := 0
  employeeHealth : Int := 0
  withheldAdvances : Int := 0
  deriving Lean.ToJson

/-- § 24 odst. 1 a odst. 2 pism. f): hruba mzda a vcas zaplacene pojistne zamestnavatele.
-- MODEL: [salary.cost] jediny pojisteny zamestnanec ve standardnim pracovnim pomeru, stejna mzda v zadanych celych mesicich. -/
def payroll (p : Dpfo.Params) (months : Nat) (monthly : Int) : Payroll := Id.run do
  let mut result : Payroll := {}
  for _ in [:months] do
    let (cs, es) := SocialniPojistne.Zamestnanec.month p monthly (SocialniPojistne.Osvc.maximumBase p - result.gross)
    let (ch, eh) := ZdravotniPojistne.Zamestnanec.month monthly
    result := ⟨result.gross + monthly, result.companySocial + cs, result.employeeSocial + es,
               result.companyHealth + ch, result.employeeHealth + eh, result.withheldAdvances + (Dpfo.payslip p monthly true {} (cs + ch)).advance⟩
  return result

def Payroll.cost (w : Payroll) : Int := w.gross + w.companySocial + w.companyHealth

structure Distribution where
  after : Int
  available : Int
  dividend : Int
  retained : Int

/-- Samostatne priznani implicitne nic nerozdeluje. Srovnani vyplat ma opacnou vychozi volbu. -/
def distribution (after : Int) (policy : Policy) (payAll : Bool) : Distribution :=
  let available := min (pos after) (policy.distributable.getD (pos after))
  let dividend := min available (policy.payment.getD (if payAll then available else 0))
  ⟨after, available, dividend, after - dividend⟩

structure Payout where
  payroll : Payroll
  profitAfterWages : Int
  corporateBase : Int
  corporateTax : Int
  profitAfterTax : Int
  available : Int
  retained : Int
  dividend : Int
  withholding : Int
  personalTaxAfterBonus : Int
  net : Int
  deriving Lean.ToJson

/-- Obe vetve pouziji stejny ucetni zisk pred mzdou. Podil je omezen dolozenym stropem a zvolenou vyplatou.
-- MODEL: [company.coverage] spolecnik nema dalsi zdanitelne prijmy. Zdravotni pojisteni v mesicich bez mzdy ma podle vstupu
zajistene jinak, nebo ho plati jako osoba bez zdanitelnych prijmu (`uncoveredPremium`). -/
def payout (p : Dpfo.Params) (profit : Int) (w : Payroll) (person : Dpfo.Personal) (policy : Policy := {}) : Payout :=
  let remaining := profit - w.cost
  let company := assess remaining policy p.period
  let ⟨after, available, dividend, retained⟩ := distribution (remaining - company.tax) policy true
  let withheld := dividendWithholding dividend
  let tax := (Dpfo.compute p {
    employment := w.gross
    employerPremium := if p.superGross then w.companySocial + w.companyHealth else 0
    personal := person
    withheld := w.withheldAdvances > 0 }).annualNet
  { payroll := w
    profitAfterWages := remaining
    corporateBase := company.rounded
    corporateTax := company.tax
    profitAfterTax := after
    available, retained, dividend
    withholding := withheld
    personalTaxAfterBonus := tax
    net := w.gross - w.employeeSocial - w.employeeHealth - tax + dividend - withheld }

/-- Nejvyssi shodna cela mesicni mzda, jejiz uplny naklad se vejde do rozpoctu. -/
def affordableWage (p : Dpfo.Params) (months budget : Nat) : Nat :=
  let rec search (lo hi : Nat) : Nat :=
    if h : lo < hi then
      let mid := (lo + hi + 1) / 2
      if (payroll p months mid).cost ≤ (budget : Int) then search mid hi else search lo (mid - 1)
    else lo
    termination_by hi - lo
    decreasing_by all_goals omega
  search 0 (budget / months)

/-- § 3b zakona c. 592/1992 Sb.: pojistne osoby bez zdanitelnych prijmu za mesice roku bez mzdy.
-- MODEL: [company.obzp] bez jineho pokryti je spolecnik v mesicich bez mzdy rezidentem bez zamestnani, bez samostatne cinnosti a bez platby statu. -/
def uncoveredPremium (p : Dpfo.Params) (paidMonths : Nat) : Int :=
  ((List.range 12).length - paidMonths : Nat) * ZdravotniPojistne.Obzp.monthlyPremium p true false false false

/-- Mzdova vetev pri dane mesicni mzde, nulova mzda je sama dividenda. -/
def payoutAt (p : Dpfo.Params) (profit : Int) (months : Nat) (wage : Int) (person : Dpfo.Personal) (policy : Policy := {}) : Payout :=
  payout p profit (if wage = 0 then {} else payroll p months wage) person policy

/-- Cista castka spolecnika po odecteni pojistneho za mesice bez mzdy, neni-li pojisteni zajisteno jinak. -/
def netAfterCoverage (p : Dpfo.Params) (profit : Int) (months : Nat) (wage : Int) (person : Dpfo.Personal)
    (covered : Bool) (policy : Policy := {}) : Int :=
  (payoutAt p profit months wage person policy).net -
    (if covered then 0 else uncoveredPremium p (if wage = 0 then 0 else months))

/-- Uplny pruchod mezd od `lo` po `hi` s danym krokem: prvni mzda s nejvyssi cistou castkou. -/
def bestWage (p : Dpfo.Params) (profit : Int) (months : Nat) (person : Dpfo.Personal) (covered : Bool)
    (lo hi step : Nat) (policy : Policy := {}) : Nat × Int := Id.run do
  let net (w : Nat) := netAfterCoverage p profit months w person covered policy
  let mut best := (lo, net lo)
  for i in [1:(hi - lo) / step + 1] do
    let w := lo + i * step
    let n := net w
    if best.2 < n then best := (w, n)
  return best

/-- § 21 odst. 1 a 7: sazba k prvnimu dni obdobi. -/
theorem distribution_2023 :
    corporateTax 1000000 .tax2023 = 190000 ∧ netDistribution 1000000 .tax2023 = 688500 := by decide +kernel

/-- Od roku 2024 pri stejne mzde kazdych dalsich 100 000 Kc rozdelitelneho zisku prinese 67 150 Kc cisteho. -/
theorem distribution_period {profit : Int} (h : 0 ≤ profit) :
    netDistribution (profit + 100000) = netDistribution profit + 67150 := by
  simp only [netDistribution, corporateTax, corporateBase, dividendWithholding, corporateRate, corporateRounding, dividendRate, pos]
  omega

/-- Pri zisku milion Kc a mzde 50 000 Kc po 12 mesicu plyne z ciste dividendy o 67 804 Kc vice. -/
theorem owner_salary_dividend_2026 :
    (payout Dpfo.p2026 1000000 {} {}).net =
      (payout Dpfo.p2026 1000000 (payroll Dpfo.p2026 12 50000) {}).net + 67804 := by decide +kernel

/-- Prekroceni hranice tisicikoruny o korunu zvedne dan o 210 Kc. -/
theorem corporate_boundary :
    corporateBase 999999 = 999000 ∧ corporateTax 999999 = 209790 ∧ netDistribution 999999 = 671678 ∧
    corporateBase 1000000 = 1000000 ∧ corporateTax 1000000 = 210000 ∧ netDistribution 1000000 = 671500 := by
  decide +kernel

attribute [law_rule] assess uncoveredPremium separateRate corporateBase dividendBase corporateRate corporateRounding dividendRate corporateTax dividendWithholding payroll

end CzLaw.Zdp.Dppo
