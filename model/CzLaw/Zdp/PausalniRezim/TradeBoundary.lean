import CzLaw.Zdp.PausalniRezim.Levies

/-!
# CzLaw.Zdp.PausalniRezim.TradeBoundary — hranice vyhodnosti prvniho pasma pri vydajich procentem
-/

namespace CzLaw.Zdp.PausalniRezim

open Dpfo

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
