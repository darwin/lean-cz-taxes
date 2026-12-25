import CzLaw.Zdp.Dpfo.Theorems

/-!
# CzLaw.Zdp.Dpfo.Cliffs — skoky a pocetni regrese pro rok 2026

Priklady roku 2026 overuji castky na hranicich osvobozeni, odpoctu, slev a bonusu.
U prodeje cennych papiru dukaz pokryva cele pasmo az do bodu zvratu.
Scenare s peneznim tokem zadavaji skutecne prijmy a platby samostatne.
-/

namespace CzLaw.Zdp.Dpfo

/-! ## Osvobozeni "do limitu" (§ 4 odst. 1 pism. t, zj; § 10 odst. 3 pism. a) -/

-- MODEL: [share-example.purchase] porizovaci ceny v prikladech prevodu byly zaplaceny v drivejsim roce.

/-- Prodej cennych papiru za `p` Kc, porizenych za 50 000 Kc. -/
def securitiesSale (p : Int) : Taxpayer :=
  { employment := 600000, other := { securities := { proceeds := p, cost := 50000 } } }

/-- **Cenne papiry:** prodej za 100 000 Kc je osvobozen cely; prodej za 100 001 Kc
zdani cely zisk 50 001 Kc. Koruna trzeb navic stoji 7 499 Kc. -/
theorem securities_cliff :
    cash p2026 (securitiesSale 100001) ⟨600000 + 100001, 0⟩ + 7499 = cash p2026 (securitiesSale 100000) ⟨600000 + 100000, 0⟩ := by
  decide +kernel

/-- Totez pro kryptoaktiva (§ 4 odst. 1 pism. zj, stejny limit 100 000 Kc). -/
def cryptoSale (p : Int) : Taxpayer :=
  { employment := 600000, other := { crypto := { proceeds := p, cost := 50000 } } }

theorem crypto_cliff :
    cash p2026 (cryptoSale 100001) ⟨600000 + 100001, 0⟩ + 7499 = cash p2026 (cryptoSale 100000) ⟨600000 + 100000, 0⟩ := by
  decide +kernel

/-- Prilezitostny prijem `p` Kc (§ 10 odst. 1 pism. a) bez vydaju. -/
def occasionalIncome (p : Int) : Taxpayer :=
  { employment := 600000, other := { occasional := p } }

/-- **Prilezitostne prijmy:** do 50 000 Kc osvobozeny, od 50 001 Kc se zdani cele. -/
theorem occasional_cliff :
    cash p2026 (occasionalIncome 50001) ⟨600000 + 50001, 0⟩ + 7499 = cash p2026 (occasionalIncome 50000) ⟨600000 + 50000, 0⟩ := by
  decide +kernel

def securitiesCash (p : Int) : Int :=
  cash p2026 (securitiesSale p) ⟨600000 + p, 0⟩

private theorem below_break_even {p : Int} (lo : 100000 < p) (hi : p < 108820) :
    securitiesCash p < securitiesCash 100000 := by
  let t := securitiesSale p
  have hp : (100000 : Rat) < (p : Rat) := Rat.intCast_lt_intCast.mpr lo
  have limit : t.other.securities.withinLimit securitiesExemptLimit = false := by
    change decide ((p : Rat) ≤ 100000) = false
    simp [show ¬ (p : Rat) ≤ 100000 by grind]
  have gain : partial10 t = (p : Rat) - 50000 := by
    have hc : t.other.crypto.gain cryptoExemptLimit = 0 := by
      change ({} : Transfers).gain cryptoExemptLimit = 0
      decide +kernel
    have hi : t.other.interests.gain 0 = 0 := by
      change ({} : Transfers).gain 0 = 0
      decide +kernel
    rw [partial10, hc, hi, Transfers.gain, limit]
    change max ((p : Rat) - 50000 + 0 - 0) 0 + 0 + (0 + 0) + max ((0 : Rat) - 0) 0 + 0 + 0 = _
    grind
  have h7 : partial7 t = 0 := by change partial7 {} = 0; decide +kernel
  have h8 : partial8 t = 0 := rfl
  have h9 : partial9 t = 0 := by change partial9 {} = 0; decide +kernel
  have bp : taxBase t = ((550000 + p : Int) : Rat) := by
    rw [taxBase, h7, h8, h9, gain]
    change (600000 : Rat) + max (0 + 0 + 0 + ((p : Rat) - 50000)) 0 = _
    simp only [Rat.intCast_add]
    grind
  have hb : 0 ≤ taxBase t := by rw [bp]; exact Rat.intCast_nonneg.mpr (by omega)
  have noDed : deductions t = 0 := by
    change min (taxBase t) (giftDeduction (taxBase t) 0 + 0 + 0) = 0
    rw [giftDeduction_zero hb]
    grind
  have rb : reducedBase t = 100 * ((550000 + p) / 100) := by
    rw [reducedBase, show baseAfterLoss t = taxBase t by rfl, noDed, bp]
    rw [show (((550000 + p : Int) : Rat) - 0) = ((550000 + p : Int) : Rat) by grind, Rat.floor_intCast]
    unfold roundDown100
    omega
  have rate := tax16_exact_hundreds p2026 ((550000 + p) / 100) (by rw [rateThreshold2026]; omega)
  have gross : 50000 < taxableIncome t := by
    simp only [taxableIncome, otherTaxableIncome, limit, Bool.false_eq_true, ite_false]
    simp +decide [t, securitiesSale, SelfEmployed.income, Transfers.withinLimit,
      Capital.income, Capital.redemptionIncome, taxableGifts, pos]
    rw [show max (600000 : Int) 0 = 600000 by decide, Rat.intCast_ofNat]
    grind
  have baseline : securitiesCash 100000 = 640840 := by decide +kernel
  rw [baseline]
  change 600000 + p - 0 - (compute p2026 t).annualNet < 640840
  have credits : credits35ba t.personal = 30840 := rfl
  have children : childBenefit t.personal = 0 := rfl
  have high : ¬ taxableIncome t ≤ (unassessedIncomeLimit : Rat) := by change ¬ _ ≤ (50000 : Rat); grind
  simp only [compute, incomeTax, solidarity, cappedBonus, show p2026.superGross = false by rfl, show (0 : Rat).ceil = 0 by decide, Int.add_zero,
    rb, rate, credits, children, dueTax, assessedTax, show ¬ p2026.period.year < 2023 by decide, high, or_false, unassessedTaxLimit,
    show t.withheld = false from rfl, Bool.false_eq_true, ite_false, pos, bonusMin]
  split <;> (try split) <;> omega

/-- Kdo limit cennych papiru prekroci, musi prodat o 8 820 Kc vic, aby mu zustalo
aspon tolik jako pri prodeji za 100 000 Kc (pri porizovaci cene 50 000 Kc). Pasmo
100 001 az 108 819 Kc je tedy cele horsi nez prodej za 100 000 Kc. -/
theorem securities_break_even :
    (∀ p : Int, 100000 < p → p < 108820 → securitiesCash p < securitiesCash 100000) ∧
    securitiesCash 108820 = securitiesCash 100000 := by
  exact ⟨fun _ lo hi => below_break_even lo hi, by decide +kernel⟩

/-! ## Sleva na manzela (§ 35bb) -/

/-- Poplatnik s ditetem do 3 let a manzelem, jehoz vlastni prijem je `i` Kc. -/
def spouseCase (i : Int) : Taxpayer :=
  { employment := 600000,
    personal := { claimSpouse := true, spouseIncome := i, children := kids [false] } }

/-- Scenar domacnosti, ve kterem je vlastni prijem manzela (§ 35bb odst. 4)
cely penezni, vyplaceny v danem roce a bez dalsi dane ci vydaju. -/
def household (i : Int) : Int := cash p2026 (spouseCase i) ⟨600000, 0⟩ + i

/-- **Manzel ma o korunu vyssi vlastni prijem, domacnost prijde o 24 839 Kc.**
Sleva 24 840 Kc zanikne cela, jakmile vlastni prijem manzela presahne 68 000 Kc. -/
theorem spouse_cliff : household 68001 + 24839 = household 68000 := by decide +kernel

/-! ## Danovy bonus (§ 35c) -/

/-- Zamestnanec se dvema detmi a rocnim prijmem `e` Kc. -/
def twoKids (e : Int) : Taxpayer := { employment := e, personal := { children := kids [false, false] } }

/-- **Hranice bonusu:** pri prijmu 134 399 Kc (o korunu mene nez 6nasobek minimalni mzdy)
nema rodic se dvema detmi narok na bonus; pri 134 400 Kc ma rocni narok na 37 524 Kc. -/
theorem bonus_threshold_cliff :
    (compute p2026 (twoKids 134399)).annualBonus = 0 ∧
    (compute p2026 (twoKids 134400)).annualBonus = 37524 ∧
    cash p2026 (twoKids 134399) ⟨134399, 0⟩ + 37525 = cash p2026 (twoKids 134400) ⟨134400, 0⟩ := by decide +kernel

/-- Zamestnanec s jednim ditetem a rocnim prijmem `e` Kc. -/
def oneKid (e : Int) : Taxpayer := { employment := e, personal := { children := kids [false] } }

/-- **Minimalni bonus 100 Kc:** pri prijmu 306 200 Kc vyjde bonus 114 Kc; o 100 Kc vyssi
prijem zvysi dan o 15 Kc, bonus klesne na 99 Kc a tim zanikne. Vysledek: 100 Kc hrubeho
navic znamena o 14 Kc mene. -/
theorem bonus_min_cliff :
    (compute p2026 (oneKid 306200)).annualBonus = 114 ∧
    (compute p2026 (oneKid 306300)).annualBonus = 0 ∧
    cash p2026 (oneKid 306300) ⟨306300, 0⟩ + 14 = cash p2026 (oneKid 306200) ⟨306200, 0⟩ := by decide +kernel

/-- Obe meze z `parent_more_pays` nastanou: 121 Kc u deseti deti ve vyssi sazbe, 113 Kc u jednoho ditete. -/
theorem parent_loss_reached :
    employeeCash 1878299 { children := kids (List.replicate 10 false) } - 121 =
      employeeCash 1878300 { children := kids (List.replicate 10 false) } ∧
    employeeCash 306299 { children := kids [false] } - 113 = employeeCash 306300 { children := kids [false] } := by
  decide +kernel

/-- **Uplny seznam poklesu pro zamestnance s jednim ditetem** az po hranici vyssi sazby. O kolik klesne cisty prijem,
kdyz mzda dosahne `e` Kc misto `e - 1` Kc (zaporne cislo je zvyseni). Klesnout muze jen s celou stovkou od 205 700 Kc:
o 113 Kc na 306 300 Kc, o 5 Kc na 307 000 Kc a jinak o 14 Kc. Mezi obema castkami uz bonus zanikl a dan jeste nevznikla,
tam mzda pridava celou korunu. -/
theorem one_kid_drops {e : Int} (h0 : 0 < e) (low : e ≤ rateThreshold p2026) :
    employeeCash (e - 1) { children := kids [false] } - employeeCash e { children := kids [false] } =
      if e % 100 = 0 ∧ 205700 ≤ e then
        if e = 306300 then 113 else if 306300 < e ∧ e < 307000 then -1 else if e = 307000 then 5 else 14
      else if e = bonusIncomeThreshold p2026 then -15205 else -1 := by
  rw [parent_cash (by omega : 0 ≤ e - 1), parent_cash (by omega : 0 ≤ e),
    show credits35ba { children := kids [false] } = 30840 by decide +kernel,
    show childBenefit { children := kids [false] } = 15204 by decide +kernel]
  have n : roundDown100 e = 100 * (e / 100) := by simp only [roundDown100]; omega
  have n' : roundDown100 (e - 1) = 100 * ((e - 1) / 100) := by simp only [roundDown100]; omega
  rw [rateThreshold2026] at low
  simp only [employeeNet, bonusMin, bonusIncomeThreshold2026, n, n']
  rw [tax16_exact_hundreds p2026 (e / 100) (by rw [rateThreshold2026]; omega),
    tax16_exact_hundreds p2026 ((e - 1) / 100) (by rw [rateThreshold2026]; omega)]
  simp only [pos]
  omega

/-! ## Zaokrouhleni zakladu na stovky (§ 16 odst. 2) -/

/-- **Koruna, ktera prekroci stovku:** 300 099 Kc → zaklad 300 000 Kc, 300 100 Kc →
zaklad 300 100 Kc a dan o 15 Kc vyssi. Mez teto ztraty dokazuje `employee_more_pays`. -/
theorem rounding_cliff :
    cash p2026 (employee 300100) ⟨300100, 0⟩ + 14 = cash p2026 (employee 300099) ⟨300099, 0⟩ := by decide +kernel

theorem mixed_holding_periods :
    let sales : Transfers := { annualTotal := some 110000, proceeds := 20000, cost := 12000 }
    sales.gain securitiesExemptLimit = 8000 ∧ sales.gain cryptoExemptLimit = 8000 := by decide +kernel

theorem excluded_token_gain :
    ({ excludedProceeds := 20000, excludedCost := 12000 } : Transfers).gain cryptoExemptLimit = 8000 := by decide +kernel

theorem taxable_transfers_share_costs :
    ({ proceeds := 110000, cost := 112000, excludedProceeds := 5000 } : Transfers).gain
      securitiesExemptLimit = 3000 := by decide +kernel

theorem gift_cap_2026 :
    let t : Taxpayer := { employment := 1000000, deductions := { gifts := 300000 } }
    deductions t = 300000 ∧ (compute p2026 t).taxDue = 74160 := by decide +kernel

theorem legacy_interest_2026 :
    (compute p2026 { employment := 600000, deductions := { legacyInterest := 300000 } }).taxDue = 14160 := by decide +kernel

theorem mixed_interest_caps :
    ({ mortgageInterest := 200000, legacyInterest := 300000 } : Deductions).interest = 300000 ∧
    ({ mortgageInterest := 200000, mortgageMonths := 2, legacyInterest := 50000 } : Deductions).interest = 75000 := by decide +kernel

/-- Soubeh obou rezimu jen po cast roku: spolecny strop se krati podle mesicu, ve kterych
domacnost platila jakekoli uroky. Bez udaje plati uplny prekryv, tedy 300 000 Kc × 6/12. -/
theorem mixed_interest_partial_year :
    let loans : Deductions :=
      { mortgageInterest := 75000, mortgageMonths := 6, legacyInterest := 150000, legacyMonths := 6 }
    loans.interest = 150000 ∧ { loans with householdMonths := some 6 }.interest = 150000 ∧
    { loans with householdMonths := some 12 }.interest = 225000 := by decide +kernel

theorem shared_mortgage :
    ({ mortgageInterest := 200000, allocatedInterest := some 75000 } : Deductions).interest = 75000 := by decide +kernel

/-- Zlomky koruny u pausalu: vydaje 0,80 Kc a 1,20 Kc daji dilci zaklad presne 1 Kc. -/
theorem fractional_flat_expenses :
    let t : Taxpayer := { employment := 300099, selfEmployed := { craft := 1, trade := 2 } }
    partial7 t = 1 ∧ reducedBase t = 300100 ∧ (compute p2026 t).taxDue = 14175 := by decide +kernel

/-- Cteni modelu (otazka 9): dilci zaklady 1,6 Kc a 1,4 Kc se sectou presne na 3 Kc. Priznani
s vydaji zaokrouhlenymi na koruny nahoru by dalo zaklad 300 000 Kc. -/
theorem combined_business_and_rent :
    let t : Taxpayer := { employment := 300097, selfEmployed := { trade := 4 }, rent := { income := 2 } }
    partial7 t = 8/5 ∧ partial9 t = 7/5 ∧ reducedBase t = 300100 := by decide +kernel

theorem small_rent_tax :
    let t : Taxpayer := { rent := { income := 205700, mode := .actual } }
    (compute p2026 t).taxComputed = 15 ∧ (compute p2026 t).taxDue = 0 ∧
    (compute p2026 { t with withheld := true }).taxDue = 15 := by decide +kernel

theorem paid_gift_cash_flow :
    cash p2026 { employment := 600000, deductions := { gifts := 10000 } } ⟨600000, 10000⟩ = 532340 := by decide +kernel

theorem loss_after_rent :
    let t : Taxpayer := {
      employment := 600000, selfEmployed := { mode := .actual, actualExpenses := 30000 }
      rent := { mode := .actual, income := 10000 } }
    unusedLoss t = 20000 ∧ taxBase t = 600000 := by decide +kernel

/-- Cteni modelu (otazka 9): strop 30 % z 300 142 Kc je 90 042,60 Kc a zdani se 210 000 Kc.
Priznani v celych Kc unese odpocet nejvyse 90 042 Kc a zaklad 210 100 Kc. -/
theorem fractional_gift_cap :
    let t : Taxpayer := { employment := 300142, deductions := { gifts := 100000 } }
    deductions t = 900426/10 ∧ reducedBase t = 210000 := by decide +kernel

theorem mixed_bonus_income_at_threshold :
    let t : Taxpayer := {
      employment := 67200, selfEmployed := { trade := 67200 }, personal := { children := kids [false] } }
    bonusIncome t = 134400 ∧ (compute p2026 t).annualBonus = 15204 := by decide +kernel

theorem employee_maximum_drop :
    employeeCash 2000099 - employeeCash 2000100 = 22 := by decide +kernel

theorem expense_modes_same_tax :
    let t : Taxpayer := { selfEmployed := { trade := 1000, actualExpenses := 100 } }
    let actual := { t with selfEmployed := { t.selfEmployed with mode := .actual } }
    partial7 t < partial7 actual ∧ (compute p2026 t).taxComputed = (compute p2026 actual).taxComputed := by decide +kernel

theorem rate_transition :
    tax16 p2026 1762800 = 264420 ∧ tax16 p2026 1762900 = 264443 := by decide +kernel

theorem deduction_boundaries :
    giftDeduction 40000 800 = 0 ∧ giftDeduction 40000 801 = 801 ∧
    giftDeduction 100000 999 = 0 ∧ giftDeduction 100000 1000 = 1000 ∧
    mortgageCap 1 = 12500 ∧ mortgageCap 12 = 150000 ∧ mortgageCap 1 legacyMortgageCap = 25000 := by decide +kernel

theorem spouse_income_boundary :
    spouseCredit (spouseCase 68000).personal = 24840 ∧ spouseCredit (spouseCase 68001).personal = 0 := by decide +kernel

/-- Pausalni vydaje pod stropem a nad nim: § 7 odst. 7 pism. a), c) a d) a § 9 odst. 4. -/
theorem flat_expense_rates_and_caps :
    ({ craft := 1000000 } : SelfEmployed).flatExpenses = 800000 ∧
    ({ craft := 3000000 } : SelfEmployed).flatExpenses = 1600000 ∧
    ({ bizRent := 1000000 } : SelfEmployed).flatExpenses = 300000 ∧
    ({ bizRent := 3000000 } : SelfEmployed).flatExpenses = 600000 ∧
    ({ other := 1000000 } : SelfEmployed).flatExpenses = 400000 ∧
    ({ other := 3000000 } : SelfEmployed).flatExpenses = 800000 ∧
    ({ income := 1000000 } : Rent).expenses = 300000 ∧
    ({ income := 3000000 } : Rent).expenses = 600000 := by decide +kernel

/-- Slevy § 35ba odst. 1 pism. c) az e) vedle zakladni slevy 30 840 Kc a zvyhodneni na tri deti
a na ctvrte dite s prukazem ZTP/P (§ 35c odst. 1 a 7). -/
theorem personal_credit_amounts :
    credits35ba { invalidity := .firstOrSecond } = 33360 ∧
    credits35ba { invalidity := .third } = 35880 ∧
    credits35ba { ztpp := true } = 46980 ∧
    childBenefit { children := kids [false, false, false] } = 65364 ∧
    childBenefit { children := kids [false, false, false, true] } = 121044 := by decide +kernel

/-- § 38b: dan do 200 Kc ani dan pri prijmech do 50 000 Kc se nepredepise, po srazce ano. -/
theorem assessment_boundaries :
    assessedTax false 50001 200 = 0 ∧ assessedTax false 50001 201 = 201 ∧
    assessedTax false 50000 201 = 0 ∧ assessedTax true 50000 200 = 200 := by decide +kernel

end CzLaw.Zdp.Dpfo
