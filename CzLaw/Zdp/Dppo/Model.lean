import CzLaw.Zdp.Dpfo.Payroll
import CzLaw.SocialniPojistne.Zamestnanec.Model
import CzLaw.ZdravotniPojistne.Zamestnanec.Model
import CzLaw.ZdravotniPojistne.Obzp.Model

namespace CzLaw.Zdp.Dppo

/-- § 21 odst. 1: zakladni sazba bezne pravnicke osoby. -/
def corporateRate : Int := 21
/-- § 21 odst. 1: zaklad bezne pravnicke osoby se zaokrouhli na cele tisice dolu. -/
def corporateRounding : Int := 1000
/-- § 36 odst. 2 pism. b): vyplata podilu rezidentovi z ceske s.r.o. -/
def dividendRate : Int := 15

/-- § 23 odst. 2 pism. a) a § 21 odst. 1: bez uprav ucetniho zisku a bez odpoctu.
-- MODEL: [company.profit] bezne ceske s.r.o. vede ucetnictvi v Kc, cely zisk po dani smi rozdelit jedinemu spolecnikovi. -/
def corporateBase (profit : Int) : Int :=
  pos profit / corporateRounding * corporateRounding

/-- § 21 odst. 1: dan z upraveneho a zaokrouhleneho zakladu. -/
def corporateTax (profit : Int) : Int :=
  corporateBase profit * corporateRate / 100

/-- § 36 odst. 2 pism. b) a odst. 3: zaklad jedne vyplaty podilu v s.r.o. v celych Kc dolu. -/
-- MODEL: [company.interest] podil neni predstavovan cennym papirem, bez soubehu vice podilu.
def dividendBase (amount : Rat) : Int := pos amount.floor

/-- § 36 odst. 2 pism. b) a odst. 3: jedna vyplata v celych Kc, srazka zaokrouhlena dolu. -/
def dividendWithholding (payout : Int) : Int := pos payout * dividendRate / 100

def netDistribution (profit : Int) : Int :=
  let payout := pos profit - corporateTax profit
  payout - dividendWithholding payout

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
    let (cs, es) := SocialniPojistne.Zamestnanec.month monthly (SocialniPojistne.Osvc.maximumBase p - result.gross)
    let (ch, eh) := ZdravotniPojistne.Zamestnanec.month monthly
    result := ⟨result.gross + monthly, result.companySocial + cs, result.employeeSocial + es,
               result.companyHealth + ch, result.employeeHealth + eh, result.withheldAdvances + (Dpfo.payslip p monthly true {}).advance⟩
  return result

def Payroll.cost (w : Payroll) : Int := w.gross + w.companySocial + w.companyHealth

structure Payout where
  payroll : Payroll
  profitAfterWages : Int
  corporateBase : Int
  corporateTax : Int
  dividend : Int
  withholding : Int
  personalTaxAfterBonus : Int
  net : Int
  deriving Lean.ToJson

/-- Obe vetve pouziji stejny ucetni zisk pred mzdou. Zbyvajici zisk se vyplati v jedne dividende.
-- MODEL: [company.coverage] spolecnik nema dalsi zdanitelne prijmy. Zdravotni pojisteni v mesicich bez mzdy ma podle vstupu
zajistene jinak, nebo ho plati jako osoba bez zdanitelnych prijmu (`uncoveredPremium`). -/
def payout (p : Dpfo.Params) (profit : Int) (w : Payroll) (person : Dpfo.Personal) : Payout :=
  let remaining := profit - w.cost
  let company := corporateTax remaining
  let dividend := remaining - company
  let withheld := dividendWithholding dividend
  let tax := (Dpfo.compute p { employment := w.gross, personal := person, withheld := w.withheldAdvances > 0 }).annualNet
  ⟨w, remaining, corporateBase remaining, company, dividend, withheld, tax, w.gross - w.employeeSocial - w.employeeHealth - tax + dividend - withheld⟩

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
def payoutAt (p : Dpfo.Params) (profit : Int) (months : Nat) (wage : Int) (person : Dpfo.Personal) : Payout :=
  payout p profit (if wage = 0 then {} else payroll p months wage) person

/-- Cista castka spolecnika po odecteni pojistneho za mesice bez mzdy, neni-li pojisteni zajisteno jinak. -/
def netAfterCoverage (p : Dpfo.Params) (profit : Int) (months : Nat) (wage : Int) (person : Dpfo.Personal)
    (covered : Bool) : Int :=
  (payoutAt p profit months wage person).net -
    (if covered then 0 else uncoveredPremium p (if wage = 0 then 0 else months))

/-- Uplny pruchod mezd od `lo` po `hi` s danym krokem: prvni mzda s nejvyssi cistou castkou. -/
def bestWage (p : Dpfo.Params) (profit : Int) (months : Nat) (person : Dpfo.Personal) (covered : Bool)
    (lo hi step : Nat) : Nat × Int := Id.run do
  let net (w : Nat) := netAfterCoverage p profit months w person covered
  let mut best := (lo, net lo)
  for i in [1:(hi - lo) / step + 1] do
    let w := lo + i * step
    let n := net w
    if best.2 < n then best := (w, n)
  return best

/-- Pri stejne mzde kazdych dalsich 100 000 Kc rozdelitelneho zisku prinese 67 150 Kc cisteho. -/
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

attribute [law_rule] corporateBase dividendBase corporateRate corporateRounding dividendRate corporateTax dividendWithholding payroll

end CzLaw.Zdp.Dppo
