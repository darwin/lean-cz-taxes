import CzLaw.Dnv.Vypocet.Model

/-! Vlastnosti vypoctu dane za vypoctovy list. -/

namespace CzLaw.Dnv.Vypocet

private theorem ceil_add {x y : Rat} : (x + y).ceil ≤ x.ceil + y.ceil := by
  rw [Rat.ceil_le_iff, Rat.intCast_add]
  have hx := Rat.le_ceil (x := x)
  have hy := Rat.le_ceil (x := y)
  grind

/-- Jeden krok listu: nasobeni nezapornym cislem a zaokrouhleni na cele koruny nahoru. -/
private theorem step_nonneg {n : Int} {k : Rat} (hn : 0 ≤ n) (hk : 0 ≤ k) : 0 ≤ (n * k).ceil :=
  ceil_nonneg (Rat.mul_nonneg (by exact_mod_cast hn) hk)

private theorem step_mono {m n : Int} {k : Rat} (h : m ≤ n) (hk : 0 ≤ k) : (m * k).ceil ≤ (n * k).ceil :=
  ceil_mono (Rat.mul_le_mul_of_nonneg_right (by exact_mod_cast h) hk)

private theorem step_add {l m n : Int} {k : Rat} (h : l ≤ m + n) (hk : 0 ≤ k) :
    (l * k).ceil ≤ (m * k).ceil + (n * k).ceil := by
  refine Int.le_trans (step_mono h hk) ?_
  rw [Rat.intCast_add, Rat.add_mul]
  exact ceil_add

private theorem inflation_nonneg : (0 : Rat) ≤ inflation := by decide +kernel

private theorem net_mono {a b : Rat} (h : a ≤ b) : (max 0 a).ceil ≤ (max 0 b).ceil := ceil_mono (by grind)

/-- Dan za list neni nikdy zaporna, ani kdyz osvobozeni prevysi vypoctenou dan. -/
theorem tax_nonneg (base : Int) (rate surcharge relief : Rat) (t : Terms) (hs : 0 ≤ t.share) (hl : 0 ≤ t.localFactor) :
    0 ≤ (settle base rate surcharge relief t).tax := by
  have h : 0 ≤ (max 0 ((gross base rate : Rat) + surcharge - relief)).ceil := ceil_nonneg (by grind)
  exact step_nonneg (step_nonneg (step_nonneg h inflation_nonneg) hs) hl

/-- § 4 a § 9: cele osvobozena nemovitost bez zvyseni za podnikani ma nulovou dan. -/
theorem exempt_zero (base : Int) (rate : Rat) (t : Terms) : (settle base rate 0 (gross base rate) t).tax = 0 := by
  have h : max 0 ((gross base rate : Rat) + 0 - gross base rate) = 0 := by grind
  simp [settle, h, show (0 : Rat).ceil = 0 from rfl, Rat.zero_mul]

/-- Vyssi osvobozeni dan nikdy nezvysi. -/
theorem relief_antitone (base : Int) (rate surcharge : Rat) {less more : Rat} (t : Terms) (h : less ≤ more)
    (hs : 0 ≤ t.share) (hl : 0 ≤ t.localFactor) :
    (settle base rate surcharge more t).tax ≤ (settle base rate surcharge less t).tax :=
  step_mono (step_mono (step_mono (net_mono (by grind)) inflation_nonneg) hs) hl

/-- § 11b odst. 2: spolecny list nikdy nevyjde draz nez dva samostatne listy se stejnou sazbou, podilem a mistnim
koeficientem. Kazde zaokrouhleni nahoru se na nem uplatni jen jednou. -/
theorem merged_le (a b c : Int) (rate : Rat) (t : Terms) (h : c ≤ a + b) (ha : 0 ≤ a) (hb : 0 ≤ b) (hr : 0 ≤ rate)
    (hs : 0 ≤ t.share) (hl : 0 ≤ t.localFactor) :
    (settle c rate 0 0 t).tax ≤ (settle a rate 0 0 t).tax + (settle b rate 0 0 t).tax := by
  have net {n : Int} (hn : 0 ≤ n) : (max 0 ((gross n rate : Rat) + 0 - 0)).ceil = gross n rate := by
    have h0 : (0 : Rat) ≤ gross n rate := by exact_mod_cast step_nonneg hn hr
    have : max 0 ((gross n rate : Rat) + 0 - 0) = gross n rate := by grind
    rw [this, Rat.ceil_intCast]
  have start : (max 0 ((gross c rate : Rat) + 0 - 0)).ceil ≤
      (max 0 ((gross a rate : Rat) + 0 - 0)).ceil + (max 0 ((gross b rate : Rat) + 0 - 0)).ceil := by
    rw [net ha, net hb]
    have hc : (max 0 ((gross c rate : Rat) + 0 - 0)).ceil ≤ (max 0 ((gross (a + b) rate : Rat) + 0 - 0)).ceil :=
      net_mono (by have := step_mono h hr; have : (gross c rate : Rat) ≤ gross (a + b) rate := by exact_mod_cast this
                   grind)
    rw [net (by omega : 0 ≤ a + b)] at hc
    exact Int.le_trans hc (step_add (Int.le_refl _) hr)
  exact step_add (step_add (step_add start inflation_nonneg) hs) hl

/-- § 15 odst. 4: nejnizsi dan za podil uhrn listu nikdy nesnizi a od 90 Kc ho nemeni. -/
theorem officeTax_share (sheets : List Int) :
    sheets.sum ≤ officeTax sheets true ∧ (shareMinimum ≤ sheets.sum → officeTax sheets true = sheets.sum) := by
  simp only [officeTax, ite_true]
  omega

/-! ## Sazby a koeficienty -/

/-- § 5 a § 6: pudu a les zdanuje procento z ceny, stavebni pozemek sazba krat koeficient obce, ostatni sazba za 1 m2.
Lesni pozemek ma pevnou cenu 3,80 Kc. -/
theorem ground_rates :
    let grounds : List Ground := [.farmland, .grassland, .forest, .farmPaving, .otherPaving, .buildingPlot, .unusable, .miscellaneous,
      .otherArea, .courtyard]
    grounds.map (landRate · 2) = [0.0135, 0.0045, 0.0045, 1.8, 9, 7, 0.08, 0.35, 0.35, 0.35] ∧
    grounds.map (Ground.unit · 12.5) = [12.5, 12.5, 3.8, 1, 1, 1, 1, 1, 1, 1] := by decide +kernel

/-- § 6 odst. 3 a 4 a § 11 odst. 4 a 5: koeficienty podle velikosti obce a zvyseni o jednu kategorii. -/
theorem town_factors :
    let towns : List Town := [.upTo1000, .upTo6000, .upTo10000, .upTo25000, .upTo50000, .over50000, .prague]
    towns.map Town.factor = [1, 1.4, 1.6, 2, 2.5, 3.5, 4.5] ∧ towns.map Town.raised = [1.4, 1.6, 2, 2.5, 3.5, 4.5, 5] := by
  decide +kernel

/-- § 11 odst. 1, 2, 4 a 6: sazby pri koeficientu obce 2 bez dalsiho podlazi, se dvema podlazimi a v chranene oblasti.
Koeficient obce plati jen pro dum, jeho prislusenstvi a ostatni jednotku, koeficient 2 v parku jen pro rekreacni budovy. -/
theorem building_rates :
    let uses : List Use := [.house, .outbuilding, .cottage, .cottageOutbuilding, .garage, .farming, .industry, .business, .otherBuilding,
      .otherUnit]
    uses.map (finalRate · 0 2 false) = [7, 7, 11, 3.5, 14.5, 3.5, 18, 18, 11, 7] ∧
    uses.map (finalRate · 2 2 false) = [12.6, 12.6, 13.8, 6.3, 17.3, 6.3, 20.8, 20.8, 13.8, 12.6] ∧
    uses.map (finalRate · 0 1.4 true) = [4.9, 4.9, 22, 7, 14.5, 3.5, 18, 18, 11, 4.9] := by decide +kernel

/-- Castka v celych halerich se zaokrouhlenim nezmeni. -/
theorem roundCents_exact (n : Int) : roundCents (n / 100) = n / 100 := by
  have h : ((n : Rat) + 1 / 2).floor = n := by
    have lower : n ≤ ((n : Rat) + 1 / 2).floor := Rat.le_floor_iff.mpr (by grind)
    have upper : ((n : Rat) + 1 / 2).floor < n + 1 := Rat.floor_lt_iff.mpr (by grind)
    omega
  unfold roundCents
  rw [show (n : Rat) / 100 * 100 = n by grind, h]

/-- § 11 odst. 1, 2, 4 a 6: vysledna sazba vyjde pri kazdem pripustnem koeficientu obce presne na halere. Zaokrouhleni,
ktere pokyny k priznani zadaji na radku 316, proto nic nemeni a model ho vynechava. -/
theorem finalRate_in_cents (u : Use) (storeys : Nat) (town : Rat) (known : town ∈ townFactors) (protectedArea : Bool) :
    roundCents (finalRate u storeys town protectedArea) = finalRate u storeys town protectedArea := by
  have whole : ∀ u : Use, ∀ town ∈ townFactors, ∀ p : Bool,
      (100 * finalRate u 0 town p).den = 1 ∧ (100 * (finalRate u 1 town p - finalRate u 0 town p)).den = 1 := by
    intro u; cases u <;> decide +kernel
  have integral (x : Rat) (h : x.den = 1) : (x.num : Rat) = x := Rat.ext (by simp) (by simp [h])
  obtain ⟨ground, storey⟩ := whole u town known protectedArea
  have split : finalRate u storeys town protectedArea =
      (((100 * finalRate u 0 town protectedArea).num +
        storeys * (100 * (finalRate u 1 town protectedArea - finalRate u 0 town protectedArea)).num : Int) : Rat) / 100 := by
    rw [Rat.intCast_add, Rat.intCast_mul, integral _ ground, integral _ storey]
    unfold finalRate
    push_cast
    grind
  rw [split, roundCents_exact]

/-- § 11f odst. 1 az 3: koeficient nikdy neklesne a za jedno obdobi stoupne nejvyse o petinu. Predchozi koeficient je
v desetinach, protoze se na ne sam zaokrouhlil. -/
theorem nextInflation_bounds (tenths : Int) (h : 0 ≤ tenths) (index : Rat) :
    (tenths : Rat) / 10 ≤ nextInflation (tenths / 10) index ∧ nextInflation (tenths / 10) index ≤ tenths / 10 * (6 / 5) := by
  have hq : (0 : Rat) ≤ tenths := by exact_mod_cast h
  unfold nextInflation inflationPart
  generalize hx : 10 * min (max ((tenths : Rat) / 10) (index / 100)) (tenths / 10 + tenths / 10 / 5) = x
  have low : tenths ≤ x.floor := Rat.le_floor_iff.mpr (by grind)
  have low' : (tenths : Rat) ≤ x.floor := by exact_mod_cast low
  have high : (x.floor : Rat) ≤ x := Rat.floor_le x
  constructor <;> grind

/-- § 11f odst. 1 a 3: koeficient 1,0 se zvysi, az kdyz ceny od kvetna 2023 vzrostou aspon o desetinu. -/
theorem inflation_unchanged_iff (index : Rat) : nextInflation inflation index = inflation ↔ index < 110 := by
  unfold nextInflation inflationPart inflation
  generalize hx : 10 * min (max (1 : Rat) (index / 100)) (1 + 1 / 5) = x
  have key : (x.floor : Rat) / 10 = 1 ↔ x.floor = 10 := by
    constructor
    · intro e
      have : (x.floor : Rat) = (10 : Int) := by grind
      exact_mod_cast this
    · intro e; rw [e]; decide +kernel
  rw [key]
  have low : 10 ≤ x.floor := Rat.le_floor_iff.mpr (by grind)
  have up : x.floor < 11 ↔ x < ((11 : Int) : Rat) := Rat.floor_lt_iff
  constructor
  · intro e
    have := up.mp (by omega)
    grind
  · intro e
    have := up.mpr (by grind)
    omega

/-- Mezirocni rust cen za kveten byl podle CSU 2,6 % (2024), 2,4 % (2025) a 2,1 % (2026). Index od kvetna 2023 tak do kvetna 2026
stoupl jen na 107,3 a koeficient pro roky 2025 az 2027 zustal 1,0. -/
theorem inflation_unchanged :
    let may2024 : Rat := 102.6
    let may2025 := may2024 * 1.024
    let may2026 := may2025 * 1.021
    [may2024, may2025, may2026].map (nextInflation inflation) = [inflation, inflation, inflation] ∧ may2026 < 107.3 := by
  decide +kernel

/-- § 11f odst. 2 a 3: pri skoku indexu na 150 stoupne koeficient 1,0 jen na 1,2 a pri stejnem indexu v dalsim obdobi na 1,4.
Z indexu 159 vyjde po zaokrouhleni dolu 1,5. -/
theorem inflation_step : nextInflation 1 150 = 1.2 ∧ nextInflation 1.2 150 = 1.4 ∧ nextInflation 1.4 150 = 1.5 ∧
    nextInflation 1.4 159 = 1.5 := by decide +kernel

/-- § 12 odst. 2 a 3 a § 12ab odst. 6: koeficient obce se na pudu, travni porosty a nevyuzitelne plochy nevztahuje.
Koeficient stanoveny primo pro skupinu nebo nemovitost ma prednost. -/
theorem local_factors :
    let grounds : List Ground := [.farmland, .grassland, .forest, .farmPaving, .otherPaving, .buildingPlot, .unusable, .miscellaneous,
      .otherArea, .courtyard]
    grounds.filter (·.limitedLocal) = [.farmland, .grassland, .unusable] ∧
    [localFactor true (some 3) none, localFactor true none none, localFactor true (some 3) (some 1.5)] = [1, 1, 1.5] ∧
    [localFactor false (some 3) none, localFactor false none none, localFactor false (some 3) (some 0.5)] = [3, 1, 0.5] := by
  decide +kernel

/-! ## Kroky vypoctoveho listu -/

/-- § 146 odst. 3 danoveho radu: na dve desetinna mista, polovina haleru nahoru. -/
theorem cents : [0, 0.004, 0.005, 0.0149, 1.335].map roundCents = [0, 0, 0.01, 0.01, 1.34] := by decide +kernel

/-- § 2, § 5 a § 11 odst. 1: zastavena cast pozemku se nezdanuje a z prislusenstvi domu jen vymera nad 16 m2. -/
theorem taxed_areas :
    [(100, 30), (50, 50), (30, 100)].map (fun (area, built) => taxableArea area built) = [70, 0, 0] ∧
    [10, 16, 20.5].map (buildingArea .outbuilding) = [0, 0, 4.5] ∧ [10, 20.5].map (buildingArea .house) = [10, 20.5] := by
  decide +kernel

/-- § 11c: 101 m2 nadvori je 35,35 Kc, tedy 36 Kc. Osvobozeni cele vymery je cela dan, 50,5 m2 je 17,68 Kc. U pudy se cena
osvobozene casti nejdriv zaokrouhli: 100,05 m2 po 10,01 Kc je 1 002 Kc a osvobozeni 13,53 Kc. -/
theorem land_sheet_examples :
    let sheet (g : Ground) (price area exempt : Rat) := let s := landSheet g price 1 area exempt {}; (s.base, s.gross, s.relief, s.tax)
    [sheet .courtyard 0 101 0, sheet .courtyard 0 101 50.5, sheet .courtyard 0 101 101, sheet .courtyard 0 100.2 0] =
      [(101, 36, 0, 36), (101, 36, 17.68, 19), (101, 36, 36, 0), (101, 36, 0, 36)] ∧
    sheet .farmland 10.01 1000 100.05 = (10010, 136, 13.53, 123) := by decide +kernel

/-- § 11c a § 11d: kazdy krok se zaokrouhluje nahoru. Z 35,35 Kc je 36, po zvyseni a osvobozeni 47, tretinovy podil je 16
a mistni koeficient 1,3 da 21 Kc. -/
theorem settle_rounding :
    let s := settle 101 0.35 10.5 0.3 ⟨1/3, 1.3⟩
    (s.gross, s.net, s.inflated, s.shared, s.tax) = (36, 47, 47, 16, 21) := by decide +kernel

/-- § 9 odst. 3: osvobozeni podle pomeru na dve desetinna mista, u cele plochy cela dan. -/
theorem building_relief_examples :
    [0, 1/3, 0.996, 1, 1.2].map (buildingRelief 1000) = [0, 330, 1000, 1000, 1000] ∧ buildingRelief 101 (1/3) = 33.33 := by
  decide +kernel

/-- § 11a: podnikani v dome zvysi dan o 3,50 Kc za 1 m2 zaokrouhlene nahoru, u jinych staveb se dan nezvysuje. U jednotky
se pricita rozdil sazeb z plochy krat 1,2 nebo 1,22 a jednotka pro podnikani uz vyssi sazbu ma. Jednotce pro zemedelskou
prvovyrobu se dan nezvysuje, i kdyz rozdil sazeb je 14,50 Kc. -/
theorem business_surcharges :
    let building (u : Use) := let s := buildingSheet u 100.2 0 1 false 10.1 0 {}; (s.base, s.surcharge, s.tax)
    let unit (u : Use) (sharedLand : Bool) := let s := unitSheet u 50.5 sharedLand 1 10 0 {}; (s.base, s.surcharge, s.tax)
    building .house = (101, 36, 390) ∧ building .otherBuilding = (101, 0, 1111) ∧
    unit .otherUnit false = (61, 174, 388) ∧ unit .otherUnit true = (62, 177, 394) ∧
    unit .garage false = (61, 42, 927) ∧ unit .business false = (61, 0, 1098) ∧ unit .farming false = (61, 0, 214) ∧
    [unitBusinessRate .otherUnit 5, unitBusinessRate .farming 1, unitBusinessRate .business 1] = [0.5, 14.5, 0] ∧
    (unitSheet .otherUnit 50 false 1 10.01 0 {}).surcharge = 175 := by decide +kernel

/-- § 15 odst. 4: aspon 90 Kc plati jen ten, kdo priznava podil. -/
theorem share_minimum_examples :
    [officeTax [40, 20] false, officeTax [40, 20] true, officeTax [80, 20] true] = [60, 90, 100] := by decide

end CzLaw.Dnv.Vypocet
