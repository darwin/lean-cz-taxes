import CzLaw.Zdp.Dpfo.Model

/-!
# CzLaw.Zdp.Dpfo.Theorems — obecne vlastnosti modelu

Obecne vety uvadeji sve predpoklady u kazdeho tvrzeni. Konkretni vypocet pri mzde
205 700 Kc doplnuje dukaz hranice kladne dane. Skoky a dalsi pocetni regrese
jsou v `CzLaw.Zdp.Dpfo.Cliffs`.
-/

namespace CzLaw.Zdp.Dpfo

/-! ## § 16 — sazba -/

/-- Dan § 16 je neklesajici v zakladu dane. -/
@[law_rule] theorem tax16_mono (p : Params) {b b' : Int} (h : b ≤ b') :
    tax16 p b ≤ tax16 p b' := by
  simp only [tax16, tax16Halere, DanovyRad.Rounding.roundUpFromHalere, rateBasic, rateHigh, pos]
  split <;> omega

/-- § 16: prirustek dane je nejvyse 23 % prirustku zakladu zaokrouhlenych nahoru. -/
theorem tax16_marginal (p : Params) {b b' : Int} (h : b ≤ b') :
    tax16 p b' - tax16 p b ≤ (23 * (b' - b) + 99) / 100 := by
  simp only [tax16, tax16Halere, DanovyRad.Rounding.roundUpFromHalere, rateBasic, rateHigh, pos]
  split <;> omega

/-- Do hranice vyssi sazby je dan presne 15 % (zaokrouhleno nahoru). -/
theorem tax16_below (p : Params) {b : Int} (h : b ≤ rateThreshold p) :
    tax16 p b = (15 * b + 99) / 100 := by
  simp only [tax16, tax16Halere, DanovyRad.Rounding.roundUpFromHalere, rateBasic, rateHigh, pos]
  split <;> omega

/-- Na zakladu zaokrouhlenem na stovky (§ 16 odst. 2) vychazi 15 % vzdy presne,
zaokrouhleni nahoru se uplatni az v 23% pasmu. -/
theorem tax16_exact_hundreds (p : Params) (n : Int) (h : 100 * n ≤ rateThreshold p) :
    tax16 p (100 * n) = 15 * n := by
  rw [tax16_below p h]; omega

/-! ## Zaklad dane -/

/-- § 5 odst. 3: ztrata z ostatnich cinnosti nesnizi dilci zaklad § 6. -/
theorem employment_protected (t : Taxpayer) (p : Params := p2026) : (partial6 t : Rat) ≤ taxBase t p := by
  unfold taxBase
  grind

theorem taxBase_nonneg (t : Taxpayer) (p : Params := p2026) : 0 ≤ taxBase t p := by
  have := employment_protected t p
  have h := Rat.intCast_nonneg.mpr (pos_nonneg (t.employment + t.employerPremium))
  change 0 ≤ (partial6 t : Rat) at h
  grind

/-! ## Nevyplnene udaje -/

@[simp] theorem giftDeduction_zero {b : Rat} (hb : 0 ≤ b) (p : Params := p2026) : giftDeduction b 0 p = 0 := by
  unfold giftDeduction
  split
  · simp only [giftMinPct, giftMinAmount] at *
    grind
  · rfl

/-- § 15: kdo zadnou nezdanitelnou cast ani ztratu neuvede, tomu se zaklad nesnizi. -/
theorem deductions_empty (t : Taxpayer) (p : Params := p2026) (empty : t.deductions = {}) (losses : t.priorLosses = []) :
    deductions t p = 0 := by
  have savings : ({} : Deductions).savings p = 0 := by unfold Deductions.savings; split <;> rfl
  have base := taxBase_nonneg t p
  rw [deductions, empty, savings, show baseAfterLoss t p = taxBase t p by simp only [baseAfterLoss, losses]]
  change min (taxBase t p) (giftDeduction (taxBase t p) 0 p + 0 + 0) = 0
  rw [giftDeduction_zero base p]
  grind

theorem partial10_empty (p : Params) : partial10 {} p = 0 := by
  obtain ⟨y, a⟩ := p
  change partial10 {} { period := y } = 0
  cases y <;> decide +kernel

theorem otherTaxableIncome_empty (p : Params) : otherTaxableIncome {} p = 0 := by
  obtain ⟨y, a⟩ := p
  change otherTaxableIncome {} { period := y } = 0
  cases y <;> decide +kernel

/-- § 35ba: kdo nic dalsiho neuvede, ma jen zakladni slevu. -/
theorem personalCredits_empty (p : Params) : personalCredits {} p = taxpayerCredit p := by
  obtain ⟨y, a⟩ := p
  cases y <;> rfl

/-- § 35be: bez prvni evidence trzeb od roku 2027 tvori slevy § 35ba jen slevy podle osobnich pomeru. -/
theorem credits35ba_personal (p : Params) (t : Taxpayer)
    (h : (p.period.from2027 && t.selfEmployed.firstRegisteredSale) = false) :
    credits35ba p t = personalCredits t.personal p := by
  simp only [credits35ba, salesRegistrationCredit, h, Bool.false_eq_true, ite_false, Int.add_zero]

/-- § 35ba: kdo nic dalsiho neuvede a letos poprve nezaevidoval trzbu, ma jen zakladni slevu. -/
theorem credits35ba_empty (p : Params) (t : Taxpayer) (first : t.selfEmployed.firstRegisteredSale = false) :
    credits35ba p { t with personal := {} } = taxpayerCredit p := by
  rw [credits35ba_personal p _ (by simp only [first, Bool.and_false]), personalCredits_empty]

/-! ## Zamestnanec bez deti -/

/-- Zamestnanec se skutecne srazenou zalohou (§ 38b), jen s prijmy ze zavisle cinnosti a danymi osobnimi udaji. -/
def employee (e : Int) (x : Personal := {}) : Taxpayer := { employment := e, personal := x, withheld := true }

/-- Scenar s vyplacenou hrubou mzdou a nulovymi dalsimi platbami. -/
def employeeCash (e : Int) (x : Personal := {}) : Int :=
  cash p2026 (employee e x) ⟨pos e, 0⟩

theorem childrenBenefit_nonneg (earlier : Bool := false) : ∀ (cs : List Child), 0 ≤ childrenBenefit cs earlier
  | [] => by simp [childrenBenefit]
  | c :: cs => by
    have := childrenBenefit_nonneg earlier cs
    have amount : 0 ≤ childAmount c earlier := by
      simp only [childAmount, childFirst, childSecond, childThird, earlierSecond, earlierThird]
      repeat' first | split | omega
    have portion : 0 ≤ prorate (childAmount c earlier) c.months := by
      unfold prorate
      split
      · exact amount
      · apply Int.mul_nonneg (by omega) (by omega)
    simp only [childrenBenefit, List.map_cons, List.sum_cons] at this ⊢
    omega

theorem childBenefit_nonneg (x : Personal) (earlier : Bool := false) : 0 ≤ childBenefit x earlier :=
  childrenBenefit_nonneg earlier x.children

@[simp] theorem empty_business_income : ({} : SelfEmployed).income = 0 := by decide +kernel
@[simp] theorem empty_business_expenses : ({} : SelfEmployed).expenses = 0 := by decide +kernel
@[simp] theorem empty_rent_expenses : ({} : Rent).expenses = 0 := by decide +kernel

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

/-- **Vydelat vic se zamestnanci bez deti vyplati vzdy, az na zaokrouhleni.**
Kazda koruna hrubeho prijmu navic zvysi cisty prijem, s jedinou vyjimkou: kdyz
prijem prekroci celou stovku, zaokrouhleni zakladu (§ 16 odst. 2) muze stat
nejvys 22 Kc. Plati pro jakekoli slevy § 35ba. -/
theorem employee_more_pays (x : Personal) (hx : x.children = []) {e e' : Int}
    (h0 : 0 ≤ e) (h : e ≤ e') :
    employeeCash e x - 22 ≤ employeeCash e' x := by
  rcases (show e = e' ∨ e < e' by omega) with rfl | hlt
  · omega
  have he : pos e = e := by simp only [pos]; omega
  have he' : pos e' = e' := by simp only [pos]; omega
  rw [employee_cash e x hx, employee_cash e' x hx, he, he']
  have m := tax16_marginal p2026 (roundDown100_mono h)
  have r1 := roundDown100_gt e
  have r2 := roundDown100_le e'
  have r3 := roundDown100_mono h
  generalize tax16 p2026 (roundDown100 e) = a at *
  generalize tax16 p2026 (roundDown100 e') = a' at *
  generalize roundDown100 e = b at *
  generalize roundDown100 e' = b' at *
  simp only [pos]
  omega

/-- Uvnitr jedne stovky zustava dan stejna a cely prirustek mzdy zvysuje tok. -/
theorem employee_cash_same_hundred (x : Personal) (hx : x.children = []) {e e' : Int}
    (h0 : 0 ≤ e) (h : e ≤ e') (hb : roundDown100 e = roundDown100 e') :
    employeeCash e' x - employeeCash e x = e' - e := by
  rw [employee_cash e x hx, employee_cash e' x hx]
  have equal : roundDown100 (pos e) = roundDown100 (pos e') := by
    simpa [pos, Int.max_eq_left h0, Int.max_eq_left (Int.le_trans h0 h)] using hb
  rw [equal]
  unfold pos
  omega

/-- Na celych stovkach je cisty prijem zamestnance bez deti neklesajici. -/
theorem employee_more_pays_hundreds (x : Personal) (hx : x.children = []) {n n' : Int}
    (h0 : 0 ≤ n) (h : n ≤ n') :
    employeeCash (100 * n) x ≤ employeeCash (100 * n') x := by
  rcases (show n = n' ∨ n < n' by omega) with rfl | hlt
  · exact Int.le_refl _
  have he : pos (100 * n) = 100 * n := by simp only [pos]; omega
  have he' : pos (100 * n') = 100 * n' := by simp only [pos]; omega
  have r : roundDown100 (100 * n) = 100 * n := by simp only [roundDown100]; omega
  have r' : roundDown100 (100 * n') = 100 * n' := by simp only [roundDown100]; omega
  rw [employee_cash _ x hx, employee_cash _ x hx, he, he', r, r']
  have m := tax16_marginal p2026 (b := 100 * n) (b' := 100 * n') (by omega)
  have mono := tax16_mono p2026 (b := 100 * n) (b' := 100 * n') (by omega)
  generalize tax16 p2026 (100 * n) = a at *
  generalize tax16 p2026 (100 * n') = a' at *
  simp only [pos]
  omega

/-! ## Zamestnanec s detmi -/

/-- Penize zamestnance s libovolnymi slevami a detmi: hruby prijem minus dan po bonusu. -/
theorem parent_cash {e : Int} (h : 0 ≤ e) (x : Personal) :
    employeeCash e x = e - employeeNet e (personalCredits x) (childBenefit x) := by
  have he : pos e = e := by simp only [pos]; omega
  simp only [employeeCash, cash, CashFlow.afterTax, employee_annualNet, he, Int.sub_zero]

/-- **Vydelat vic se az na 121 Kc vyplati kazdemu zamestnanci.** Plati pro jakekoli slevy § 35ba a jakekoli deti.
Krome zaokrouhleni zakladu tu ztratu zpusobi zanik bonusu pod 100 Kc (§ 35c odst. 3). Dokud prijem nepresahne hranici
vyssi sazby, je ztrata nejvys 113 Kc. Obe meze nastanou, viz `parent_loss_reached`. -/
theorem parent_more_pays (x : Personal) {e e' : Int} (h0 : 0 ≤ e) (h : e ≤ e') :
    employeeCash e x - 121 ≤ employeeCash e' x ∧
    (e' ≤ rateThreshold p2026 → employeeCash e x - 113 ≤ employeeCash e' x) := by
  rcases (show e = e' ∨ e < e' by omega) with rfl | hlt
  · omega
  rw [parent_cash h0, parent_cash (by omega : 0 ≤ e')]
  have m := tax16_marginal p2026 (roundDown100_mono h)
  have mono := tax16_mono p2026 (roundDown100_mono h)
  have low := fun hr : roundDown100 e ≤ rateThreshold p2026 => tax16_below p2026 hr
  have low' := fun hr : roundDown100 e' ≤ rateThreshold p2026 => tax16_below p2026 hr
  have r1 := roundDown100_gt e
  have r2 := roundDown100_le e'
  have r3 := roundDown100_mono h
  have hb := childBenefit_nonneg x
  have n : roundDown100 e = 100 * (e / 100) := by simp only [roundDown100]; omega
  have n' : roundDown100 e' = 100 * (e' / 100) := by simp only [roundDown100]; omega
  simp only [employeeNet, bonusMin, bonusIncomeThreshold2026, rateThreshold2026] at *
  generalize childBenefit x = b at *
  generalize personalCredits x = c at *
  generalize tax16 p2026 (roundDown100 e) = a at *
  generalize tax16 p2026 (roundDown100 e') = a' at *
  generalize roundDown100 e = d at *
  generalize roundDown100 e' = d' at *
  simp only [pos]
  constructor
  · omega
  · intro basic
    have := low (by omega)
    have := low' (by omega)
    omega

/-- Zamestnanec bez deti a dalsich slev neplati dan do rocniho prijmu 205 699 Kc
(15 % z 205 600 Kc je presne zakladni sleva 30 840 Kc). -/
theorem employee_zero_tax {e : Int} (h0 : 0 ≤ e) (h : e < 205700) :
    (compute p2026 (employee e)).annualNet = 0 := by
  rw [employee_net e {} rfl]
  have he : pos e = e := by simp only [pos]; omega
  rw [he]
  simp only [tax16, tax16Halere, DanovyRad.Rounding.roundUpFromHalere, rateThreshold2026, rateBasic, rateHigh,
    personalCredits, invalidityCredit, ztppCredit, Period.year, Period.studyAndPreschool, studentCredit, preschoolCredit, show p2026.period = .tax2026 by rfl, spouseCredit, taxpayerCredit, show p2026.superGross = false by rfl, creditTaxpayer, creditSpouse, spouseIncomeLimit, pos,
    roundDown100]
  simp
  omega

/-- Prvni kladna vypoctena dan pri samotne zakladni sleve. -/
theorem employee_first_tax : (compute p2026 (employee 205700)).annualNet = 15 := by decide +kernel

/-- Kazda mzda od 205 700 Kc vede v tomto scenari ke kladne vypoctene dani. -/
theorem employee_pays_from {e : Int} (h : 205700 ≤ e) :
    0 < (compute p2026 (employee e)).taxComputed := by
  have lower := tax16_mono p2026 (roundDown100_mono (show 205700 ≤ pos e by unfold pos; omega))
  rw [show tax16 p2026 (roundDown100 205700) = 30855 by decide +kernel] at lower
  simp only [compute, incomeTax, show solidarity p2026 (employee e) = 0 by rfl, show (0 : Rat).ceil = 0 by decide, Int.add_zero, employee_reducedBase]
  change 0 < pos (tax16 p2026 (roundDown100 (pos e)) - 30840) -
    min 0 (pos (tax16 p2026 (roundDown100 (pos e)) - 30840))
  simp only [pos] at lower ⊢
  omega

/-! ## Obecne invarianty -/

/-- Dan poplatnika neni nikdy zaporna a bonus nikdy neprekroci zvyhodneni. -/
theorem result_bounds (p : Params) (t : Taxpayer) :
    0 ≤ (compute p t).taxDue ∧ 0 ≤ (compute p t).annualBonus ∧
    (compute p t).annualBonus ≤ (compute p t).childBenefit := by
  have := childBenefit_nonneg t.personal p.superGross
  simp only [compute, cappedBonus, annualBonusMaximum]
  refine ⟨?_, ?_, ?_⟩ <;> (try unfold dueTax assessedTax) <;> repeat' split
  all_goals simp only [pos, bonusMin] at * <;> omega

private theorem mortgageCap_nonneg (m : Nat) (annual : Int) (h : 0 ≤ annual) :
    0 ≤ mortgageCap m annual := by
  unfold mortgageCap
  exact Int.ediv_nonneg (Int.mul_nonneg h (Int.natCast_nonneg _)) (by decide)

theorem interest_nonneg (d : Deductions) : 0 ≤ d.interest := by
  have hn := mortgageCap_nonneg d.mortgageMonths mortgageInterestCap (by decide)
  have ho := mortgageCap_nonneg d.legacyMonths legacyMortgageCap (by decide)
  have hh := mortgageCap_nonneg (d.householdMonths.getD (max d.mortgageMonths d.legacyMonths))
    legacyMortgageCap (by decide)
  dsimp only [Deductions.interest, pos]
  omega

/-- § 15: nezdanitelne casti lze uplatnit pouze do vyse zakladu. -/
theorem deductions_bounds (p : Params) (t : Taxpayer) :
    0 ≤ deductions t p ∧ deductions t p ≤ taxBase t p := by
  have hb := taxBase_nonneg t p
  have hw := Rat.intCast_nonneg.mpr (pos_nonneg (t.employment + t.employerPremium))
  have hc : 0 ≤ taxBase t p - partial6 t := by unfold taxBase; grind
  have ht := loss_total_bounds p.year t.priorLosses (taxBase t p - partial6 t) hc
  have ha : 0 ≤ baseAfterLoss t p ∧ baseAfterLoss t p ≤ taxBase t p := by
    unfold baseAfterLoss lossUses
    split <;> unfold partial6 at * <;> grind
  have hi := Rat.intCast_nonneg.mpr (interest_nonneg t.deductions)
  have hg := Rat.intCast_nonneg.mpr (pos_nonneg t.deductions.gifts)
  have hr := Rat.intCast_nonneg.mpr (show 0 ≤ t.deductions.savings p by
    unfold Deductions.savings pos individualSavingsCap retirementCap; split <;> omega)
  have share := percent_nonneg (p := p.giftMaxPct) Rat.natCast_nonneg hb
  simp only [deductions, giftDeduction]
  split <;> grind

/-- § 35c odst. 3 a 4: narok vznika prave pri splneni obou dolnich mezi. -/
theorem positive_bonus_iff (p : Params) (t : Taxpayer) :
    0 < (compute p t).annualBonus ↔ bonusIncomeThreshold p ≤ bonusIncome t ∧
      bonusMin ≤ (compute p t).childBenefit - (compute p t).childCredit := by
  simp only [compute]
  cases h : p.superGross <;> split <;> simp_all [bonusMin, cappedBonus, annualBonusMaximum] <;> omega

theorem eligible_bonus_amount (p : Params) (t : Taxpayer)
    (income : bonusIncomeThreshold p ≤ bonusIncome t)
    (amount : bonusMin ≤ (compute p t).childBenefit - (compute p t).childCredit) :
    (compute p t).annualBonus = cappedBonus p ((compute p t).childBenefit - (compute p t).childCredit) := by
  simp only [compute] at amount ⊢
  simp [income, amount]

/-- § 35c: pri kladnem bonusu je vypoctena i predepsana dan nulova. -/
theorem positive_bonus_zero_tax (p : Params) (t : Taxpayer) (h : 0 < (compute p t).annualBonus) :
    (compute p t).taxComputed = 0 ∧ (compute p t).taxDue = 0 := by
  have eligible := (positive_bonus_iff p t).mp h
  simp only [compute, bonusMin] at eligible ⊢
  simp only [dueTax, assessedTax]
  split <;> (try split) <;> omega

/-! ## § 7 — pausalni vydaje -/

/-- Zivnostnik (60 %) nad 2 000 000 Kc prijmu: strop 1 200 000 Kc je vycerpan
a kazda dalsi koruna prijmu jde cela do dilciho zakladu dane. -/
theorem trade_cap (x : Int) (h : 2000000 ≤ x) :
    partial7 { selfEmployed := { trade := x } } = (x : Rat) - 1200000 := by
  simp only [partial7, SelfEmployed.income, SelfEmployed.expenses, SelfEmployed.flatExpenses,
    SelfEmployed.transitionAdjustment,
    percent, flatCraftPct, flatTradePct, flatBizRentPct, flatOtherPct, flatCraftCap,
    flatTradeCap, flatBizRentCap, flatOtherCap]
  have hx : (2000000 : Rat) ≤ (x : Rat) := Rat.intCast_le_intCast.mpr h
  grind

/-- § 7 odst. 3 a 7: porovnani dilcich zakladu tehoz podnikatele v obou rezimech v roce bez upravy
podle § 23 odst. 8. -/
theorem partial7_flat_le_actual_iff (s : SelfEmployed) (h : s.transition = none) :
    partial7 { selfEmployed := { s with mode := .flat } } ≤
    partial7 { selfEmployed := { s with mode := .actual } } ↔ s.actualExpenses ≤ s.flatExpenses := by
  simp only [partial7, SelfEmployed.income, SelfEmployed.expenses, SelfEmployed.flatExpenses,
    SelfEmployed.transitionAdjustment, h]
  grind

/-- § 23 odst. 8 pism. b) bod 2: pohledavky 200 000 Kc a dluhy 50 000 Kc zvysi zaklad roku pred zmenou
o 150 000 Kc. Pri vydajich procentem z prijmu se zaklad upravi jen o pohledavky (bod 3). -/
theorem transition_example :
    partial7 { selfEmployed := { trade := 1000000, mode := .actual, actualExpenses := 600000,
                                 transition := some { receivables := 200000, debts := 50000 } } } = 550000 ∧
    partial7 { selfEmployed := { trade := 1000000, transition := some { receivables := 200000 } } } = 600000 := by
  decide +kernel

/-! ## § 10 a § 4 — osvobozeni "do limitu" je vse, nebo nic -/

/-- Kdyz uhrn prijmu prekroci limit, zdani se cely zisk, ne jen cast nad limitem. -/
theorem exempt_all_or_nothing (limit proceeds cost : Int) (h : limit < proceeds) :
    exemptUpTo limit proceeds cost = pos (proceeds - cost) := by
  simp only [exemptUpTo]; split <;> omega

/-- § 10 odst. 3 pism. a): osvobozeni zahrnuje i samotnou mez. -/
theorem exempt_at_or_below {limit proceeds cost : Int} (h : proceeds ≤ limit) :
    exemptUpTo limit proceeds cost = 0 := by simp [exemptUpTo, h]

/-- § 6 odst. 12 a § 16a v roce 2020. Zvyseni se pocita z hrube mzdy,
zatimco zaklad dane zahrnuje i pojistne. Ztrata podle § 7 snizi pouze zvyseni. -/
theorem solidarity_2020 :
    let t : Taxpayer := { employment := 2100000, employerPremium := 603676 }
    let loss := { t with selfEmployed := { mode := .actual, actualExpenses := 427920 } }
    partial6 t = 2703676 ∧ solidarity p2020 t = 29954.4 ∧
    solidarity p2020 loss = 0 ∧ partial6 loss = 2703676 ∧
    solidarity p2021 t = 0 ∧ cappedBonus p2020 65000 = 60300 ∧ cappedBonus p2021 65000 = 65000 := by
  decide +kernel

/-- § 5 odst. 3, § 16a a § 34 odst. 1: uplatnena ztrata z minulych let snizi zaklad solidarniho zvyseni jen do
vysledku § 7. Mzda nad hranici se zvysi i tehdy, kdyz ztrata pokryje i prijmy podle § 8 az 10. Bez zisku podle § 7
ztrata zvyseni nesnizi vubec. -/
theorem solidarity_prior_loss :
    let year := fun (wage profit yield used : Nat) =>
      { employment := wage, selfEmployed := { trade := profit, mode := .actual }, capital := { other := yield }
        priorLosses := [⟨2019, used, used, false⟩] : Taxpayer }
    solidarity p2020 (year 0 3000000 0 2000000) = 0 ∧ solidarity p2020 (year 0 3000000 0 0) = percent 7 (3000000 - 1672080) ∧
    solidarity p2020 (year 2000000 500000 500000 1000000) = percent 7 (2000000 - 1672080) ∧
    solidarity p2020 (year 2000000 0 1000000 1000000) = percent 7 (2000000 - 1672080) := by
  decide +kernel

/-! ## Priklady k jednotlivym ustanovenim -/

/-- § 16 odst. 1 a § 21g: hranice sazby 23 % v letech 2020 az 2027, v roce 2020 hranice solidarniho zvyseni. -/
theorem rate_thresholds :
    Params.all.map rateThreshold = [1672080, 1701168, 1867728, 1935552, 1582812, 1676052, 1762812, 1859868] := by decide +kernel

/-- § 35c odst. 4 a § 35ba odst. 1 pism. a): prijem potrebny pro bonus a sleva na poplatnika v letech 2020 az 2027. -/
theorem yearly_amounts :
    Params.all.map bonusIncomeThreshold = [87600, 91200, 97200, 103800, 113400, 124800, 134400, 149400] ∧
    Params.all.map taxpayerCredit = [24840, 27840, 30840, 30840, 30840, 30840, 30840, 30840] := by decide +kernel

/-- § 16 a § 16a: v roce 2020 jedina sazba 15 % a solidarni zvyseni zaokrouhlene zvlast, od roku 2021 sazba 23 % nad
hranici. -/
theorem tax_examples :
    [tax16 p2020 3000000, tax16 p2021 2000000] = [450000, 323907] ∧
    incomeTax p2020 { employment := 2100000, employerPremium := 603676 } = 435495 := by decide +kernel

/-- § 8 odst. 2, 5 a 6: vydaj snizi jen prijem, ke kteremu patri, nejvyse na nulu. Ztratovy dluhopis prijem ze
ziskoveho nesnizi. -/
theorem capital_example :
    let c : Capital := { other := 1000, businessInterest := 200, loans := [⟨5000, 6000⟩, ⟨3000, 1000⟩],
                         redemptions := [⟨10000, 9000⟩, ⟨5000, 7000⟩], benefits := [⟨2000, 500⟩, ⟨1000, 4000⟩] }
    (c.redemptionIncome, c.income, partial8 { capital := c }) = (1000, 13200, 5700) := by decide +kernel

/-- § 23 odst. 8 pism. b): pri skutecnych vydajich zmeni zaklad pohledavky, dluhy i zasoby, pri pausalnich jen
pohledavky. -/
theorem transition_adjustments :
    let s (mode : ExpenseMode) : SelfEmployed := { mode, transition := some ⟨200000, 50000, 30000⟩ }
    [s .actual, s .flat, {}].map (·.transitionAdjustment) = [180000, 200000, 0] := by decide +kernel

/-- § 10 odst. 1 a 4: kazdy druh prijmu se omezi zvlast, ztrata z jednoho derivatu ostatni prijmy nesnizi. Do celkovych
prijmu podle § 38b patri zdanitelne prijmy pred vydaji. -/
theorem other_income_example :
    let t : Taxpayer := {
      employment := 600000, selfEmployed := { trade := 100000 }, capital := { other := 13200 }, rent := { income := 40000 }
      other := {
        securities := { proceeds := 100001, cost := 60001 }, interests := { proceeds := 10, cost := 4 }
        crypto := { proceeds := 100000, cost := 5, excludedProceeds := 500, excludedCost := 200 }
        occasional := 50001, occasionalCost := 10001, gifts := [⟨1, 50001, true, .none⟩]
        property := { proceeds := 3000000, cost := 2900000 }, derivatives := [⟨700, 200⟩, ⟨300, 1000⟩] } }
    (partial10 t, otherTaxableIncome t, taxableIncome t) = (230807, 3254713, 3954713) := by decide +kernel

/-- § 10 odst. 3 pism. a) a odst. 1 pism. c): prilezitostny prijem 50 000 Kc je osvobozeny, prijem z podilu ani v jedne
korune. -/
theorem other_income_limits :
    let t (occasional : Int) (interests : Rat) : Taxpayer := { other := { occasional, interests := { proceeds := interests } } }
    [t 50000 1, t 50001 0].map (fun t => (partial10 t, otherTaxableIncome t)) = [(1, 1), (50001, 50001)] := by decide +kernel

/-- § 5 odst. 3: ztrata ze samostatne cinnosti se nejdriv odecte od kapitalovych prijmu, najmu i ostatnich prijmu. -/
theorem unused_loss_example :
    let t : Taxpayer := {
      employment := 600000, selfEmployed := { mode := .actual, actualExpenses := 100000 }, capital := { other := 30000 }
      rent := { income := 5000, mode := .actual }, other := { occasional := 60000 } }
    (taxBase t, unusedLoss t) = (600000, 5000) := by decide +kernel

/-- § 10 odst. 3 pism. a): derivaty jsou do 50 000 Kc osvobozene az od roku 2024. -/
theorem derivative_exemption :
    [(50000, 2023), (50000, 2024), (50001, 2024)].map (fun ((proceeds : Rat), year) =>
      (DerivativeIncome.afterExemption ⟨proceeds, 10000⟩ year).gain) = [40000, 0, 40001] := by decide +kernel

/-- § 15 odst. 1: strop daru 30 % zakladu plati do roku 2026, potom 15 %. -/
theorem gift_cap_change :
    [p2026, p2027].map (fun p => giftDeduction 100000 40000 p) = [30000, 15000] := by decide +kernel

/-- § 15 odst. 5 a 6: do konce roku 2023 ma penzijni sporeni i zivotni pojisteni vlastni strop 24 000 Kc, pote plati
spolecny strop 48 000 Kc. -/
theorem savings_examples :
    let d : Deductions := { pensionSaving := 30000, lifeInsurance := 10000, retirement := 60000 }
    [p2023, p2024].map d.savings = [34000, 48000] ∧
    ({ pensionSaving := 10000, lifeInsurance := 30000, retirement := 20000 } : Deductions).savings p2023 = 34000 ∧
    ({ retirement := 20000 } : Deductions).savings p2026 = 20000 := by decide +kernel

/-- § 35ba odst. 1 pism. b) a f), odst. 3 a § 35bb: sleva na manzela se zdvojnasobi s prukazem ZTP/P a krati po mesicich,
slevu na studenta a skolkovne zrusil rok 2024. Mesic zadany dvakrat se pocita jednou. -/
theorem personal_credit_examples :
    [({ claimSpouse := true, spouseZtpp := true } : Personal), { claimSpouse := true, spouseMonths := some [0, 1, 2, 3, 4, 5, 6] },
      { claimSpouse := true, spouseMonths := some [0, 0, 1] }, { spouseIncome := 1 }].map spouseCredit = [49680, 14490, 4140, 0] ∧
    [p2023, p2024].map (studentCredit · { studentMonths := none }) = [4020, 0] ∧
    studentCredit p2023 { studentMonths := some [0, 1, 2, 3, 4] } = 1675 ∧
    [p2022, p2023, p2024].map (preschoolCredit · { preschool := [{ expenses := 20000 }, { expenses := 5000 }] }) =
      [21200, 22300, 0] := by decide +kernel

/-- § 35bc a § 35bd: rok 2027 obnovil slevu na studenta i za umisteni ditete. Kazde dite ma vlastni strop ve vysi minimalni
mzdy. -/
theorem study_and_preschool_2027 :
    Params.all.map (·.period.studyAndPreschool) = [true, true, true, true, false, false, false, true] ∧
    [none, some [0, 1, 2, 3, 4]].map (fun months => studentCredit p2027 { studentMonths := months }) = [4020, 1675] ∧
    preschoolCredit p2027 { preschool := [{ expenses := 30000 }, { expenses := 5000 }] } = 29900 := by decide +kernel

/-- § 35ba odst. 3: duchod priznany 10. cervna dava slevu od cervence, prukaz ZTP/P platny od unora za jedenact mesicu. -/
theorem disability_credit_examples :
    let from7 : ClaimMonths := some [6, 7, 8, 9, 10, 11]
    [({ invalidity := .third, invalidityMonths := from7 } : Personal), { invalidity := .firstOrSecond, invalidityMonths := from7 },
      { invalidity := .third }, { invalidityMonths := from7 }].map invalidityCredit = [2520, 1260, 5040, 0] ∧
    [({ ztpp := true, ztppMonths := some [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11] } : Personal), { ztpp := true }, { ztppMonths := from7 }].map
      ztppCredit = [14795, 16140, 0] := by decide +kernel

/-- § 35ba odst. 1: vsechny slevy za rok 2023 dohromady. -/
theorem personal_credit_sum :
    personalCredits { claimSpouse := true, invalidity := .third, ztpp := true, studentMonths := none,
                      preschool := [{ expenses := 30000 }] } p2023 =
      30840 + 24840 + 5040 + 16140 + 4020 + 17300 := by decide +kernel

/-- § 35c odst. 1, 7 a 10 a cl. IV bod 1 zakona c. 285/2021 Sb.: starsi castky na druhe a dalsi dite a tri mesice naroku. -/
theorem child_benefit_examples :
    childBenefit { children := kids [false, false, false, true] } true = 107220 ∧
    childBenefit { children := [{ order := 2, months := some [0, 1, 2] }] } = 5580 := by decide +kernel

/-- § 38b: od roku 2023 se mala dan nepredepise do prijmu 50 000 Kc, drive jen do 15 000 Kc. -/
theorem assessment_limit_change :
    [p2022, p2023].map (fun p => [15000, 15001, 50000, 50001].map fun income => assessedTax false income 500 p) =
      [[0, 500, 500, 500], [0, 0, 0, 500]] := by decide +kernel

/-- § 16a odst. 2 a § 16ab odst. 1 az 3: samostatny zaklad se zaokrouhli na sta dolu. Dan z nej se secte s ostatni dani
po odecteni bonusu, vyssi bonus se o ni jen snizi. -/
theorem separate_tax_examples :
    [100050, 99, -500].map separateTax = [15000, 0, 0] ∧
    [((100 : Int), (0 : Int)), (0, 2000), (0, 3000), (0, 5000)].map (fun (general, bonus) => offsetSeparate general bonus 3000) =
      [(3100, 0), (1000, 0), (0, 0), (0, 2000)] := by decide +kernel

/-- § 38b: do celkovych prijmu patri i samostatny zaklad. Najem 10 000 Kc a dividenda 40 001 Kc uz mez prekroci. -/
theorem separate_assessment :
    [40000, 40001].map (fun dividend => (compute p2026 { rent := { income := 10000 } } (some dividend)).taxDue) = [0, 6000] := by
  decide +kernel

/-- § 35c odst. 4: pro bonus se scitaji prijmy podle § 6 a § 7 pred vydaji. -/
theorem bonus_income_example :
    bonusIncome { employment := 100, selfEmployed := { craft := 1, trade := 20, bizRent := 300, other := 4000 },
                  rent := { income := 9 } } = 4421 := by decide +kernel

/-- § 38a odst. 1, § 35c odst. 12 a § 38ch odst. 5: vyplacene bonusy doplatek zvysi, srazene zalohy po odecteni vracenych
preplatku a dalsi platby ho snizi. -/
theorem payment_balance :
    ({ withheld := 3000, refunded := 500, other := 700, bonuses := 1200 } : TaxPayments).balance 5000 = 3000 := by decide +kernel

/-- Cl. IV body 3 a 4 zakona c. 386/2020 Sb.: vyssi strop uroku plati pro potreby obstarane do konce roku 2020. Mesicu
placeni je nejvyse dvanact. -/
theorem housing_limits :
    [2020, 2021].map legacyHousing = [true, false] ∧ [11, 12, 13].map (mortgageCap ·) = [137500, 150000, 150000] := by
  decide +kernel

/-- § 5 odst. 3 a § 34 odst. 1: starsi ztrata snizi jen zaklad z § 7 az 10, mzdu nikdy. -/
theorem prior_loss_example :
    let t (losses : List PriorLoss) : Taxpayer :=
      { employment := 300000, rent := { income := 100000, mode := .actual }, priorLosses := losses }
    let one : PriorLoss := ⟨2024, 60000, 60000, false⟩
    let both := [one, ⟨2025, 90000, 90000, false⟩]
    [t [one], t both].map (baseAfterLoss ·) = [340000, 300000] ∧
    (lossUses p2026 (t both)).map (·.used) = [60000, 40000] := by decide +kernel

/-! ## § 35bd — sleva za umisteni ditete ve vice domacnostech -/

/-- § 35bd odst. 1 a 2 v roce 2027: jedina domacnost ma cely strop 24 900 Kc, dve polovinu a tri tretinu. Pri dohode na 70 a
30 %, kterou uvadi duvodova zprava, je to 17 430 a 7 470 Kc. Dohoda nad minimalni mzdu strop nezvysi. -/
theorem preschool_maximum_2027 :
    [1, 2, 3].map (fun n => preschoolMaximum p2027 { expenses := 0, households := n }) = [24900, 12450, 8300] ∧
    [17430, 7470, 30000].map (fun agreed => preschoolMaximum p2027 { expenses := 0, households := 2, agreedMaximum := some agreed }) =
      [17430, 7470, 24900] ∧
    [12449, 12451].map (fun paid => preschoolCredit p2027 { preschool := [{ expenses := paid, households := 2 }] }) =
      [12449, 12450] := by decide +kernel

/-- § 35bd odst. 2: nejvyssi slevy ze vsech `n` domacnosti nedaji dohromady vic nez minimalni mzdu. Zaokrouhlenim dolu se
z ni ztrati mene nez koruna na domacnost. -/
theorem preschool_maximum_split (p : Params) (from2027 : p.period.from2027 = true) {n : Nat} (one : 0 < n) :
    let share := preschoolMaximum p { expenses := 0, households := n }
    n * share ≤ p.minimumWage ∧ p.minimumWage < n * share + n := by
  simp only [preschoolMaximum, from2027, ite_true]
  exact ⟨Int.mul_ediv_self_le (by omega), Int.lt_mul_ediv_self_add (by omega)⟩

/-- § 35bb odst. 4 do konce roku 2023: strop na dite je vzdy cela minimalni mzda. Pocet domacnosti ani dohoda ho nemeni. -/
theorem preschool_maximum_before_2027 (p : Params) (earlier : p.period.from2027 = false) (x : PreschoolPlacement) :
    preschoolMaximum p x = p.minimumWage := by simp [preschoolMaximum, earlier]

/-! ## § 35be — sleva na evidenci trzeb -/

/-- § 35be odst. 1: sleva neni zaporna a nepresahne 5 000 Kc. -/
theorem sales_registration_bounds (p : Params) (t : Taxpayer) :
    0 ≤ salesRegistrationCredit p t ∧ salesRegistrationCredit p t ≤ 5000 := by
  have := pos_nonneg (percent salesRegistrationPct (partial7 t) - taxpayerCredit p).floor
  unfold salesRegistrationCredit creditSalesRegistration
  split <;> omega

/-- § 35be odst. 1 a § 146 odst. 1 a 3 danoveho radu: sleva zaokrouhlena na cele Kc dolu da tutez dan jako presna sleva a dan
zaokrouhlena az nakonec nahoru. -/
theorem sales_registration_rounding (p : Params) (t : Taxpayer) (tax : Int)
    (eligible : (p.period.from2027 && t.selfEmployed.firstRegisteredSale) = true) :
    let exact : Rat := min 5000 (max 0 (percent 15 (partial7 t) - taxpayerCredit p))
    tax - salesRegistrationCredit p t = ((tax : Rat) - exact).ceil := by
  simp only [salesRegistrationCredit, eligible, ite_true, creditSalesRegistration, salesRegistrationPct, pos]
  rw [show ((15 : Int) : Rat) = 15 by rfl]
  generalize percent 15 (partial7 t) - (taxpayerCredit p : Rat) = d
  have low := Rat.floor_le d
  have high := Rat.floor_lt_iff.mp (show d.floor < d.floor + 1 by omega)
  have near : ((min 5000 (max d.floor 0) : Int) : Rat) ≤ min 5000 (max 0 d) ∧
      min 5000 (max 0 d) < ((min 5000 (max d.floor 0) : Int) : Rat) + 1 := by
    by_cases zero : d < 0
    · have : d.floor < 0 := Rat.floor_lt_iff.mpr zero
      rw [show min 5000 (max d.floor 0) = 0 by omega]
      grind
    by_cases full : 5000 ≤ d
    · have : 5000 ≤ d.floor := Rat.le_floor_iff.mpr full
      rw [show min 5000 (max d.floor 0) = 5000 by omega]
      grind
    have : 0 ≤ d.floor := Rat.le_floor_iff.mpr (by grind)
    have : d.floor < 5000 := Rat.floor_lt_iff.mpr (by grind)
    rw [show min 5000 (max d.floor 0) = d.floor by omega]
    grind
  generalize min 5000 (max d.floor 0) = c at near
  generalize min 5000 (max 0 d) = x at near
  apply Int.le_antisymm
  · refine Int.le_of_sub_one_lt (Rat.lt_ceil_iff.mpr ?_)
    push_cast
    grind
  · refine Rat.ceil_le_iff.mpr ?_
    push_cast
    grind

/-- OSVC jen se ziskem ze skutecnych vydaju a bez dalsich slev, ktera letos poprve zaevidovala trzbu. -/
def newlyRegistered (profit : Int) : Taxpayer :=
  { selfEmployed := { trade := profit, mode := .actual, firstRegisteredSale := true } }

private theorem newlyRegistered_base (z : Int) : partial7 (newlyRegistered z) = z := by
  change (0 + (z : Rat) + 0 + 0) - (((0 : Int) : Rat) + 0) + ((0 : Int) : Rat) = _
  grind

/-- § 35be odst. 1 v roce 2027: sleva podle zisku v celych Kc. -/
theorem sales_registration_2027 (z : Int) :
    salesRegistrationCredit p2027 (newlyRegistered z) = min 5000 (pos (15 * z / 100 - 30840)) := by
  change min 5000 (pos (percent (15 : Int) (partial7 (newlyRegistered z)) - ((30840 : Int) : Rat)).floor) = _
  rw [newlyRegistered_base, percent]
  have lower := Rat.intCast_le_intCast.mpr (show 100 * (15 * z / 100) ≤ 15 * z by omega)
  have upper := Rat.intCast_lt_intCast.mpr (show 15 * z < 100 * (15 * z / 100) + 100 by omega)
  generalize 15 * z / 100 = q at *
  push_cast at lower upper
  rw [Int.le_antisymm (Int.le_of_lt_add_one (Rat.floor_lt_iff.mpr (by push_cast; grind)))
    (Rat.le_floor_iff.mpr (by push_cast; grind) : q - 30840 ≤ _)]

/-- **Rok prvni evidence trzeb je bez dane az do zisku 238 999 Kc.** Bez teto slevy konci nulova dan uz na 205 699 Kc. Plati
pro OSVC, ktera krome zakladni slevy na poplatnika nic dalsiho neuplatnuje. -/
theorem sales_registration_zero_tax {z : Int} (h0 : 0 ≤ z) (h : z < 239000) :
    (compute p2027 (newlyRegistered z)).taxComputed = 0 := by
  let t := newlyRegistered z
  have base : taxBase t p2027 = z := by
    rw [taxBase, newlyRegistered_base, show partial8 t = 0 by rfl, show partial9 t = 0 by change partial9 {} = 0; decide +kernel,
      show partial10 t p2027 = 0 from partial10_empty p2027]
    have := Rat.intCast_nonneg.mpr h0
    change (0 : Rat) + max ((z : Rat) + 0 + 0 + 0) 0 = z
    grind
  have none : deductions t p2027 = 0 := deductions_empty t p2027 rfl rfl
  have reduced : reducedBase t p2027 = 100 * (z / 100) := by
    rw [reducedBase, show baseAfterLoss t p2027 = taxBase t p2027 by rfl, none, base, show (z : Rat) - 0 = z by grind, Rat.floor_intCast]
    unfold roundDown100
    omega
  have tax : incomeTax p2027 t = 15 * (z / 100) := by
    rw [incomeTax, reduced, tax16_exact_hundreds p2027 (z / 100) (by rw [show rateThreshold p2027 = 1859868 by decide +kernel]; omega)]
    exact Int.add_zero _
  have credits : credits35ba p2027 t = 30840 + min 5000 (pos (15 * z / 100 - 30840)) := by
    rw [credits35ba, sales_registration_2027]
    rfl
  change pos (incomeTax p2027 t - credits35ba p2027 t) - min 0 (pos (incomeTax p2027 t - credits35ba p2027 t)) = 0
  rw [tax, credits]
  unfold pos
  omega

/-- § 35be odst. 1: do zisku 205 600 Kc je sleva nulova a plnych 5 000 Kc dosahne od 238 934 Kc. Mzda ji nezvysi, rozhoduje
jen dilci zaklad § 7. Pred rokem 2027 ani bez prvni evidence nenalezi. -/
theorem sales_registration_examples :
    [205600, 205607, 220000, 238933, 238934].map (fun z => salesRegistrationCredit p2027 (newlyRegistered z)) =
      [0, 1, 2160, 4999, 5000] ∧
    [205700, 238999, 239000].map (fun z => (compute p2027 (newlyRegistered z)).taxComputed) = [0, 0, 10] ∧
    (compute p2027 { selfEmployed := { trade := 205700, mode := .actual } }).taxComputed = 15 ∧
    salesRegistrationCredit p2027 { newlyRegistered 100000 with employment := 600000 } = 0 ∧
    salesRegistrationCredit p2026 (newlyRegistered 300000) = 0 ∧
    salesRegistrationCredit p2027 { selfEmployed := { trade := 300000, mode := .actual } } = 0 := by decide +kernel

end CzLaw.Zdp.Dpfo
