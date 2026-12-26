import CzLaw.Basic
import CzLaw.DanovyRad.Deadlines.Model

/-!
# CzLaw.SporeniNaStari.PovinnyPrispevek — povinny prispevek na produkty sporeni na stari (zakon c. 324/2025 Sb.)

Zamestnavatel od roku 2026 plati 4 % z vymerovaciho zakladu na penzijni sporeni zamestnance, ktery v mesici odpracoval
aspon tri smeny rizikove prace ve treti kategorii a o prispevek pozadal. Prispevek dostava penzijni spolecnost.
-/

namespace CzLaw.SporeniNaStari.PovinnyPrispevek

open Std.Time (PlainDate)
open DanovyRad.Deadlines (Deadline dayOf monthDay ymd)

/-- § 12: zakon nabyva ucinnosti dnem 1. ledna 2026. -/
def effective : PlainDate := dayOf 2026 1 1

/-- § 3 odst. 1: vyse prispevku v procentech z vymerovaciho zakladu. -/
def contributionPct : Rat := 4

/-- § 3 odst. 1: potrebny pocet smen rizikove prace v mesici. -/
def requiredShifts : Nat := 3

/-- § 3 odst. 2: delka cele smeny v hodinach. Kratsi a delsi smena se pocita po osminach. -/
def fullShift : Nat := 8

/-- Stejne dlouhe smeny s praci ve treti kategorii. Delky jsou v hodinach.
-- MODEL: [savings.category] zarazeni prace do treti kategorie pro vibrace, zatez chladem, teplem nebo celkovou fyzickou
-- zatez (§ 2 pism. e)) model neposuzuje, potvrzuje je uzivatel. -/
structure Shift where
  length : Rat
  hazardous : Rat
  count : Nat := 1

/-- § 2 pism. f): rizikova prace trvala prevaznou cast smeny.
-- MODEL: [savings.majority] prevaznou cast vykladame podle MPSV jako vic nez polovinu smeny. -/
def Shift.qualifies (s : Shift) : Bool := s.length < 2 * s.hazardous

/-- § 3 odst. 2: kazda zapocata hodina delky smeny je osminou. Osmihodinova smena tak vyjde presne jako jedna. -/
def Shift.eighths (s : Shift) : Nat := if s.qualifies then s.length.ceil.toNat * s.count else 0

/-- § 3 odst. 2: pocet zapoctenych smen rizikove prace v mesici. -/
def credited (shifts : List Shift) : Rat := ((shifts.map Shift.eighths).sum : Nat) / (fullShift : Rat)

/-- § 3 odst. 1: aspon tri smeny rizikove prace. -/
def enoughShifts (shifts : List Shift) : Bool := credited shifts ≥ (requiredShifts : Rat)

/-- § 3 odst. 1 a 4: 4 % z vymerovaciho zakladu, zaokrouhleno na cele koruny nahoru. -/
def contribution (base : Int) : Int := (percent contributionPct (pos base)).ceil

/-- § 3 odst. 3: do konce prvniho kalendarniho mesice nasledujiciho po rozhodnem obdobi.
-- MODEL: [savings.due] posun lhuty na pracovni den zakon neupravuje, uvadime proto posledni den mesice. -/
def dueDay (year month : Nat) : Deadline :=
  let last := (monthDay year (month + 2) 1).addDays (-1)
  ⟨last, last⟩

/-- § 4: zamestnanec oznamil zamestnavateli, ze pravo uplatnuje, a uvedl udaje o sporeni. -/
structure Claim where
  payer : Nat
  notice : PlainDate

/-- § 4 odst. 1: prvnim rozhodnym obdobim je mesic nasledujici po dni oznameni.
-- MODEL: [savings.notice] k oznameni podanemu pred ucinnosti zakona neprihlizime (doc/otazky.md, otazka 38). -/
def Claim.covers (c : Claim) (year month : Nat) : Bool :=
  effective.toEpochDay.val ≤ c.notice.toEpochDay.val && c.notice.toEpochDay.val < (monthDay year month 1).toEpochDay.val

/-- Duvod, proc za mesic povinny prispevek nevznikl. -/
inductive Obstacle where
  | notCovered | shifts | noBase
  deriving BEq, DecidableEq

/-- § 3 odst. 1 a § 4 odst. 1: podminky za jeden mesic u jednoho zamestnavatele. -/
def obstacles (c : Claim) (year month : Nat) (shifts : List Shift) (base : Int) : List Obstacle :=
  (if c.covers year month then [] else [.notCovered]) ++ (if enoughShifts shifts then [] else [.shifts]) ++
    (if base > 0 then [] else [.noBase])

/-- § 3 odst. 1: povinny prispevek za mesic. -/
def due (c : Claim) (year month : Nat) (shifts : List Shift) (base : Int) : Int :=
  if (obstacles c year month shifts base).isEmpty then contribution base else 0

attribute [law_rule] effective contributionPct requiredShifts fullShift Shift.qualifies Shift.eighths credited enoughShifts contribution dueDay Claim
  Claim.covers obstacles due

/-! ## Vlastnosti -/

/-- Tri osmihodinove smeny staci, dve ne. -/
theorem three_full_shifts : enoughShifts [⟨8, 8, 3⟩] = true ∧ enoughShifts [⟨8, 8, 2⟩] = false := by decide +kernel

/-- Priklady MPSV: desetihodinova smena se 7 rizikovymi hodinami je 1,25 smeny, trinapulhodinova cela rizikova 0,5 smeny
a osmihodinova se 3 rizikovymi hodinami se nezapocte. -/
theorem ministry_shifts :
    credited [⟨10, 7, 1⟩] = 5/4 ∧ credited [⟨7/2, 7/2, 1⟩] = 1/2 ∧ credited [⟨8, 3, 1⟩] = 0 := by decide +kernel

/-- Presne polovina smeny nestaci. -/
theorem half_shift (length : Rat) (n : Nat) : credited [⟨length, length / 2, n⟩] = 0 := by
  have h : ¬ length < 2 * (length / 2) := by grind
  simp [credited, Shift.eighths, Shift.qualifies, h]
  decide +kernel

/-- § 4 odst. 1 a § 12: mesice roku 2026, ktere pokryje oznameni z daneho dne. Prvni je mesic nasledujici po dni oznameni.
Pravo vzniklo 1. ledna 2026, takze lednem povinnost jeste nezacne a oznameni z roku 2025 se nepocita. -/
theorem covered_months :
    ([(2025, 12, 31), (2026, 1, 1), (2026, 1, 31), (2026, 2, 1), (2026, 11, 30), (2026, 12, 1)] : List (Int × _ × _)).map
        (fun (y, m, d) => ((List.range 13).drop 1).filter (Claim.covers ⟨1, dayOf y m d⟩ 2026)) =
      [[], [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], [3, 4, 5, 6, 7, 8, 9, 10, 11, 12], [12], []] := by
  decide +kernel

/-- § 3 odst. 3: prispevek se plati do konce dalsiho mesice, i kdyz jeho posledni den pripadne na vikend. -/
theorem due_days :
    [(2026, 2), (2026, 11), (2026, 12), (2027, 1), (2028, 1)].map (fun (y, m) => ymd (dueDay y m).last) =
      [(2026, 3, 31), (2026, 12, 31), (2027, 1, 31), (2027, 2, 28), (2028, 2, 29)] := by decide +kernel

/-- § 3 odst. 1 a 4: 4 % ze zakladu nahoru na cele koruny. Zaporny zaklad se pocita jako nula. -/
theorem contribution_rounding : [-100, 0, 1, 25, 26, 40000].map contribution = [0, 0, 1, 1, 2, 1600] := by decide +kernel

/-- Mesic po oznameni, tri smeny a kladny zaklad. Kazda chybejici podminka povinnost vylouci a uvede se zvlast. -/
theorem obstacle_examples :
    let january : Claim := ⟨1, dayOf 2026 1 15⟩
    let month (m count : Nat) (base : Int) := (obstacles january 2026 m [⟨8, 8, count⟩] base, due january 2026 m [⟨8, 8, count⟩] base)
    [month 2 3 40000, month 2 3 1, month 1 3 40000, month 2 2 40000, month 2 3 0, month 1 2 (-1)] =
      [([], 1600), ([], 1), ([.notCovered], 0), ([.shifts], 0), ([.noBase], 0), ([.notCovered, .shifts, .noBase], 0)] := by
  decide +kernel

/-- Bez oznameni pred zacatkem mesice povinnost nevznika, at je smen jakkoli mnoho. -/
theorem due_needs_notice (c : Claim) (year month : Nat) (shifts : List Shift) (base : Int)
    (h : c.covers year month = false) : due c year month shifts base = 0 := by
  simp [due, obstacles, h]

/-- Povinnost za mesic vznikne prave tehdy, kdyz je prispevek kladny. Podle toho § 5a odst. 3 zakona c. 589/1992 Sb. vypina zvysenou sazbu. -/
theorem due_pos_iff (c : Claim) (year month : Nat) (shifts : List Shift) (base : Int) :
    0 < due c year month shifts base ↔ (obstacles c year month shifts base).isEmpty = true := by
  unfold due
  split
  · next h =>
    have positive : 0 < base := by
      by_cases b : base > 0
      · exact b
      · simp [obstacles, b] at h
    have exact' : pos base = base := by unfold pos; omega
    have large : (0 : Rat) < percent contributionPct (pos base) := by
      have q : (0 : Rat) < base := by exact_mod_cast positive
      rw [exact']
      unfold percent contributionPct
      grind
    simp only [h, iff_true]
    have := Std.lt_of_lt_of_le large Rat.le_ceil
    unfold contribution
    exact_mod_cast this
  · next h => simp [h]

end CzLaw.SporeniNaStari.PovinnyPrispevek
