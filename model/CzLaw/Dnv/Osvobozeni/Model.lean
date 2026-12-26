import CzLaw.Dnv.Vypocet.Model

/-!
# CzLaw.Dnv.Osvobozeni — osvobozeni od dane z nemovitych veci

Zakon c. 338/1992 Sb. osvobozuje pozemky v § 4 a stavby a jednotky v § 9. Duvod oznacujeme pismenem prvniho odstavce,
stejne jako v priznani. Zda nemovitost podminky pismene splnuje, posuzuje uzivatel.
-/

namespace CzLaw.Dnv.Osvobozeni

open Vypocet

/-- § 4 odst. 1: duvody osvobozeni pozemku.
-- MODEL: [property.landZone] pismeno x), zvyhodnenou prumyslovou zonu, nepocitame. -/
def landLetters : List String :=
  ["a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l", "m", "n", "o", "p", "r", "s", "t", "u", "v", "w", "y", "z"]

/-- § 9 odst. 1: duvody osvobozeni staveb a jednotek.
-- MODEL: [property.buildingZone] pismeno w), zvyhodnenou prumyslovou zonu, nepocitame. -/
def buildingLetters : List String :=
  ["a", "b", "c", "d", "e", "f", "g", "i", "j", "k", "l", "m", "n", "o", "p", "r", "t", "u", "v"]

/-- § 4 odst. 4: osvobozeni pozemku, ktera se uplatnuji v priznani. Ostatni plati i bez nej. -/
def landClaimed (letter : String) : Bool :=
  ["d", "e", "f", "g", "h", "j", "k", "m", "p", "r", "u", "w", "y"].contains letter

/-- § 9 odst. 5: osvobozeni staveb a jednotek, ktera se uplatnuji v priznani. -/
def buildingClaimed (letter : String) : Bool :=
  ["d", "e", "f", "k", "m", "n", "o", "p", "r", "u", "v"].contains letter

/-- § 4 odst. 1 pism. m), s), v) a z): duvody jen pro nektere druhy pozemku.
-- MODEL: [property.plotRelief] pismeno v) u stavebniho pozemku neprijmeme, i kdyz jde podle katastru o ornou pudu
-- (doc/otazky.md, otazka 32). -/
def landAllows (g : Ground) (letter : String) : Bool :=
  if letter == "m" then g.valued else if letter == "s" then g == .forest else if letter == "v" then g.priced
  else if letter == "z" then g == .unusable || g == .miscellaneous else true

/-- § 10a odst. 3: skupiny, do kterych patri i dum, chata nebo byt s prevazujicim podnikanim. -/
def trade (u : Use) : Bool := u == .farming || u == .industry || u == .business

/-- § 9 odst. 1 pism. d), i), j), n) a o): duvody jen pro stavby, budovu obytneho domu a jednotky nebo budovu pro
rodinnou rekreaci. Zarazeni mezi stavby pro podnikani na povaze budovy nic nemeni. -/
def buildingAllows (u : Use) (unit : Bool) (letter : String) : Bool :=
  if ["d", "i", "j"].contains letter then !unit
  else if letter == "n" then trade u || (if unit then u == .otherUnit else u == .house)
  else if letter == "o" then !unit && (trade u || u == .cottage) else true

/-- § 4 odst. 1 pism. m): doba osvobozeni po rekultivaci v letech. -/
def reclaimedFarmYears : Nat := 5
def reclaimedForestYears : Nat := 25
/-- § 9 odst. 1 pism. p): doba osvobozeni kulturni pamatky po stavebni uprave v letech. -/
def monumentYears : Nat := 8
/-- § 9 odst. 1 pism. r): doba osvobozeni po zmene systemu vytapeni v letech. -/
def heatingYears : Nat := 5

/-- § 4 odst. 1 pism. m): pocet let, na ktere je pozemek osvobozen, u casove neomezenych duvodu nic. -/
def landYears (g : Ground) (letter : String) : Option Nat :=
  if letter == "m" then some (if g == .forest then reclaimedForestYears else reclaimedFarmYears) else none

/-- § 9 odst. 1 pism. p) a r): pocet let, na ktere je stavba nebo jednotka osvobozena. -/
def buildingYears (letter : String) : Option Nat :=
  if letter == "p" then some monumentYears else if letter == "r" then some heatingYears else none

/-- § 4 odst. 1 pism. m) a § 9 odst. 1 pism. p) a r): lhuta zacina rokem po roce rozhodne udalosti. -/
def lastYear (event years : Nat) : Nat := event + years

/-- Trva casove omezene osvobozeni v danem zdanovacim obdobi? -/
def inForce (year event years : Nat) : Bool := event < year && year ≤ lastYear event years

/-- Osvobozeni plati presne tolik let, kolik zakon stanovi. -/
theorem inForce_count (event years : Nat) (year : Nat) :
    inForce year event years = true ↔ ∃ k, k < years ∧ year = event + 1 + k := by
  unfold inForce lastYear
  rw [Bool.and_eq_true, decide_eq_true_iff, decide_eq_true_iff]
  constructor
  · intro ⟨h, h'⟩; exact ⟨year - event - 1, by omega, by omega⟩
  · intro ⟨k, h, h'⟩; omega

attribute [law_rule] landLetters buildingLetters landClaimed buildingClaimed landAllows trade buildingAllows reclaimedFarmYears
  reclaimedForestYears monumentYears heatingYears landYears buildingYears lastYear inForce

/-- § 4 odst. 4 a § 9 odst. 5: duvody, ktere se uplatnuji v priznani. -/
theorem claimed_letters :
    String.join (landLetters.filter landClaimed) = "defghjkmpruwy" ∧
    String.join (buildingLetters.filter buildingClaimed) = "defkmnopruv" := by decide +kernel

/-- § 4 odst. 1 a § 9 odst. 1: duvody, ktere pro druh pozemku, stavbu nebo jednotku pouzit nejde. -/
theorem excluded_letters :
    let land (g : Ground) := String.join (landLetters.filter (!landAllows g ·))
    let building (u : Use) (unit : Bool) := String.join (buildingLetters.filter (!buildingAllows u unit ·))
    [Ground.farmland, .grassland, .forest].map land = ["sz", "sz", "vz"] ∧
    [Ground.unusable, .miscellaneous, .otherArea, .buildingPlot].map land = ["msv", "msv", "msvz", "msvz"] ∧
    [Use.house, .cottage, .garage, .otherUnit].map (building · false) = ["o", "n", "no", "no"] ∧
    [Use.otherUnit, .garage].map (building · true) = ["dijo", "dijno"] ∧
    [Use.farming, .industry, .business].map (fun u => (building u false, building u true)) =
      List.replicate 3 ("", "dijo") := by decide +kernel

/-- Delka casove omezeneho osvobozeni v letech. Ostatni duvody nekonci. -/
theorem relief_years :
    [Ground.farmland, .grassland, .forest].map (landYears · "m") = [some 5, some 5, some 25] ∧
    (landLetters.filter fun x => (landYears .forest x).isSome) = ["m"] ∧
    ["p", "r", "a"].map buildingYears = [some 8, some 5, none] ∧
    [2020, 2021, 2025, 2026].map (inForce · 2020 5) = [false, true, true, false] := by decide +kernel

end CzLaw.Dnv.Osvobozeni
