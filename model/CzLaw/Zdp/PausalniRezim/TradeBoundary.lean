import CzLaw.Zdp.PausalniRezim.BreakEven

namespace CzLaw.Zdp.PausalniRezim

open Dpfo

/-- Cele rocni trzby bezne hlavni zivnosti se 60% vydaji, bez dalsich prijmu, deti a odpoctu. -/
def tradeProfile (receipts : Int) : Taxpayer := { selfEmployed := { trade := receipts } }

def tradeLevy (p : Params) (receipts : Int) : Int :=
  let t := tradeProfile receipts
  (Dpfo.compute p t).annualNet + ZdravotniPojistne.Osvc.premium p 12 t + SocialniPojistne.Osvc.premium p .main 12 t

private theorem trade_base {r : Int} (lo : 0 ≤ r) (hi : r ≤ firstBandFlatRateLimit) :
    partial7 (tradeProfile r) = (r : Rat) * 2 / 5 := by
  have lower := Rat.intCast_nonneg.mpr lo
  have upper := Rat.intCast_le_intCast.mpr hi
  change (r : Rat) ≤ 1500000 at upper
  change (0 + (r : Rat) + 0 + 0) - ((min (percent flatCraftPct 0) flatCraftCap + min (percent 60 (r : Rat)) 1200000 +
    min (percent flatBizRentPct 0) flatBizRentCap + min (percent flatOtherPct 0) flatOtherCap) + 0) + ((0 : Int) : Rat) = _
  rw [show min (percent flatCraftPct 0) flatCraftCap = 0 by decide +kernel,
    show min (percent flatBizRentPct 0) flatBizRentCap = 0 by decide +kernel,
    show min (percent flatOtherPct 0) flatOtherCap = 0 by decide +kernel]
  simp only [percent]
  grind

private theorem trade_levy_eq (p : Params) [p.Enacted] (valid : p.superGross = false) (r : Int) (lo : 0 ≤ r) (hi : r ≤ firstBandFlatRateLimit) :
    let z := (r : Rat) * 2 / 5
    tradeLevy p r = assessedTax false r (pos (tax16 p (roundDown100 z.floor) - (taxpayerCredit p))) p +
      ZdravotniPojistne.Osvc.premiumFor p 12 z + SocialniPojistne.Osvc.premiumFor p .main 12 z := by
  let t := tradeProfile r
  let z := (r : Rat) * 2 / 5
  have hz : 0 ≤ z := by have := Rat.intCast_nonneg.mpr lo; dsimp [z]; grind
  have hp : partial7 t = z := trade_base lo hi
  have hb : taxBase t p = z := by
    rw [taxBase, hp, show partial8 t = 0 by rfl, show partial9 t = 0 by change partial9 {} = 0; decide +kernel,
      show partial10 t p = 0 by change partial10 {} p = 0; enacted_cases p <;> decide +kernel]
    change (0 : Rat) + max (z + 0 + 0 + 0) 0 = z
    grind
  have nd : deductions t p = 0 := by
    have ns : t.deductions.savings p = 0 := by unfold Deductions.savings; split <;> rfl
    rw [deductions, ns]
    change min (taxBase t p) (giftDeduction (taxBase t p) 0 p + 0 + 0) = 0
    rw [hb]
    enacted_cases p <;> simp only [giftDeduction, giftMinPct, giftMinAmount, giftMaxPct2020, giftMaxPct2021, giftMaxPct2022, giftMaxPct2023, giftMaxPct2024, giftMaxPct2025, giftMaxPct2026, giftMaxPct2027] <;> grind
  have rb : reducedBase t p = roundDown100 z.floor := by
    rw [reducedBase, show baseAfterLoss t p = taxBase t p by rfl, nd, hb, show z - 0 = z by grind]
  have income : taxableIncome t p = (r : Rat) := by
    rw [taxableIncome, show otherTaxableIncome t p = 0 by change otherTaxableIncome {} p = 0; enacted_cases p <;> decide +kernel]
    change (0 : Rat) + (0 + (r : Rat) + 0 + 0) + 0 = r
    grind
  change (Dpfo.compute p t).annualNet + ZdravotniPojistne.Osvc.premiumFor p 12 (ZdravotniPojistne.Osvc.incomeBase p t) +
    SocialniPojistne.Osvc.premiumFor p .main 12 (partial7 t) = _
  rw [ZdravotniPojistne.Osvc.incomeBase_eq_partial7 p t rfl]
  have credits : credits35ba t.personal p = (taxpayerCredit p) := by
    change credits35ba {} p = (taxpayerCredit p); enacted_cases p <;> decide +kernel
  have children : childBenefit t.personal = 0 := by rfl
  have positive := pos_nonneg (tax16 p (roundDown100 z.floor) - (taxpayerCredit p))
  simp only [Dpfo.compute, Dpfo.dueTax, incomeTax, solidarity, valid, Bool.false_eq_true, ite_false,
    show (0 : Rat).ceil = 0 by decide, Int.add_zero, cappedBonus, hp, rb, credits, children, income, show t.withheld = false by rfl,
    show min 0 (pos (tax16 p (roundDown100 z.floor) - (taxpayerCredit p))) = 0 by omega, Int.sub_zero]
  simp [bonusMin, z]

/-- Monotonie celkovych odvodu v trzbach vcetne zlomkovych vydaju, uvnitr celeho prvniho pasma. -/
theorem tradeLevy_mono (p : Params) [p.Enacted] (valid : p.superGross = false) {a b : Int} (lower : 0 ≤ a) (h : a ≤ b) (upper : b ≤ firstBandFlatRateLimit) :
    tradeLevy p a ≤ tradeLevy p b := by
  rw [trade_levy_eq p valid a lower (by omega), trade_levy_eq p valid b (by omega) upper]
  have hq := Rat.intCast_le_intCast.mpr h
  have hz : (a : Rat) * 2 / 5 ≤ (b : Rat) * 2 / 5 := by grind
  have ht := tax16_mono p (roundDown100_mono (Rat.floor_monotone hz))
  have hm := pos_mono (Int.sub_le_sub_right ht (taxpayerCredit p))
  have hh := ZdravotniPojistne.Osvc.premiumFor_mono p 12 hz
  have hs := SocialniPojistne.Osvc.premiumFor_mono p .main 12 hz
  simp only [assessedTax, Bool.false_eq_true, ite_false, Rat.intCast_le_intCast] at *
  have := pos_nonneg (tax16 p (roundDown100 ((b : Rat) * 2 / 5).floor) - (taxpayerCredit p))
  grind

def tradeCut (p : Params) : Int := match p.period with
  | .tax2020 => 0
  | .tax2021 => 547000
  | .tax2022 => 601750
  | .tax2023 => 613750
  | .tax2024 => 649750
  | .tax2025 => 677000
  | .tax2026 => 684250
  | .tax2027 => 692500

/-- § 7a odst. 1, od roku 2023 § 2a odst. 5 pism. a): strop prvniho pasma pro samotnou zivnost s 60% vydaji. -/
def tradeMaximum (p : Params) : Int :=
  if p.period.year < 2023 then firstBandLimit else firstBandFlatRateLimit

attribute [law_rule] tradeMaximum

/-- Strop je hranice prijmu, kterou prvni pasmo dava samotne zivnosti. -/
theorem trade_maximum_is_band_limit (p : Params) {r : Int} (h : 0 < r) :
    tradeMaximum p = incomeLimit { trade := r } .first p := by
  have hr : (0 : Rat) < r := Rat.intCast_pos.mpr h
  have share (x : Rat) : percent qualifyingSharePct x = x * 0.75 := by simp only [percent, qualifyingSharePct]; grind
  have craft : mostly { trade := r } 0 = false := by simp only [mostly, share, SelfEmployed.income]; grind
  have trade : mostly { trade := r } r = true := by simp only [mostly, share, SelfEmployed.income]; grind
  unfold tradeMaximum incomeLimit
  split
  · rfl
  · simp [craft, trade, Rat.zero_add]

/-- Rocni odvody prvniho pasma jsou prisne nizsi prave od nalezene hranice, pro vsechny
celokorunove trzby v rozsahu pasma a pro vsechna vyhlasena obdobi. -/
theorem trade_flat_cheaper_iff (p : Params) [p.Enacted] (valid : p.superGross = false) (r : Int) (lo : 0 ≤ r) (hi : r ≤ tradeMaximum p) :
    annualAmount p .first 12 < tradeLevy p r ↔ tradeCut p ≤ r := by
  have hi : r ≤ firstBandFlatRateLimit := Int.le_trans hi (by enacted_cases p <;> first | contradiction | decide)
  have h0 : 0 ≤ tradeCut p - 1 := by enacted_cases p <;> first | contradiction | decide
  have h1 : tradeCut p ≤ firstBandFlatRateLimit := by enacted_cases p <;> first | contradiction | decide
  have below : tradeLevy p (tradeCut p - 1) ≤ annualAmount p .first 12 := by enacted_cases p <;> first | contradiction | decide +kernel
  have above : annualAmount p .first 12 < tradeLevy p (tradeCut p) := by enacted_cases p <;> first | contradiction | decide +kernel
  constructor
  · intro cheaper
    by_cases inside : tradeCut p ≤ r
    · exact inside
    have := tradeLevy_mono p valid lo (show r ≤ tradeCut p - 1 by omega) (by omega : tradeCut p - 1 ≤ firstBandFlatRateLimit)
    omega
  · intro inside
    have := tradeLevy_mono p valid (by omega : 0 ≤ tradeCut p) inside hi
    omega

end CzLaw.Zdp.PausalniRezim
