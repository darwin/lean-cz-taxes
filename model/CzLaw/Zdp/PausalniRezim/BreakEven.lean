import CzLaw.Zdp.PausalniRezim.Model
import CzLaw.Zdp.Dpfo.Theorems
import CzLaw.ZdravotniPojistne.Osvc.Theorems
import CzLaw.SocialniPojistne.Osvc.Theorems

namespace CzLaw.Zdp.PausalniRezim

open Dpfo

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
    ordinaryLevy r z x = netAt r (pos (tax16 p2026 (roundDown100 (pos z)) - credits35ba x)) (childBenefit x) +
      ZdravotniPojistne.Osvc.premiumFor p2026 12 z + SocialniPojistne.Osvc.premiumFor p2026 .main 12 z := by
  let t := soleTrader r z x
  have hp : partial7 t = (z : Rat) := by
    change (0 + (r : Rat) + 0 + 0) - (((r - z : Int) : Rat) + 0) + ((0 : Int) : Rat) = _
    simp only [Rat.intCast_sub]
    grind
  have hb : taxBase t = (pos z : Rat) := by
    rw [taxBase, hp, show partial8 t = 0 by rfl, show partial9 t = 0 by change partial9 {} = 0; decide +kernel,
      show partial10 t = 0 by change partial10 {} = 0; decide +kernel]
    change (0 : Rat) + max ((z : Rat) + 0 + 0 + 0) 0 = _
    by_cases h : 0 ≤ z
    · have := Rat.intCast_nonneg.mpr h
      rw [show pos z = z by unfold pos; omega]
      grind
    · have := Rat.intCast_nonpos.mpr (show z ≤ 0 by omega)
      rw [show pos z = 0 by unfold pos; omega]
      grind
  have hn := Rat.intCast_nonneg.mpr (pos_nonneg z)
  have noDed : deductions t = 0 := by
    change min (taxBase t) (giftDeduction (taxBase t) 0 + 0 + 0) = 0
    rw [hb, giftDeduction_zero hn]
    grind
  have hr : reducedBase t = roundDown100 (pos z) := by
    rw [reducedBase, show baseAfterLoss t = taxBase t by rfl, noDed, hb, show ((pos z : Rat) - 0) = (pos z : Rat) by grind, Rat.floor_intCast]
  have hi : taxableIncome t = (r : Rat) := by
    rw [taxableIncome, show otherTaxableIncome t = 0 by change otherTaxableIncome {} = 0; decide +kernel,
      show pos t.employment = 0 by rfl, show t.selfEmployed.income = r by change 0 + (r : Rat) + 0 + 0 = _; grind]
    grind
  have hbi : bonusIncome t = (pos r : Rat) := by
    change 0 + max (0 + (r : Rat) + 0 + 0) 0 = (max r 0 : Int)
    by_cases h : 0 ≤ r
    · have hq := Rat.intCast_nonneg.mpr h
      rw [show max r 0 = r by omega]
      grind
    · have hq := Rat.intCast_nonpos.mpr (show r ≤ 0 by omega)
      rw [show max r 0 = 0 by omega]
      grind
  change (Dpfo.compute p2026 t).annualNet + ZdravotniPojistne.Osvc.premiumFor p2026 12 (partial7 t) +
    SocialniPojistne.Osvc.premiumFor p2026 .main 12 (partial7 t) = _
  simp only [Dpfo.compute, Dpfo.dueTax, incomeTax, solidarity, cappedBonus, show p2026.superGross = false by rfl, show (0 : Rat).ceil = 0 by decide, Int.add_zero,
    Bool.false_eq_true, ite_false, hr, hp, hi, hbi, Rat.intCast_le_intCast]
  rfl

private theorem netAt_mono (r c : Int) {a b : Int} (h : a ≤ b) : netAt r a c ≤ netAt r b c := by
  simp only [netAt, assessedTax, show ¬ p2026.period.year < 2023 by decide, Bool.false_eq_true, ite_false, unassessedTaxLimit, bonusMin]
  grind

/-- Pri stejnych prijmech a rodinnych udajich jsou celkove odvody neklesajici v zisku. -/
theorem ordinaryLevy_mono (r : Int) (x : Personal) {z z' : Int} (h : z ≤ z') :
    ordinaryLevy r z x ≤ ordinaryLevy r z' x := by
  rw [ordinaryLevy_eq, ordinaryLevy_eq]
  have ht := tax16_mono p2026 (roundDown100_mono (show pos z ≤ pos z' by unfold pos; omega))
  have hd := netAt_mono r (childBenefit x) (show pos (tax16 p2026 (roundDown100 (pos z)) - credits35ba x) ≤
      pos (tax16 p2026 (roundDown100 (pos z')) - credits35ba x) by
    unfold pos at *; omega)
  have hz := Rat.intCast_le_intCast.mpr h
  have hh := ZdravotniPojistne.Osvc.premiumFor_mono p2026 12 hz
  have hs := SocialniPojistne.Osvc.premiumFor_mono p2026 .main 12 hz
  omega

private theorem netAt_step (r c : Int) {a b : Int} (h : a ≤ b) (_ : 0 ≤ a) (_ : 0 ≤ c) :
    netAt r b c - netAt r a c ≤ (b - a) + 200 := by
  simp only [netAt, assessedTax, show ¬ p2026.period.year < 2023 by decide, Bool.false_eq_true, ite_false, unassessedTaxLimit, bonusMin]
  grind

/-- Vsechny odvody hlavni zivnosti rostou se ziskem nejvys o 45,81 Kc na stokorunu, k tomu skoky do 226,10 Kc:
dan do 200 Kc se podle § 38b nepredepise a zaklady i pojistne se zaokrouhluji. Plati pro jakekoli slevy a deti. -/
theorem ordinaryLevy_step (r : Int) (x : Personal) {z z' : Int} (h : z ≤ z') (h0 : 0 ≤ z) :
    ordinaryLevy r z' x - ordinaryLevy r z x ≤ (4581 * (z' - z) + 2261000) / 10000 := by
  rw [ordinaryLevy_eq, ordinaryLevy_eq]
  have hz := Rat.intCast_le_intCast.mpr h
  have ht := tax16_marginal p2026 (roundDown100_mono (show pos z ≤ pos z' by unfold pos; omega))
  have hm := tax16_mono p2026 (roundDown100_mono (show pos z ≤ pos z' by unfold pos; omega))
  have hd := netAt_step r (childBenefit x) (show pos (tax16 p2026 (roundDown100 (pos z)) - credits35ba x) ≤
      pos (tax16 p2026 (roundDown100 (pos z')) - credits35ba x) by unfold pos at *; omega) (pos_nonneg _) (childBenefit_nonneg x)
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

/-- Zisk vyssi aspon o 418 Kc nikdy nenecha hlavni zivnosti mene penez, at ma jakekoli slevy a deti. -/
theorem more_profit_pays (r : Int) (x : Personal) {z z' : Int} (h0 : 0 ≤ z) (h : z + 418 ≤ z') :
    z - ordinaryLevy r z x ≤ z' - ordinaryLevy r z' x := by
  have := ordinaryLevy_step r x (show z ≤ z' by omega) h0
  omega

/-- Mensi zvyseni se vyplatit nemusi. Koruna navic zvedne dan z nuly na 210 Kc a ani dalsich 238 Kc to nevyrovna. -/
theorem small_profit_loses :
    let kept (z : Int) := z - ordinaryLevy 1000000 z {}
    kept 207000 = kept 206999 - 209 ∧ kept 207238 = kept 206999 - 1 ∧ kept 207239 = kept 206999 := by decide +kernel

/-- Srovnavaci castka za cely rok 2026 pri naroku na dane pasmo. -/
def bandCost (b : Band) (paid : Bool) : Int :=
  if paid then advancesTotal p2026 b 12 else annualAmount p2026 b 12

/-- Nad hranici pro danovy bonus vyse trzeb pri stejnem zisku odvody nemeni. -/
theorem sufficient_income {r : Int} (h : 134400 ≤ r) (z : Int) (x : Personal) :
    ordinaryLevy r z x = ordinaryLevy 134400 z x := by
  rw [ordinaryLevy_eq, ordinaryLevy_eq]
  simp only [netAt, assessedTax, show ¬ p2026.period.year < 2023 by decide, Bool.false_eq_true, ite_false, unassessedIncomeLimit,
    show bonusIncomeThreshold p2026 = 134400 by decide +kernel,
    show 134400 ≤ pos r by unfold pos; omega, show 134400 ≤ pos 134400 by decide,
    Rat.intCast_le_intCast, show ¬ r ≤ 50000 by omega, show ¬ (134400 : Int) ≤ 50000 by decide, true_and, or_false]

private theorem levy_cut (b : Band) (paid : Bool) (x : Personal) (k : Int)
    (hc : 30840 ≤ credits35ba x) (hk : 134400 < k)
    (below : ordinaryLevy 134400 (k - 1) x ≤ bandCost b paid)
    (above : bandCost b paid < ordinaryLevy 134400 k x)
    (r z : Int) (expenses : z ≤ r) :
    bandCost b paid < ordinaryLevy r z x ↔ k ≤ z := by
  by_cases hi : 134400 ≤ r
  · rw [sufficient_income hi]
    constructor
    · intro h
      by_cases hkz : k ≤ z
      · exact hkz
      have := ordinaryLevy_mono 134400 x (show z ≤ k - 1 by omega)
      omega
    · intro h
      have := ordinaryLevy_mono 134400 x h
      omega
  · have hm := ordinaryLevy_mono r x (show z ≤ 134400 by omega)
    have cheap : ordinaryLevy r 134400 x ≤ bandCost b paid := by
      rw [ordinaryLevy_eq]
      have ht : tax16 p2026 (roundDown100 (pos 134400)) = 20160 := by decide +kernel
      rw [ht, show pos (20160 - credits35ba x) = 0 by unfold pos; omega]
      have hn := childBenefit_nonneg x
      have hall : netAt r 0 (childBenefit x) = 0 := by
        simp only [netAt, assessedTax, show ¬ p2026.period.year < 2023 by decide, Bool.false_eq_true, ite_false, unassessedTaxLimit,
          show min (childBenefit x) 0 = 0 by omega,
          show bonusIncomeThreshold p2026 = 134400 by decide +kernel,
          show ¬ 134400 ≤ pos r by unfold pos; omega, false_and, Int.sub_zero]
        omega
      rw [hall]
      cases b <;> cases paid <;> decide +kernel
    omega

/-- Pocet deti uplatnenych po cely rok jednim rodicem v poradi od prvniho. -/
inductive Children where
  | none | one | two | three
  deriving DecidableEq

def family (spouse : Bool) (n : Children) : Personal :=
  { claimSpouse := spouse, children := kids (match n with
    | .none => [] | .one => [false] | .two => [false, false] | .three => [false, false, false]) }

private def byBand (b : Band) (first second third : Int) : Int :=
  match b with | .first => first | .second => second | .third => third

/-- Prvni celokorunovy zisk s nizsimi odvody v danem pasmu v roce 2026.
Pri paid = true se srovnava dvanact radne zaplacenych zaloh, jinak rocni castka modelu. -/
def breakEven2026 (spouse : Bool) (n : Children) (b : Band) (paid : Bool) : Int :=
  match spouse, n with
  | false, .none  => if paid then byBand b 273800 613019 942900 else byBand b 273700 613001 942900
  | false, .one   => if paid then byBand b 374526 653237 983106 else byBand b 374500 653219 983100
  | false, .two   => if paid then byBand b 446400 712291 1042161 else byBand b 446344 712273 1042149
  | false, .three => if paid then byBand b 536015 785900 1115800 else byBand b 536000 785900 1115800
  | true, .none   => if paid then byBand b 405573 678712 1008600 else byBand b 405500 678700 1008600
  | true, .one    => if paid then byBand b 454500 718934 1048801 else byBand b 454470 718917 1048800
  | true, .two    => if paid then byBand b 526395 777986 1107852 else byBand b 526300 777970 1107846
  | true, .three  => if paid then byBand b 610928 851600 1181500 else byBand b 610900 851600 1181497

set_option maxHeartbeats 2000000 in
/-- Pasmo je prisne vyhodnejsi prave od uvedeneho zisku. Plati pro libovolne skutecne
nezaporne vydaje a pro kazdou z uvedenych kombinaci celorocnich rodinnych slev. -/
theorem flat_cheaper_iff (spouse : Bool) (n : Children) (b : Band) (paid : Bool)
    (r z : Int) (expenses : z ≤ r) :
    bandCost b paid < ordinaryLevy r z (family spouse n) ↔ breakEven2026 spouse n b paid ≤ z := by
  apply levy_cut b paid _ _ _ _ _ _ r z expenses
  · cases spouse <;> cases n <;> decide +kernel
  all_goals cases spouse <;> cases n <;> cases b <;> cases paid <;> decide +kernel

/-- Ve druhem pasmu ma rocni srovnani na posledni korune pred hranici shodu. -/
theorem second_band_tie : ordinaryLevy 1500000 613000 {} = annualAmount p2026 .second 12 := by decide +kernel

/-- Prvni pasmo pri prijmech 1,5 mil. Kc v rocnim srovnani se skutecnymi vydaji. -/
theorem first_band_expenses (expenses : Int) (h : 0 ≤ expenses) :
    annualAmount p2026 .first 12 < ordinaryLevy 1500000 (1500000 - expenses) {} ↔ expenses ≤ 1226300 := by
  have hc := flat_cheaper_iff false .none .first false 1500000 (1500000 - expenses) (by omega)
  change _ < _ ↔ _ at hc
  change annualAmount p2026 .first 12 < ordinaryLevy 1500000 (1500000 - expenses) {} ↔ 273700 ≤ 1500000 - expenses at hc
  omega

/-- Pri 60% vydajovem pausalu se prvni pasmo v rocnim srovnani poprve vyplati mezi
684249 a 684250 Kc prijmu. Vydaje zustavaji presnym zlomkem koruny. -/
theorem trade_flat_boundary :
    let levy := fun r : Int =>
      let t : Taxpayer := { selfEmployed := { trade := r } }
      (Dpfo.compute p2026 t).annualNet + ZdravotniPojistne.Osvc.premium p2026 12 t +
        SocialniPojistne.Osvc.premium p2026 .main 12 t
    levy 684249 ≤ bandCost .first false ∧ bandCost .first false < levy 684250 := by decide +kernel

end CzLaw.Zdp.PausalniRezim
