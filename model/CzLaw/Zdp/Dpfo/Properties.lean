import CzLaw.Zdp.Dpfo.Model

/-! # CzLaw.Zdp.Dpfo.Properties — obecne vlastnosti rocniho vypoctu -/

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

@[simp] theorem empty_business_income : ({} : SelfEmployed).income = 0 := by decide +kernel
@[simp] theorem empty_business_expenses : ({} : SelfEmployed).expenses = 0 := by decide +kernel
@[simp] theorem empty_rent_expenses : ({} : Rent).expenses = 0 := by decide +kernel

/-! ## Zvyhodneni na deti -/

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

/-! ## § 10 a § 4 — osvobozeni "do limitu" je vse, nebo nic -/

/-- Kdyz uhrn prijmu prekroci limit, zdani se cely zisk, ne jen cast nad limitem. -/
theorem exempt_all_or_nothing (limit proceeds cost : Int) (h : limit < proceeds) :
    exemptUpTo limit proceeds cost = pos (proceeds - cost) := by
  simp only [exemptUpTo]; split <;> omega

/-- § 10 odst. 3 pism. a): osvobozeni zahrnuje i samotnou mez. -/
theorem exempt_at_or_below {limit proceeds cost : Int} (h : proceeds ≤ limit) :
    exemptUpTo limit proceeds cost = 0 := by simp [exemptUpTo, h]

end CzLaw.Zdp.Dpfo
