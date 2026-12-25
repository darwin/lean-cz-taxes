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
theorem tax16_marginal (p : Params) [p.Enacted] {b b' : Int} (h : b ≤ b') :
    tax16 p b' - tax16 p b ≤ (23 * (b' - b) + 99) / 100 := by
  simp only [tax16, tax16Halere, DanovyRad.Rounding.roundUpFromHalere, rateBasic, rateHigh, pos]
  split <;> omega

/-- Do hranice vyssi sazby je dan presne 15 % (zaokrouhleno nahoru). -/
theorem tax16_below (p : Params) [p.Enacted] {b : Int} (h : b ≤ rateThreshold p) :
    tax16 p b = (15 * b + 99) / 100 := by
  simp only [tax16, tax16Halere, DanovyRad.Rounding.roundUpFromHalere, rateBasic, rateHigh, pos]
  split <;> omega

/-- Na zakladu zaokrouhlenem na stovky (§ 16 odst. 2) vychazi 15 % vzdy presne,
zaokrouhleni nahoru se uplatni az v 23% pasmu. -/
theorem tax16_exact_hundreds (p : Params) [p.Enacted] (n : Int) (h : 100 * n ≤ rateThreshold p) :
    tax16 p (100 * n) = 15 * n := by
  rw [tax16_below p h]; omega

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
    partial10 (employee e x) = 0 := by change partial10 {} = 0; decide +kernel

theorem employee_taxBase (e : Int) (x : Personal) : taxBase (employee e x) = (pos e : Rat) := by
  rw [taxBase, employee_partial10, show partial8 (employee e x) = 0 by rfl]
  simp only [partial6, partial7, partial9, employee, empty_business_income, empty_business_expenses, empty_rent_expenses,
    SelfEmployed.transitionAdjustment]
  grind

@[simp] theorem giftDeduction_zero {b : Rat} (hb : 0 ≤ b) : giftDeduction b 0 = 0 := by
  unfold giftDeduction
  split
  · simp only [giftMinPct, giftMinAmount] at *
    grind
  · rfl

@[simp] theorem employee_after_loss (e : Int) (x : Personal) :
    baseAfterLoss (employee e x) = taxBase (employee e x) := rfl

@[simp] theorem employee_deductions (e : Int) (x : Personal) :
    deductions (employee e x) = 0 := by
  rw [deductions, employee_after_loss, employee_taxBase]
  have h := Rat.intCast_nonneg.mpr (pos_nonneg e)
  change min (pos e : Rat) (giftDeduction (pos e) 0 + 0 + 0) = 0
  rw [giftDeduction_zero h]
  grind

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
    (compute p2026 (employee e x)).annualNet = employeeNet (pos e) (credits35ba x) (childBenefit x) := by
  have income : bonusIncome (employee e x) = (pos e : Rat) := by
    simp only [bonusIncome, employee, empty_business_income]; grind
  have threshold : ((bonusIncomeThreshold p2026 : Int) : Rat) ≤ (pos e : Rat) ↔ bonusIncomeThreshold p2026 ≤ pos e :=
    Rat.intCast_le_intCast
  simp only [compute, show p2026.superGross = false by rfl, cappedBonus, incomeTax,
    show solidarity p2026 (employee e x) = 0 by rfl, show (0 : Rat).ceil = 0 by decide, Int.add_zero,
    employee_reducedBase, income, threshold, employeeNet]
  have hp : (employee e x).personal = x := rfl
  rw [hp]
  simp only [show (employee e x).withheld = true from rfl, assessedTax, ite_true]
  rfl

/-- Rocni dan po slevach u zamestnance bez deti. -/
theorem employee_net (e : Int) (x : Personal) (hx : x.children = []) :
    (compute p2026 (employee e x)).annualNet =
      pos (tax16 p2026 (roundDown100 (pos e)) - credits35ba x) := by
  rw [employee_annualNet, show childBenefit x = 0 by simp [childBenefit, hx, childrenBenefit]]
  simp only [employeeNet, bonusMin, pos]
  omega

/-- Penize zamestnance bez deti: hruby prijem minus saldo. -/
theorem employee_cash (e : Int) (x : Personal) (hx : x.children = []) :
    employeeCash e x = pos e - pos (tax16 p2026 (roundDown100 (pos e)) - credits35ba x) := by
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
    employeeCash e x = e - employeeNet e (credits35ba x) (childBenefit x) := by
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
  generalize credits35ba x = c at *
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
    credits35ba, Period.year, studentCredit, preschoolCredit, show p2026.period = .tax2026 by rfl, spouseCredit, taxpayerCredit, show p2026.superGross = false by rfl, creditTaxpayer, creditSpouse, spouseIncomeLimit, pos,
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
theorem result_bounds (p : Params) [p.Enacted] (t : Taxpayer) :
    0 ≤ (compute p t).taxDue ∧ 0 ≤ (compute p t).annualBonus ∧
    (compute p t).annualBonus ≤ (compute p t).childBenefit := by
  have := childBenefit_nonneg t.personal p.superGross
  simp only [compute, cappedBonus, annualBonusMaximum]
  refine ⟨?_, ?_, ?_⟩ <;> (try unfold assessedTax) <;> repeat' split
  all_goals simp only [pos, bonusMin] at * <;> omega

/-- § 5 odst. 3: ztrata z ostatnich cinnosti nesnizi dilci zaklad § 6. -/
theorem employment_protected (t : Taxpayer) (p : Params := p2026) : (partial6 t : Rat) ≤ taxBase t p := by
  unfold taxBase
  grind

theorem taxBase_nonneg (t : Taxpayer) (p : Params := p2026) : 0 ≤ taxBase t p := by
  have := employment_protected t p
  have h := Rat.intCast_nonneg.mpr (pos_nonneg (t.employment + t.employerPremium))
  change 0 ≤ (partial6 t : Rat) at h
  grind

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
theorem deductions_bounds (p : Params) [p.Enacted] (t : Taxpayer) :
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
  enacted_cases p <;> simp only [deductions, giftDeduction, giftMaxPct2020, giftMaxPct2021, giftMaxPct2022, giftMaxPct2023, giftMaxPct2024, giftMaxPct2025, giftMaxPct2026, giftMaxPct2027, percent] <;>
    split <;> grind

/-- § 35c odst. 3 a 4: narok vznika prave pri splneni obou dolnich mezi. -/
theorem positive_bonus_iff (p : Params) [p.Enacted] (t : Taxpayer) :
    0 < (compute p t).annualBonus ↔ bonusIncomeThreshold p ≤ bonusIncome t ∧
      bonusMin ≤ (compute p t).childBenefit - (compute p t).childCredit := by
  simp only [compute]
  cases h : p.superGross <;> split <;> simp_all [bonusMin, cappedBonus, annualBonusMaximum] <;> omega

theorem eligible_bonus_amount (p : Params) [p.Enacted] (t : Taxpayer)
    (income : bonusIncomeThreshold p ≤ bonusIncome t)
    (amount : bonusMin ≤ (compute p t).childBenefit - (compute p t).childCredit) :
    (compute p t).annualBonus = cappedBonus p ((compute p t).childBenefit - (compute p t).childCredit) := by
  simp only [compute] at amount ⊢
  simp [income, amount]

/-- § 35c: pri kladnem bonusu je vypoctena i predepsana dan nulova. -/
theorem positive_bonus_zero_tax (p : Params) [p.Enacted] (t : Taxpayer) (h : 0 < (compute p t).annualBonus) :
    (compute p t).taxComputed = 0 ∧ (compute p t).taxDue = 0 := by
  have eligible := (positive_bonus_iff p t).mp h
  simp only [compute, bonusMin] at eligible ⊢
  simp only [assessedTax]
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

end CzLaw.Zdp.Dpfo
