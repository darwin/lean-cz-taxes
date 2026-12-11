import CzLaw.Quote

/-!
# CzLaw.DanovyRad.Rounding — zakon c. 280/2009 Sb., danovy rad

Zatim jen zaokrouhleni dane a zalohy na dan (§ 146), ktere pouzivaji modely jednotlivych dani.
-/

namespace CzLaw.DanovyRad.Rounding

/-- § 146 odst. 1: dan se zaokrouhluje na cele koruny nahoru. Vstup je castka v halerich
(§ 146 odst. 3: vypocet ze sazby s presnosti na dve desetinna mista, bez postupneho
zaokrouhlovani), vystup v celych korunach. -/
def roundUpFromHalere (h : Int) : Int := (h + 99) / 100

theorem roundUpFromHalere_spec (h : Int) :
    100 * roundUpFromHalere h - 100 < h ∧ h ≤ 100 * roundUpFromHalere h := by
  unfold roundUpFromHalere; omega

/-- § 146 odst. 2: zaloha na dan se zaokrouhluje na cele stokoruny nahoru. -/
def roundAdvanceUp (x : Rat) : Int := 100 * (x / 100).ceil

attribute [law_rule] roundUpFromHalere roundAdvanceUp

end CzLaw.DanovyRad.Rounding
