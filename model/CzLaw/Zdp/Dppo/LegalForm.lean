import CzLaw.Comparison
import CzLaw.Zdp.Dppo.Model
import CzLaw.Zdp.PausalniRezim.BreakEven

/-! Srovnani odvodu ze stejneho rocniho zisku 2026 v zivnosti a ve firme s jedinym spolecnikem. -/

namespace CzLaw.Zdp.Dppo
open CzLaw.Zdp.Dpfo CzLaw.Zdp.PausalniRezim

/-- Dan firmy, srazka z podilu a zdravotni pojistne spolecnika, ktery si bez mzdy vyplati cely zisk po zdaneni.
-- MODEL: [company.form] srovnani nezahrnuje naklady na zalozeni, ucetnictvi a vyplatu podilu ani jine prijmy spolecnika. -/
def companyLevy (profit : Int) : Int := profit - netAfterCoverage p2026 profit 12 0 {} false

/-- Odvody firmy tvori dan, srazka a pojistne osoby bez zdanitelnych prijmu za cely rok. -/
theorem companyLevy_eq {z : Int} (h : 0 ≤ z) :
    companyLevy z = corporateTax z + dividendWithholding (z - corporateTax z) + uncoveredPremium p2026 0 := by
  have tax : (Dpfo.compute p2026 {}).annualNet = 0 := by decide +kernel
  have company : (assess z {} .tax2026).tax = corporateTax z := unchanged z .tax2026
  have small : corporateTax z ≤ z := by
    simp only [corporateTax, corporateBase, corporateRate, corporateRounding, pos]
    omega
  change z - ((0 - 0 - 0 - (Dpfo.compute p2026 {}).annualNet +
    (distribution (z - 0 - (assess (z - 0) {} .tax2026).tax) {} true).dividend -
    dividendWithholding (distribution (z - 0 - (assess (z - 0) {} .tax2026).tax) {} true).dividend) - uncoveredPremium p2026 0) = _
  simp only [tax, Int.sub_zero, company, distribution, Option.getD_none, ite_true, Int.min_self, show pos (z - corporateTax z) = z - corporateTax z by unfold pos; omega]
  omega

theorem companyLevy_mono {x y : Int} (h : x ≤ y) (lo : 0 ≤ x) : companyLevy x ≤ companyLevy y := by
  rw [companyLevy_eq lo, companyLevy_eq (by omega)]
  simp only [corporateTax, corporateBase, dividendWithholding, corporateRate, corporateRounding, dividendRate, pos]
  omega

/-- Bezne odvody zivnosti rozepsane bez celeho danoveho priznani. Jadro je spocita petkrat rychleji. -/
private def trader (z : Int) : Int :=
  netAt 134400 (pos (tax16 p2026 (roundDown100 (pos z)) - personalCredits {})) (childBenefit {}) +
    ZdravotniPojistne.Osvc.premiumFor p2026 12 z + SocialniPojistne.Osvc.premiumFor p2026 .main 12 z

private theorem trader_eq (z : Int) : ordinaryLevy 134400 z {} = trader z := ordinaryLevy_eq 134400 z {}

/-- Pri kterem zisku ma nizsi odvody firma a pri kterem zivnost. Zivnost je hlavni cinnost po cely rok se skutecnymi
vydaji, zakladni slevou a prijmy aspon 134 400 Kc. Plati pro kazdou korunu uvedenych rozsahu. -/
theorem legal_form_2026 {receipts z : Int} (income : 134400 ≤ receipts) :
    (0 ≤ z → z ≤ 193209 → companyLevy z < ordinaryLevy receipts z {}) ∧
    (193217 ≤ z → z ≤ 1350770 → ordinaryLevy receipts z {} < companyLevy z) ∧
    (1353100 ≤ z → z ≤ 15424999 → companyLevy z < ordinaryLevy receipts z {}) ∧
    (15429964 ≤ z → z ≤ 100000000 → ordinaryLevy receipts z {} < companyLevy z) := by
  rw [sufficient_income income, trader_eq]
  let company (z : Int) := companyLevy (max z 0)
  have hc : ∀ {x y}, x ≤ y → company x ≤ company y := fun h => companyLevy_mono (by omega) (by omega)
  have ht : ∀ {x y}, x ≤ y → trader x ≤ trader y := fun h => by
    rw [← trader_eq, ← trader_eq]
    exact ordinaryLevy_mono 134400 {} h
  have same (h : 0 ≤ z) : companyLevy z = company z := by simp only [company, show max z 0 = z by omega]
  refine ⟨fun lo hi => ?_, fun lo hi => ?_, fun lo hi => ?_, fun lo hi => ?_⟩ <;> rw [same (by omega)]
  · exact lower_sound hc ht (n := 24) (by decide +kernel) lo hi
  · exact lower_sound ht hc (n := 24) (by decide +kernel) lo hi
  · exact lower_sound hc ht (n := 24) (by decide +kernel) lo hi
  · exact lower_sound ht hc (n := 27) (by decide +kernel) lo hi

/-- Rozsahy nejdou rozsirit ani o korunu. V mezerach mezi nimi se poradi kvuli zaokrouhlovani zakladu dane strida. -/
theorem legal_form_edges :
    let trader (z : Int) := ordinaryLevy 134400 z {}
    trader 193210 = companyLevy 193210 ∧ trader 193216 = companyLevy 193216 ∧
    trader 1350771 = companyLevy 1350771 ∧ trader 1353099 < companyLevy 1353099 ∧
    trader 15425000 < companyLevy 15425000 ∧ trader 15429963 = companyLevy 15429963 := by decide +kernel

end CzLaw.Zdp.Dppo
