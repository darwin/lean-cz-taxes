import CzLaw.SocialniPojistne.Zamestnanec.Activities
import CzLaw.SocialniPojistne.Zamestnanec.Discounts

/-!
# CzLaw.SocialniPojistne.Zamestnanec.Remittance — mesicni odvod zamestnavatele (§ 5a, § 7, § 8 a § 9 zakona c. 589/1992 Sb.)

Zamestnavatel odvadi jednou platbou sve pojistne z uhrnu zakladu u kazde sazby a pojistne srazene zamestnancum,
snizene o slevy. Rozpis po druzich pojisteni z teto castky vychazi a nijak ji nemeni.
-/

namespace CzLaw.SocialniPojistne.Zamestnanec

open Zdp.Dpfo (Params Period p2026)

/-- § 7 odst. 1: nemocenske pojisteni v sazbe zamestnance od roku 2024. -/
def employeeSicknessRate : Rat := 0.6
/-- § 7 odst. 1: duchodove pojisteni v sazbe zamestnance. -/
def employeePensionRate : Rat := 6.5

/-- § 7 odst. 1: do konce roku 2023 plati zamestnanec jen duchodove pojisteni. -/
def employeeSicknessShare (p : Period) : Rat := employeeRate p - employeePensionRate

/-- Podklady jednoho zamestnance pro odvod za mesic. Pojistne je pred slevou. -/
structure RemittedWage where
  bases : Bases
  employee : Int
  employeeDiscount : Int := 0
  employerDiscountBase : Int := 0

structure Remittance where
  bases : Bases
  /-- Pojistne zamestnavatele a uhrn za zamestnance pred slevami. -/
  employer : Int
  employees : Int
  employerDiscount : Int
  employeeDiscount : Int

def Remittance.beforeDiscounts (r : Remittance) : Int := r.employer + r.employees
def Remittance.companyPart (r : Remittance) : Int := r.employer - r.employerDiscount
def Remittance.employeePart (r : Remittance) : Int := r.employees - r.employeeDiscount
def Remittance.amount (r : Remittance) : Int := r.companyPart + r.employeePart

/-- § 5a odst. 1, § 7 odst. 3, § 7c odst. 1, § 7e odst. 2 a § 8 odst. 1: pojistne i sleva zamestnavatele
z uhrnu za vsechny zamestnance, pojistne a slevy zamestnancu jako soucet jednotlivych castek.
-- MODEL: [remittance.payroll-office] jedna mzdova uctarna (§ 10) a vsichni zamestnanci, za ktere se odvadi.
-- MODEL: [remittance.waiver] prominuti pojistneho zamestnavatele za cerven az srpen 2020 podle zakona c. 300/2020 Sb.
-- nepocitame. -/
def remittance (p : Params) (rows : List RemittedWage) : Remittance :=
  let bases := rows.map (·.bases)
  ⟨⟨(bases.map (pos ·.ordinary)).sum, (bases.map (pos ·.rescue)).sum, (bases.map (pos ·.hazardous)).sum⟩,
   employerPremium p.year bases, (rows.map (·.employee)).sum, employerDiscount (rows.map (·.employerDiscountBase)), (rows.map (·.employeeDiscount)).sum⟩

/-- Rozpis pojistneho pred slevami. Zlomky koruny vyrovna zaokrouhleni. -/
structure Shares where
  sickness : Rat
  pension : Rat
  employment : Rat
  rounding : Rat

/-- § 7 odst. 1 pism. a) az c) a sazba zamestnance: soucasti sazeb z uhrnu zakladu. Zvysena sazba meni jen duchodove pojisteni.
-- MODEL: [remittance.shares] zakon zaokrouhluje jen pojistne, ne jeho soucasti. Rozdil proto uvadime zvlast. -/
def Remittance.shares (p : Params) (r : Remittance) : Shares :=
  let b := r.bases
  let base := b.ordinary + b.rescue + b.hazardous
  let sickness := percent (employerSicknessRate + employeeSicknessShare p.period) base
  let pension := percent employerPensionRate b.ordinary + percent (raisedPension p.year .rescue) b.rescue +
    percent (raisedPension p.year .hazardous) b.hazardous + percent employeePensionRate base
  let employment := percent employmentPolicyRate base
  ⟨sickness, pension, employment, r.beforeDiscounts - (sickness + pension + employment)⟩

attribute [law_rule] employeeSicknessRate employeePensionRate
  employeeSicknessShare remittance Remittance.shares

/-! ## Vlastnosti -/

/-- Soucasti daji presne sazbu 24,8 %. -/
theorem employer_rate_split : employerSicknessRate + employerPensionRate + employmentPolicyRate = employerRate := by
  decide +kernel

/-- Nemocenske pojisteni zamestnance je 0,6 % od roku 2024, predtim zadne. -/
theorem employee_sickness_share (p : Period) :
    employeeSicknessShare p = if p.year ≤ 2023 then 0 else employeeSicknessRate := by
  cases p <;> decide +kernel

/-- Rozpis vcetne zaokrouhleni se rovna pojistnemu pred slevami, odvod tedy nezvysi. -/
theorem shares_total (p : Params) (r : Remittance) :
    let s := r.shares p
    s.sickness + s.pension + s.employment + s.rounding = r.beforeDiscounts := by
  simp only [Remittance.shares]
  grind

private theorem employees_cover (rate : Rat) (rows : List RemittedWage)
    (h : ∀ r ∈ rows, percent rate (r.bases.total : Int) ≤ (r.employee : Rat)) :
    percent rate ((rows.map (·.bases.total)).sum : Int) ≤ ((rows.map (·.employee)).sum : Int) := by
  induction rows with
  | nil => simp [percent]; decide +kernel
  | cons r rs ih =>
    have first := h r (by simp)
    have rest := ih fun x hx => h x (by simp [hx])
    simp only [List.map_cons, List.sum_cons, Rat.intCast_add]
    unfold percent at *
    grind

private theorem total_sum (rows : List RemittedWage) : (rows.map (·.bases.total)).sum =
    (rows.map (pos ·.bases.ordinary)).sum + (rows.map (pos ·.bases.rescue)).sum + (rows.map (pos ·.bases.hazardous)).sum := by
  induction rows with
  | nil => rfl
  | cons r rs ih =>
    simp only [List.map_cons, List.sum_cons]
    rw [ih, Bases.total]
    omega

/-- Jsou-li castky zamestnancu zaokrouhlene nahoru, je zaokrouhleni v rozpisu nezaporne. Soucasti tak odvod nikdy neprevysi. -/
theorem rounding_nonneg (p : Params) (rows : List RemittedWage)
    (h : ∀ r ∈ rows, percent (employeeRate p.period) (r.bases.total : Int) ≤ (r.employee : Rat)) :
    0 ≤ ((remittance p rows).shares p).rounding := by
  have workers := employees_cover _ rows h
  rw [total_sum] at workers
  have rescue := Rat.le_ceil (x := percent (raisedRate p.year .rescue) (rows.map (pos ·.bases.rescue)).sum)
  have hazardous := Rat.le_ceil (x := percent (raisedRate p.year .hazardous) (rows.map (pos ·.bases.hazardous)).sum)
  have firm := Rat.le_ceil (x := percent employerRate (rows.map (pos ·.bases.ordinary)).sum)
  rw [← raised_rate_split] at rescue hazardous
  rw [← employer_rate_split] at firm
  simp only [Remittance.shares, remittance, Remittance.beforeDiscounts, employeeSicknessShare, employerPremium, employerMonth,
    List.map_map, Function.comp_def, Rat.intCast_add, ← raised_rate_split, ← employer_rate_split] at *
  generalize ((rows.map (pos ·.bases.ordinary)).sum : Int) = ordinary at *
  generalize ((rows.map (pos ·.bases.rescue)).sum : Int) = special at *
  generalize ((rows.map (pos ·.bases.hazardous)).sum : Int) = risky at *
  unfold percent at *
  grind

private theorem ceil_add_le (a b : Rat) : (a + b).ceil ≤ a.ceil + b.ceil := by
  rw [Rat.ceil_le_iff]
  have ha := Rat.le_ceil (x := a)
  have hb := Rat.le_ceil (x := b)
  rw [Rat.intCast_add]
  grind

/-- Pojistne ze spolecneho uhrnu nikdy neprevysi soucet castek zaokrouhlenych za kazdou skupinu zvlast. -/
theorem joint_premium_le (a b : List Int) : employerMonth (a ++ b) ≤ employerMonth a + employerMonth b := by
  unfold employerMonth
  have split : percent employerRate ((a ++ b).map pos).sum =
      percent employerRate (a.map pos).sum + percent employerRate (b.map pos).sum := by
    rw [List.map_append, List.sum_append]
    unfold percent
    push_cast
    grind
  rw [split]
  exact ceil_add_le _ _

/-- Dve mzdy 40 001 a 36 001 Kc: z uhrnu 18 849 Kc, oddelene 9 921 a 8 929 Kc. -/
theorem joint_premium_example :
    employerMonth [40001, 36001] = 18849 ∧ employerMonth [40001] + employerMonth [36001] = 18850 := by decide +kernel

/-- § 7 odst. 1: rozpis pojistneho podle sazeb v roce 2026. Zaporny zaklad z opravy uhrn ostatnich zamestnancu nesnizi. -/
theorem shares_example :
    let r := remittance p2026 [⟨⟨40000, 30000, 20000⟩, 6390, 0, 0⟩, ⟨⟨-500, -500, -500⟩, 0, 0, 0⟩]
    let s := r.shares p2026
    r.bases = ⟨40000, 30000, 20000⟩ ∧ r.beforeDiscounts = 30810 ∧
    (s.sickness, s.pension, s.employment, s.rounding) = (2430, 27300, 1080, 0) := by decide +kernel

end CzLaw.SocialniPojistne.Zamestnanec
