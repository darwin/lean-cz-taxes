import CzLaw.Basic
import CzLaw.Quote

namespace CzLaw.Zdp.Odpisy

structure Schedule where
  years : Nat
  first : Rat
  later : Rat
  improved : Rat
  deriving Inhabited

/-- § 30 odst. 1, § 31 odst. 1 pism. a) a § 32 odst. 1. Ze stejnych radku
sestavujeme i citace vsech tri tabulek. -/
def schedules : List Schedule :=
  [⟨3, 20, 40, 33.3⟩, ⟨5, 11, 22.25, 20⟩, ⟨10, 5.5, 10.5, 10⟩,
   ⟨20, 2.15, 5.15, 5⟩, ⟨30, 1.4, 3.4, 3.4⟩, ⟨50, 1.02, 2.02, 2⟩]

/-- § 26 odst. 2 pism. a) a § 33 odst. 1. -/
-- MODEL: [depreciation.transition] u majetku a zhodnoceni z roku 2020 volime novou hranici podle cl. XII
-- bodu 14 zakona c. 609/2020 Sb., u mimoradnych odpisu postup podle bodu 16.
def threshold : Int := 80000
/-- § 30e odst. 2. -/
def vehicleLimit : Int := 2000000
/-- § 30a odst. 2 do roku 2023, pote odst. 1. -/
def earlyRate : Int := 60
/-- § 30a odst. 2 do roku 2023, pote odst. 1. -/
def lateRate : Int := 40

inductive Method where
  | linear | accelerated | extraordinaryFirst | extraordinary
  deriving BEq

structure Card where
  schedule : Schedule
  method : Method
  building : Bool
  longLife : Bool
  price : Int
  costs : Int
  improvement : Int
  depreciated : Int
  years : Nat
  improved : Bool
  suspended : Bool
  limitedVehicle : Bool
  /-- Vstupni cena vozidla s mimoradnymi odpisy, na kterem bylo provedeno zhodnoceni z teto karty. -/
  improvedVehicle : Option Int := none
  allowedBefore : Rat
  sale : Bool
  opening : Bool
  monthsBefore : Nat
  months : Nat
  short : Bool

/-- § 26 odst. 2 a § 29 odst. 1 pism. a). Porizovaci cena zahrnuje vedlejsi
naklady. U staveb neuplatnujeme hranici pro samostatne movite veci. -/
def eligible (c : Card) : Bool :=
  c.building || (c.price + c.costs > threshold && c.longLife)

/-- § 29 odst. 1 a 3. Zhodnoceni dokoncene nejpozdeji v prvnim roce odpisovani je soucasti vstupni ceny,
zvysenou cenu zaklada az pozdejsi. -/
def raised (c : Card) : Bool := c.improved || (c.improvement > 0 && c.years > 0)

/-- § 31 odst. 7 az 9, § 32 odst. 2, 3 a 5. Koeficient pro dalsi roky je
doba odpisovani plus jedna, pro zvysenou cenu odpovida dobe odpisovani.
§ 30a a cl. XVI bod 9 zakona c. 349/2023 Sb.: cele mesice po zarazeni.
Skupina 1 do roku 2023 ma dvanact mesicu, skupina 2 a nove bezemisni vozidla dva roky. -/
def annual (c : Card) (price left : Int) : Int :=
  let s := c.schedule
  let improved := raised c
  match c.method with
  | .linear => (percent (if improved then s.improved else if c.years == 0 then s.first else s.later) price).ceil
  | .accelerated =>
    let years := if c.improvement > 0 then 0 else c.years
    if !improved && years == 0 then ((price : Rat) / s.years).ceil
    else ((2 * (left : Rat)) / max 1 (s.years + (if improved then 0 else 1) - years)).ceil
  | .extraordinaryFirst => ((price : Rat) * min c.months (12 - c.monthsBefore) / 12).ceil
  | .extraordinary =>
    let first := min c.months (12 - c.monthsBefore)
    let second := min (c.months - first) (24 - c.monthsBefore - first)
    ((percent earlyRate price * first + percent lateRate price * second) / 12).ceil

/-- V prvnim roce rozhoduje o odpisu jen vysledna vstupni cena, ne kolik z ni tvori zhodnoceni. -/
theorem annual_first_year (c : Card) (price left : Int) (hy : c.years = 0) (hi : c.improved = false) :
    annual c price left = annual { c with improvement := 0 } price left := by
  simp [annual, raised, hy, hi]

/-- § 30 odst. 3: ani posledni zaokrouhleni nemuze prekrocit vstupni cenu. -/
def bounded (left amount : Int) : Int := min (pos left) (pos amount)

structure Charge where
  price : Int
  amount : Int
  allowed : Rat
  residual : Int
  deductibleResidual : Int
  nextYears : Nat

/-- § 30e odst. 1 a 2: pomer pri vstupni cene vozidla. -/
def priceRatio (price : Int) : Rat := min 1 ((vehicleLimit : Rat) / price)

/-- § 30e odst. 1 az 3 a 5. Zhodnoceni vozidla s mimoradnymi odpisy prebira jeho pomer.
Vstupni cena takoveho vozidla se podle § 30a odst. 3 nemeni, proto se nemeni ani pomer (`ratio_constant`).
-- MODEL: [asset.vehicle-improvement] pomer po dalsim zhodnoceni tehoz vozidla podle odst. 5 vety druhe nepocitame. -/
def allowedRatio (c : Card) (left : Int) : Rat :=
  if !c.limitedVehicle || left ≤ 0 then 1 else
    match c.improvedVehicle with
    | some price => priceRatio price
    | none => min 1 (max 0 ((vehicleLimit - c.allowedBefore) / left))

/-- Pomer spocteny znovu ze zbyvajiciho limitu a zustatkove ceny vyjde stejne jako na zacatku. -/
theorem ratio_constant (limit price depreciated : Rat) (h0 : 0 < price) (h1 : depreciated < price) :
    (limit - depreciated * (limit / price)) / (price - depreciated) = limit / price := by
  have h2 : price ≠ 0 := by grind
  have h3 : price - depreciated ≠ 0 := by grind
  grind

/-- § 26 odst. 6 az 8, § 29 odst. 2 a 3, § 30e, § 30g a § 24 odst. 2 pism. b).
-- MODEL: [asset.scope] koupe majetku pro zdanitelne prijmy, bez zvyseni prvniho odpisu.
-- Prodej nebo likvidace celeho majetku. U omezenych M1 vyzadujeme neprerusovanou historii.
-- Vychazime z nemenneho zacatku hospodarskeho roku, porizeni souhlasi s datem zarazeni.
-- Zhodnoceni u mimoradnych odpisu vyzaduje samostatnou kartu podle § 30a odst. 3.
-- MODEL: [asset.reclassified] zkracenou dobu odpisovani po zmene uzivani stavby (§ 32 odst. 4) nerozlisujeme. -/
def charge (c : Card) : Charge :=
  let price := c.price + c.costs + c.improvement
  let left := price - c.depreciated
  let full := annual c price left
  let partialYear := c.short || c.sale
  let amount := bounded left (if c.suspended || !eligible c then 0
    else if [Method.extraordinaryFirst, .extraordinary].contains c.method || !partialYear then full
    else if c.opening then (full + 1) / 2 else 0)
  let rest := left - amount
  ⟨price, amount, amount * allowedRatio c left, rest, if c.sale && eligible c then rest else 0,
    (if c.improvement > 0 then 0 else c.years) + (if amount > 0 then 1 else 0)⟩

/-- Libovolny sled rocnich odpisu vcetne preruseni, bez zvyseni ceny. -/
def total (left : Int) : List Int → Int
  | [] => 0
  | a :: xs => bounded left a + total (left - bounded left a) xs

theorem total_le_price (price : Int) (h : 0 ≤ price) (xs : List Int) : total price xs ≤ price := by
  induction xs generalizing price with
  | nil => exact h
  | cons a xs ih =>
    rw [total]
    have h' : bounded price a ≤ price := by unfold bounded pos; omega
    specialize ih (price - bounded price a) (by omega)
    omega

attribute [law_rule] schedules threshold vehicleLimit earlyRate lateRate eligible raised annual bounded priceRatio
  allowedRatio charge

end CzLaw.Zdp.Odpisy
