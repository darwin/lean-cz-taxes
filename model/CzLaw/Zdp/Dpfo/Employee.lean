import CzLaw.Zdp.Dpfo.Properties

/-! # CzLaw.Zdp.Dpfo.Employee — rocni dan a cisty prijem zamestnance v roce 2026 -/

namespace CzLaw.Zdp.Dpfo

/-- Zamestnanec se skutecne srazenou zalohou (§ 38b), jen s prijmy ze zavisle cinnosti a danymi osobnimi udaji. -/
def employee (e : Int) (x : Personal := {}) : Taxpayer := { employment := e, personal := x, withheld := true }

/-- Scenar s vyplacenou hrubou mzdou a nulovymi dalsimi platbami. -/
def employeeCash (e : Int) (x : Personal := {}) : Int :=
  cash p2026 (employee e x) ⟨pos e, 0⟩

@[simp] theorem employee_partial10 (e : Int) (x : Personal) :
    partial10 (employee e x) = 0 := partial10_empty p2026

theorem employee_taxBase (e : Int) (x : Personal) : taxBase (employee e x) = (pos e : Rat) := by
  rw [taxBase, employee_partial10, show partial8 (employee e x) = 0 by rfl]
  simp only [partial6, partial7, partial9, employee, empty_business_income, empty_business_expenses, empty_rent_expenses,
    SelfEmployed.transitionAdjustment]
  grind

@[simp] theorem employee_after_loss (e : Int) (x : Personal) :
    baseAfterLoss (employee e x) = taxBase (employee e x) := rfl

@[simp] theorem employee_deductions (e : Int) (x : Personal) :
    deductions (employee e x) = 0 := deductions_empty _ _ rfl rfl

theorem employee_reducedBase (e : Int) (x : Personal) :
    reducedBase (employee e x) = roundDown100 (pos e) := by
  simp only [reducedBase, employee_after_loss, employee_taxBase, employee_deductions]
  rw [show (pos e : Rat) - 0 = (pos e : Rat) by grind, Rat.floor_intCast]

/-- Rocni dan po bonusu ze mzdy `e` pri slevach `credits` a danovem zvyhodneni `benefit`. -/
def employeeNet (e credits benefit : Int) : Int :=
  let after := pos (tax16 p2026 (roundDown100 e) - credits)
  let raw := benefit - min benefit after
  after - min benefit after - (if bonusIncomeThreshold p2026 ≤ e ∧ bonusMin ≤ raw then raw else 0)

/-- Rocni vypocet zamestnance zavisi jen na mzde, slevach § 35ba a zvyhodneni na deti (zjednodusena forma pro dalsi vety). -/
theorem employee_annualNet (e : Int) (x : Personal) :
    (compute p2026 (employee e x)).annualNet = employeeNet (pos e) (personalCredits x) (childBenefit x) := by
  have income : bonusIncome (employee e x) = (pos e : Rat) := by
    simp only [bonusIncome, employee, empty_business_income]; grind
  have threshold : ((bonusIncomeThreshold p2026 : Int) : Rat) ≤ (pos e : Rat) ↔ bonusIncomeThreshold p2026 ≤ pos e :=
    Rat.intCast_le_intCast
  simp only [compute, show p2026.superGross = false by rfl, cappedBonus, incomeTax,
    show solidarity p2026 (employee e x) = 0 by rfl, show (0 : Rat).ceil = 0 by decide, Int.add_zero,
    employee_reducedBase, credits35ba_personal p2026 (employee e x) rfl, income, threshold, employeeNet]
  have hp : (employee e x).personal = x := rfl
  rw [hp]
  simp only [dueTax, show (employee e x).withheld = true from rfl, assessedTax, ite_true]
  rfl

/-! ## Vliv zaokrouhleni zakladu na prirustek dane -/

private theorem wage_tax_step {e e' : Int} (h : e ≤ e') :
    let increase := tax16 p2026 (roundDown100 e') - tax16 p2026 (roundDown100 e)
    increase ≤ e' - e + 22 ∧ (e' ≤ rateThreshold p2026 → increase ≤ e' - e + 14) := by
  rcases (show e = e' ∨ e < e' by omega) with rfl | strict
  · omega
  have order := roundDown100_mono h
  have start := roundDown100_gt e
  have finish := roundDown100_le e'
  constructor
  · have := tax16_marginal p2026 order
    omega
  · intro basic
    have below := Int.le_trans finish basic
    rw [tax16_below p2026 below, tax16_below p2026 (Int.le_trans order below)]
    omega

/-! ## Zamestnanec bez deti -/

/-- Rocni dan po slevach u zamestnance bez deti. -/
theorem employee_net (e : Int) (x : Personal) (hx : x.children = []) :
    (compute p2026 (employee e x)).annualNet =
      pos (tax16 p2026 (roundDown100 (pos e)) - personalCredits x) := by
  rw [employee_annualNet, show childBenefit x = 0 by simp [childBenefit, hx, childrenBenefit]]
  simp only [employeeNet, bonusMin, pos]
  omega

/-- Penize zamestnance bez deti: hruby prijem minus saldo. -/
theorem employee_cash (e : Int) (x : Personal) (hx : x.children = []) :
    employeeCash e x = pos e - pos (tax16 p2026 (roundDown100 (pos e)) - personalCredits x) := by
  simp only [employeeCash, cash, CashFlow.afterTax, employee_net e x hx, Int.sub_zero]

private theorem employee_cash_of_nonneg (x : Personal) (hx : x.children = []) {e : Int} (h : 0 ≤ e) :
    employeeCash e x = e - pos (tax16 p2026 (roundDown100 e) - personalCredits x) := by
  rw [employee_cash e x hx, show pos e = e from Int.max_eq_left h]

/-- **Vydelat vic se zamestnanci bez deti vyplati vzdy, az na zaokrouhleni.**
Kazda koruna hrubeho prijmu navic zvysi cisty prijem, s jedinou vyjimkou: kdyz
prijem prekroci celou stovku, zaokrouhleni zakladu (§ 16 odst. 2) muze stat
nejvys 22 Kc. Plati pro jakekoli slevy § 35ba. -/
theorem employee_more_pays (x : Personal) (hx : x.children = []) {e e' : Int}
    (h0 : 0 ≤ e) (h : e ≤ e') :
    employeeCash e x - 22 ≤ employeeCash e' x := by
  rw [employee_cash_of_nonneg x hx h0, employee_cash_of_nonneg x hx (Int.le_trans h0 h)]
  have := (wage_tax_step h).1
  unfold pos
  omega

/-- Uvnitr jedne stovky zustava dan stejna a cely prirustek mzdy zvysuje tok. -/
theorem employee_cash_same_hundred (x : Personal) (hx : x.children = []) {e e' : Int}
    (h0 : 0 ≤ e) (h : e ≤ e') (hb : roundDown100 e = roundDown100 e') :
    employeeCash e' x - employeeCash e x = e' - e := by
  rw [employee_cash_of_nonneg x hx h0, employee_cash_of_nonneg x hx (Int.le_trans h0 h), hb]
  omega

/-- Na celych stovkach je cisty prijem zamestnance bez deti neklesajici. -/
theorem employee_more_pays_hundreds (x : Personal) (hx : x.children = []) {n n' : Int}
    (h0 : 0 ≤ n) (h : n ≤ n') :
    employeeCash (100 * n) x ≤ employeeCash (100 * n') x := by
  have whole (k : Int) : roundDown100 (100 * k) = 100 * k := by unfold roundDown100; omega
  rw [employee_cash_of_nonneg x hx (by omega : 0 ≤ 100 * n),
    employee_cash_of_nonneg x hx (by omega : 0 ≤ 100 * n'), whole, whole]
  have := tax16_marginal p2026 (show 100 * n ≤ 100 * n' by omega)
  unfold pos
  omega

/-! ## Zamestnanec s detmi -/

/-- Penize zamestnance s libovolnymi slevami a detmi: hruby prijem minus dan po bonusu. -/
theorem parent_cash {e : Int} (h : 0 ≤ e) (x : Personal) :
    employeeCash e x = e - employeeNet e (personalCredits x) (childBenefit x) := by
  simp only [employeeCash, cash, CashFlow.afterTax, employee_annualNet, show pos e = e from Int.max_eq_left h,
    Int.sub_zero]

/-- **Vydelat vic se az na 121 Kc vyplati kazdemu zamestnanci.** Plati pro jakekoli slevy § 35ba a jakekoli deti.
Krome zaokrouhleni zakladu tu ztratu zpusobi zanik bonusu pod 100 Kc (§ 35c odst. 3). Dokud prijem nepresahne hranici
vyssi sazby, je ztrata nejvys 113 Kc. Obe meze nastanou, viz `parent_loss_reached`. -/
theorem parent_more_pays (x : Personal) {e e' : Int} (h0 : 0 ≤ e) (h : e ≤ e') :
    employeeCash e x - 121 ≤ employeeCash e' x ∧
    (e' ≤ rateThreshold p2026 → employeeCash e x - 113 ≤ employeeCash e' x) := by
  rw [parent_cash h0, parent_cash (Int.le_trans h0 h)]
  obtain ⟨step, basicStep⟩ := wage_tax_step h
  have benefit := childBenefit_nonneg x
  simp only [employeeNet, pos, bonusMin]
  constructor
  · omega
  · intro basic
    have := basicStep basic
    omega

/-! ## Hranice kladne dane pri samotne zakladni sleve -/

/-- Zamestnanec bez deti a dalsich slev neplati dan do rocniho prijmu 205 699 Kc
(15 % z 205 600 Kc je presne zakladni sleva 30 840 Kc). -/
theorem employee_zero_tax {e : Int} (h0 : 0 ≤ e) (h : e < 205700) :
    (compute p2026 (employee e)).annualNet = 0 := by
  rw [employee_net e {} rfl, personalCredits_empty, show pos e = e from Int.max_eq_left h0]
  have upper := tax16_mono p2026 (roundDown100_mono (show e ≤ 205699 by omega))
  rw [show tax16 p2026 (roundDown100 205699) = taxpayerCredit p2026 by decide +kernel] at upper
  unfold pos
  omega

/-- Prvni kladna vypoctena dan pri samotne zakladni sleve. -/
theorem employee_first_tax : (compute p2026 (employee 205700)).annualNet = 15 := by decide +kernel

/-- Kazda mzda od 205 700 Kc vede v tomto scenari ke kladne vypoctene dani. -/
theorem employee_pays_from {e : Int} (h : 205700 ≤ e) :
    0 < (compute p2026 (employee e)).taxComputed := by
  have lower := tax16_mono p2026 (roundDown100_mono (show 205700 ≤ pos e by unfold pos; omega))
  have first : taxpayerCredit p2026 < tax16 p2026 (roundDown100 205700) := by decide +kernel
  simp only [compute, incomeTax, show solidarity p2026 (employee e) = 0 by rfl,
    show (0 : Rat).ceil = 0 by decide, Int.add_zero, employee_reducedBase]
  let after := pos (tax16 p2026 (roundDown100 (pos e)) - taxpayerCredit p2026)
  change 0 < after - min 0 after
  unfold after
  unfold pos at lower ⊢
  omega

end CzLaw.Zdp.Dpfo
