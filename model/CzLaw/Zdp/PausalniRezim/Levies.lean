import CzLaw.Zdp.PausalniRezim.Model
import CzLaw.Zdp.Dpfo.Properties
import CzLaw.ZdravotniPojistne.Osvc.Theorems
import CzLaw.SocialniPojistne.Osvc.Theorems

/-!
# CzLaw.Zdp.PausalniRezim.Levies — bezne odvody zivnostnika pro porovnani s pausalni dani

Pri skutecnych vydajich menime zisk a drzime trzby pevne. Pri vydajich procentem se zisk meni
s trzbami. V obou pripadech vstupuje do dane i obou pojistnych tentyz dilci zaklad § 7.
-/

namespace CzLaw.Zdp.PausalniRezim

open Dpfo

/-- Jen samostatna cinnost, bez ztrat minulych let a odpoctu. Zisk muze byt zaporny i zlomkovy. -/
private theorem trader_bases (p : Params) (s : SelfEmployed) (x : Personal) :
    let t : Taxpayer := { selfEmployed := s, personal := x }
    reducedBase t p = roundDown100 (max (partial7 t) 0).floor ∧
    taxableIncome t p = s.income := by
  let t : Taxpayer := { selfEmployed := s, personal := x }
  have base : taxBase t p = max (partial7 t) 0 := by
    rw [taxBase, show partial8 t = 0 by rfl, show partial9 t = 0 by change partial9 {} = 0; decide +kernel,
      show partial10 t p = 0 from partial10_empty p]
    change (0 : Rat) + max (partial7 t + 0 + 0 + 0) 0 = _
    simp only [Rat.add_zero, Rat.zero_add]
  constructor
  · change reducedBase t p = _
    rw [reducedBase, show baseAfterLoss t p = taxBase t p by rfl, deductions_empty t p rfl rfl, base,
      show ∀ z : Rat, z - 0 = z by grind]
  · change taxableIncome t p = _
    rw [taxableIncome, show otherTaxableIncome t p = 0 from otherTaxableIncome_empty p]
    change (0 : Rat) + s.income + 0 = s.income
    rw [Rat.add_zero, Rat.zero_add]

/-! ## Skutecne vydaje a pevne trzby -/

private theorem cast_pos (z : Int) : max (z : Rat) 0 = (pos z : Rat) := by
  by_cases h : 0 ≤ z
  · have := Rat.intCast_nonneg.mpr h
    rw [show pos z = z by unfold pos; omega]
    grind
  · have := Rat.intCast_nonpos.mpr (show z ≤ 0 by omega)
    rw [show pos z = 0 by unfold pos; omega]
    grind

/-- Celorocni hlavni zivnost se skutecnymi vydaji, bez odpoctu a ostatnich prijmu. -/
def soleTrader (receipts profit : Int) (x : Personal) : Taxpayer :=
  { selfEmployed := { trade := receipts, mode := .actual, actualExpenses := receipts - profit }, personal := x }

/-- Dan a obe pojistna ze skutecneho vysledku bezneho priznani a prehledu. -/
def ordinaryLevy (receipts profit : Int) (x : Personal) : Int :=
  let t := soleTrader receipts profit x
  (Dpfo.compute p2026 t).annualNet + ZdravotniPojistne.Osvc.premium p2026 12 t +
    SocialniPojistne.Osvc.premium p2026 .main 12 t

/-- Dan po bonusu z dane po slevach a ze zvyhodneni na deti pri danych prijmech. -/
def netAt (income after benefit : Int) : Int :=
  let credit := min benefit after
  let raw := benefit - credit
  assessedTax false income (after - credit) -
    (if bonusIncomeThreshold p2026 ≤ pos income ∧ bonusMin ≤ raw then raw else 0)

/-- Bezne odvody rozepsane bez celeho priznani: dan po slevach a obe pojistna ze stejneho zisku. -/
theorem ordinaryLevy_eq (r z : Int) (x : Personal) :
    ordinaryLevy r z x = netAt r (pos (tax16 p2026 (roundDown100 (pos z)) - personalCredits x)) (childBenefit x) +
      ZdravotniPojistne.Osvc.premiumFor p2026 12 z + SocialniPojistne.Osvc.premiumFor p2026 .main 12 z := by
  let t := soleTrader r z x
  have hp : partial7 t = (z : Rat) := by
    change (0 + (r : Rat) + 0 + 0) - (((r - z : Int) : Rat) + 0) + ((0 : Int) : Rat) = _
    simp only [Rat.intCast_sub]
    grind
  have ⟨base, income⟩ := trader_bases p2026 t.selfEmployed x
  have receipts : t.selfEmployed.income = r := by
    simp only [t, soleTrader, SelfEmployed.income, Rat.zero_add, Rat.add_zero]
  have hr : reducedBase t = roundDown100 (pos z) := by
    rw [show reducedBase t = roundDown100 (max (partial7 t) 0).floor from base, hp, cast_pos, Rat.floor_intCast]
  have hi : taxableIncome t = (r : Rat) := income.trans receipts
  have hbi : bonusIncome t = (pos r : Rat) := by
    rw [bonusIncome, receipts, cast_pos]
    exact Rat.zero_add _
  change (Dpfo.compute p2026 t).annualNet + ZdravotniPojistne.Osvc.premiumFor p2026 12 (partial7 t) +
    SocialniPojistne.Osvc.premiumFor p2026 .main 12 (partial7 t) = _
  simp only [Dpfo.compute, Dpfo.dueTax, incomeTax, solidarity, cappedBonus, show p2026.superGross = false by rfl, show (0 : Rat).ceil = 0 by decide, Int.add_zero,
    Bool.false_eq_true, ite_false, hr, hp, hi, hbi, credits35ba_personal p2026 t rfl, Rat.intCast_le_intCast]
  rfl

/-- Pri pevnych slevach a prijmech prida k rustu dane nejvyse skok pri predepsani male dane. -/
private theorem netAt_bounds (r : Int) (x : Personal) {a b : Int} (h : a ≤ b) :
    let lower := netAt r (pos (a - personalCredits x)) (childBenefit x)
    let upper := netAt r (pos (b - personalCredits x)) (childBenefit x)
    lower ≤ upper ∧ upper - lower ≤ (b - a) + 200 := by
  have children := childBenefit_nonneg x
  simp only [netAt, pos, assessedTax, show ¬ p2026.period.year < 2023 by decide,
    Bool.false_eq_true, ite_false, unassessedTaxLimit, bonusMin]
  grind

/-- Pri stejnych prijmech a rodinnych udajich jsou celkove odvody neklesajici v zisku. -/
theorem ordinaryLevy_mono (r : Int) (x : Personal) {z z' : Int} (h : z ≤ z') :
    ordinaryLevy r z x ≤ ordinaryLevy r z' x := by
  rw [ordinaryLevy_eq, ordinaryLevy_eq]
  have ht := tax16_mono p2026 (roundDown100_mono (pos_mono h))
  have hd := (netAt_bounds r x ht).1
  have hz := Rat.intCast_le_intCast.mpr h
  have hh := ZdravotniPojistne.Osvc.premiumFor_mono p2026 12 hz
  have hs := SocialniPojistne.Osvc.premiumFor_mono p2026 .main 12 hz
  omega

/-- Vsechny odvody hlavni zivnosti rostou se ziskem nejvys o 45,81 Kc na stokorunu, k tomu skoky do 226,10 Kc:
dan do 200 Kc se podle § 38b nepredepise a zaklady i pojistne se zaokrouhluji. Plati pro jakekoli slevy a deti. -/
theorem ordinaryLevy_step (r : Int) (x : Personal) {z z' : Int} (h : z ≤ z') (h0 : 0 ≤ z) :
    ordinaryLevy r z' x - ordinaryLevy r z x ≤ (4581 * (z' - z) + 2261000) / 10000 := by
  rw [ordinaryLevy_eq, ordinaryLevy_eq]
  have hz := Rat.intCast_le_intCast.mpr h
  have bases := roundDown100_mono (pos_mono h)
  have ht := tax16_marginal p2026 bases
  have hd := (netAt_bounds r x (tax16_mono p2026 bases)).2
  have hh : ZdravotniPojistne.Osvc.premiumFor p2026 12 z' - ZdravotniPojistne.Osvc.premiumFor p2026 12 z ≤ (675 * (z' - z) + 9999) / 10000 := by
    refine Int.le_trans (ZdravotniPojistne.Osvc.premiumFor_marginal p2026 12 hz) ?_
    apply Rat.ceil_le_iff.mpr
    have := Rat.intCast_le_intCast.mpr (show 675 * (z' - z) ≤ 10000 * ((675 * (z' - z) + 9999) / 10000) by omega)
    simp only [Rat.intCast_mul] at this
    simp only [percent, ZdravotniPojistne.Osvc.ratePct, ZdravotniPojistne.Osvc.assessmentBase, ZdravotniPojistne.Osvc.baseSharePct]
    simp only [Rat.intCast_sub] at this ⊢
    grind
  have hs : SocialniPojistne.Osvc.premiumFor p2026 .main 12 z' - SocialniPojistne.Osvc.premiumFor p2026 .main 12 z ≤
      (292 * ((55 * (z' - z) + 99) / 100) + 999) / 1000 := by
    refine Int.le_trans (SocialniPojistne.Osvc.premiumFor_marginal hz (SocialniPojistne.Osvc.participates_main p2026 12 z)) ?_
    have base : (SocialniPojistne.Osvc.assessmentBase p2026 ((z' : Rat) - z)).ceil ≤ (55 * (z' - z) + 99) / 100 := by
      apply Rat.ceil_le_iff.mpr
      have := Rat.intCast_le_intCast.mpr (show 55 * (z' - z) ≤ 100 * ((55 * (z' - z) + 99) / 100) by omega)
      simp only [Rat.intCast_mul] at this
      simp only [SocialniPojistne.Osvc.assessmentBase, percent, SocialniPojistne.Osvc.baseSharePct, show p2026.wageYear = .y2026 by rfl]
      simp only [Rat.intCast_sub] at this ⊢
      grind
    generalize (SocialniPojistne.Osvc.assessmentBase p2026 ((z' : Rat) - z)).ceil = k at base ⊢
    generalize (55 * (z' - z) + 99) / 100 = q at base ⊢
    apply Rat.ceil_le_iff.mpr
    have := Rat.intCast_le_intCast.mpr (show 292 * k ≤ 1000 * ((292 * q + 999) / 1000) by omega)
    simp only [Rat.intCast_mul] at this
    simp only [percent, SocialniPojistne.Osvc.ratePct]
    grind
  unfold roundDown100 pos at *
  omega

/-! ## Vydaje procentem z trzeb -/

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

private theorem trade_levy_eq (p : Params) (valid : p.superGross = false) (r : Int) (lo : 0 ≤ r) (hi : r ≤ firstBandFlatRateLimit) :
    let z := (r : Rat) * 2 / 5
    tradeLevy p r = assessedTax false r (pos (tax16 p (roundDown100 z.floor) - (taxpayerCredit p))) p +
      ZdravotniPojistne.Osvc.premiumFor p 12 z + SocialniPojistne.Osvc.premiumFor p .main 12 z := by
  let t := tradeProfile r
  let z := (r : Rat) * 2 / 5
  have hz : 0 ≤ z := by have := Rat.intCast_nonneg.mpr lo; dsimp [z]; grind
  have hp : partial7 t = z := trade_base lo hi
  have ⟨base, gross⟩ := trader_bases p t.selfEmployed {}
  have rb : reducedBase t p = roundDown100 z.floor := by
    rw [show reducedBase t p = roundDown100 (max (partial7 t) 0).floor from base, hp, show max z 0 = z by grind]
  have income : taxableIncome t p = (r : Rat) := by
    refine gross.trans ?_
    simp only [t, tradeProfile, SelfEmployed.income, Rat.zero_add, Rat.add_zero]
  change (Dpfo.compute p t).annualNet + ZdravotniPojistne.Osvc.premiumFor p 12 (ZdravotniPojistne.Osvc.incomeBase p t) +
    SocialniPojistne.Osvc.premiumFor p .main 12 (partial7 t) = _
  rw [ZdravotniPojistne.Osvc.incomeBase_eq_partial7 p t rfl]
  have credits : credits35ba p t = taxpayerCredit p := credits35ba_empty p t rfl
  have children : childBenefit t.personal = 0 := by rfl
  have positive := pos_nonneg (tax16 p (roundDown100 z.floor) - (taxpayerCredit p))
  simp only [Dpfo.compute, Dpfo.dueTax, incomeTax, solidarity, valid, Bool.false_eq_true, ite_false,
    show (0 : Rat).ceil = 0 by decide, Int.add_zero, cappedBonus, hp, rb, credits, children, income, show t.withheld = false by rfl,
    show min 0 (pos (tax16 p (roundDown100 z.floor) - (taxpayerCredit p))) = 0 by omega, Int.sub_zero]
  simp [bonusMin, z]

/-- Monotonie celkovych odvodu v trzbach vcetne zlomkovych vydaju, uvnitr celeho prvniho pasma. -/
theorem tradeLevy_mono (p : Params) (valid : p.superGross = false) {a b : Int} (lower : 0 ≤ a) (h : a ≤ b) (upper : b ≤ firstBandFlatRateLimit) :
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

end CzLaw.Zdp.PausalniRezim
