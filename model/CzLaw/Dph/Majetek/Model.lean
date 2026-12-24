import CzLaw.Dph.Kraceni.Model

/-!
# CzLaw.Dph.Majetek — odpocet pri registraci

Kdo se stane platcem, odecte dan i z drivejsich nakupu, ktere ma k tomu dni v obchodnim majetku. U zasob a drobnych veci
celou, u dlouhodobeho majetku jen za roky, ktere zbyvaji do konce lhuty pro upravu odpoctu.
-/

namespace CzLaw.Dph.Majetek

open Std.Time DanovyRad.Deadlines Tuzemsko

/-- § 79 odst. 1 pism. a) a odst. 2 pism. b): kolik mesicu pred vznikem platcovstvi se nakup uskutecnil nebo majetek
zacal slouzit. -/
def recentMonths : Int := 12

/-- § 79 odst. 2 pism. a): kolik mesicu zpet se hledaji casti nedokonceneho dlouhodobeho majetku. -/
def constructionMonths : Int := 60

/-- § 78 odst. 3: lhuta pro upravu odpoctu v letech. -/
def movableYears : Int := 5

/-- § 78 odst. 3: lhuta u staveb, jednotek, jejich technickeho zhodnoceni a pozemku. -/
def immovableYears : Int := 10

def span (immovable : Bool) : Int := if immovable then immovableYears else movableYears

/-- § 78d odst. 2: roky do konce lhuty vcetne roku `year`. Pred porizenim zbyva cela lhuta. -/
def remaining (immovable : Bool) (acquired year : Int) : Int :=
  min (span immovable) (pos (acquired + span immovable - year))

/-- § 79 odst. 1 pism. a): den lezi v danem poctu mesicu prede dnem `start`. -/
def within (months : Int) (start d : PlainDate) : Bool :=
  day (start.addMonthsClip (.ofInt (-months))) ≤ day d && day d < day start

/-- § 79 odst. 1 a 2: nakup pred registraci, ze ktereho novy platce dan odecte. `used` je den, kdy byl dlouhodoby majetek
uveden do stavu zpusobileho k uzivani. Od roku 2025 muze nastat i po registraci.
-- MODEL: [vat.registration-stock] ze vstupu prebirame, ze nakup nebo jeho cast je ke dni registrace v obchodnim majetku.
-- Vyvoz podle odst. 3, narok na vraceni dane podle odst. 4 a 8 ani premenu podle odst. 5 neposuzujeme. -/
def eligible (start supply : PlainDate) (used : Option PlainDate) : Bool :=
  within recentMonths start supply || (within constructionMonths start supply && used.any fun u =>
    day supply ≤ day u && (within recentMonths start u || (2025 ≤ start.year.toInt && day start ≤ day u)))

/-- § 79 odst. 6, do konce roku 2024 odst. 5: dan k odpoctu pri registraci. U dlouhodobeho majetku je `asset` druh lhuty a rok
porizeni.
-- MODEL: [vat.acquired-year] rok porizeni majetku, ktery vznikal postupne, bereme podle uvedeni do uzivani. -/
def opening (tax : Rat) (asset : Option (Bool × Int)) (year : Int) : Rat :=
  match asset with
  | none => tax
  | some (immovable, acquired) => tax * remaining immovable acquired year / span immovable

theorem remaining_range (immovable : Bool) (acquired year : Int) :
    0 ≤ remaining immovable acquired year ∧ remaining immovable acquired year ≤ span immovable := by
  cases immovable <;> simp only [remaining, span, pos, movableYears, immovableYears] <;> simp <;> omega

/-- Majetek porizeny v roce registrace se odecte cely stejne jako zasoby. -/
theorem same_year (tax : Rat) (immovable : Bool) (year : Int) : opening tax (some (immovable, year)) year = tax := by
  have : remaining immovable year year = span immovable := by
    cases immovable <;> simp only [remaining, span, pos, movableYears, immovableYears] <;> simp <;> omega
  simp only [opening, this]
  cases immovable <;> simp only [span, movableYears, immovableYears] <;> simp <;> grind

/-- Po uplynuti lhuty uz neni co odecist. -/
theorem expired (tax : Rat) (immovable : Bool) (acquired year : Int) (h : acquired + span immovable ≤ year) :
    opening tax (some (immovable, acquired)) year = 0 := by
  have : remaining immovable acquired year = 0 := by
    cases immovable <;> simp only [remaining, span, pos, movableYears, immovableYears] at h ⊢ <;> simp at h ⊢ <;> omega
  simp only [opening, this]; grind

/-- Soustruh s dani 21 000 Kc z minuleho roku ma pri registraci odpocet 16 800 Kc, budova z tehoz roku 18 900 Kc. -/
theorem opening_examples :
    [opening 21000 none 2026, opening 21000 (some (false, 2025)) 2026, opening 21000 (some (true, 2025)) 2026] =
      [21000, 16800, 18900] := by decide +kernel

/-- Registrace 1. kvetna 2026: patri do ni nakupy od 1. kvetna 2025 do 30. dubna 2026. Stroj koupeny drive jen tehdy, kdyz
zacal slouzit behem poslednich dvanacti mesicu nebo az po registraci. -/
theorem eligible_examples :
    let start := dayOf 2026 5 1
    [dayOf 2025 4 30, dayOf 2025 5 1, dayOf 2026 4 30, start].map (eligible start · none) = [false, true, true, false] ∧
      [none, some (dayOf 2024 6 1), some (dayOf 2025 6 1), some (dayOf 2026 9 1)].map (eligible start (dayOf 2024 3 1)) =
        [false, false, true, true] ∧
      eligible (dayOf 2024 5 1) (dayOf 2022 3 1) (some (dayOf 2024 9 1)) = false ∧
      eligible start (dayOf 2021 4 30) (some (dayOf 2026 1 1)) = false := by decide +kernel

attribute [law_rule] recentMonths constructionMonths movableYears immovableYears span remaining within eligible opening

end CzLaw.Dph.Majetek
