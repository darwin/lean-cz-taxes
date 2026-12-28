import CzLaw.Zdp.PausalniRezim.Levies

/-!
# CzLaw.Zdp.PausalniRezim.BreakEven — hranice vyhodnosti pri skutecnych vydajich v roce 2026
-/

namespace CzLaw.Zdp.PausalniRezim

open Dpfo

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
    (hc : 30840 ≤ personalCredits x) (hk : 134400 < k)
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
      rw [ht, show pos (20160 - personalCredits x) = 0 by unfold pos; omega]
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
