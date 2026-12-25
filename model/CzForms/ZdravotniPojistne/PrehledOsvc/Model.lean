import Init.Data.Rat.Lemmas

/-!
# CzForms.ZdravotniPojistne.PrehledOsvc.Model — radky prehledu OSVC pro zdravotni pojistovnu

Postup i cisla jsou opsane z tiskopisu VZP za roky 2020 az 2025 a z jejich pouceni. Z `CzLaw` se sem nic neprebira,
jinak by veta o shode jen opakovala model. Shodu se zakonem dokazuje `Theorems.lean`.

* https://www.vzp.cz/formulare/prehled-osvc-2025.pdf a https://www.vzp.cz/formulare/prehled-osvc-2025-pouceni.pdf,
  za starsi roky stejna adresa s jinym rokem
-/

namespace CzForms.ZdravotniPojistne.PrehledOsvc

/-- Castky, ktere tiskopis nebo jeho pouceni uvadi pro jednotlive roky. -/
structure Printed where
  /-- Radek 9: minimalni vymerovaci zaklad za jeden mesic. -/
  monthlyMinimum : Rat
  /-- Nova vyse zalohy: nejnizsi zaloha v nasledujicim roce. -/
  nextAdvance : Option Int
  /-- Radek 41a: zaloha, ktera se za brezen az srpen 2020 povazuje za zaplacenou. -/
  waived : Int := 0
  /-- Zda bez minima zustava nova zaloha podle radku 51. Podle prehledu za rok 2025 uz je nulova. -/
  advanceWithoutMinimum : Bool := true
  /-- Zda tiskopis za tento rok uz vysel. Jinak plati radky posledniho vydaneho. -/
  issued : Bool := true

/-- Za rok 2026 tiskopis jeste nevysel. Mesicni minimum uvadi uz pouceni k roku 2025, nejnizsi zalohu na rok 2027 ne. -/
def printed : Nat → Option Printed
  | 2020 => some { monthlyMinimum := 17417.5, nextAdvance := some 2393, waived := 2352 }
  | 2021 => some { monthlyMinimum := 17720.5, nextAdvance := some 2627 }
  | 2022 => some { monthlyMinimum := 19455.5, nextAdvance := some 2722 }
  | 2023 => some { monthlyMinimum := 20162, nextAdvance := some 2968 }
  | 2024 => some { monthlyMinimum := 21983.5, nextAdvance := some 3143 }
  | 2025 => some { monthlyMinimum := 23278.5, nextAdvance := some 3306, advanceWithoutMinimum := false }
  | 2026 => some { monthlyMinimum := 24483.5, nextAdvance := none, advanceWithoutMinimum := false, issued := false }
  | _ => none

/-- Radky, ktere vyplnuje OSVC. -/
structure Entries where
  /-- Radek 3, v prehledu za rok 2020 radek 12: danovy zaklad. -/
  base : Rat
  /-- Radek 4: mesice samostatne vydelecne cinnosti. -/
  active : Nat
  /-- Radek 5: z toho mesice pojisteni u teto pojistovny. -/
  insured : Nat
  /-- Radek 6: mesice, pro ktere plati minimalni vymerovaci zaklad. -/
  minimum : Nat
  /-- Radek 41: uhrn zaplacenych zaloh. -/
  paid : Int
  /-- Radek 6a: mesice s minimem od brezna do srpna 2020. -/
  waivedMinimum : Nat := 0
  /-- Radek 6b: mesice bez minima od brezna do srpna 2020. -/
  waivedOther : Nat := 0

/-- Radek 9: mesicni minimum × Radek 6. -/
def row9 (t : Printed) (e : Entries) : Rat := t.monthlyMinimum * e.minimum

/-- Radek 14: 0,50 × Radek 3 (pro < Radek 9, zapise se Radek 9). -/
def row14 (t : Printed) (e : Entries) : Rat := max (0.50 * e.base) (row9 t e)

/-- Radek 16: 0,135 × (Radek 14 × Radek 5) / Radek 4, zaokrouhleno na Kc nahoru. -/
def row16 (t : Printed) (e : Entries) : Int := (0.135 * (row14 t e * e.insured) / e.active).ceil

/-- Radek 51: 0,135 × 0,5 × Radek 3 / Radek 4, zaokrouhleno na Kc nahoru. Pri ztrate nula. -/
def row51 (e : Entries) : Int := max (0.135 * 0.5 * e.base / e.active).ceil 0

/-- Radek 40, jen za rok 2020: vypocet jako na radku 51, nejvys zaloha z minima. -/
def row40 (t : Printed) (e : Entries) : Int := min (row51 e) t.waived

/-- Radek 41a, jen za rok 2020: Radek 6a × 2 352 + Radek 6b × Radek 40. -/
def row41a (t : Printed) (e : Entries) : Int := e.waivedMinimum * t.waived + e.waivedOther * row40 t e

/-- Radek 43: Radek 41 − Radek 16, za rok 2020 (Radek 41 + Radek 41a) − Radek 16. Zaporny vysledek je doplatek. -/
def row43 (t : Printed) (e : Entries) : Int := e.paid + row41a t e - row16 t e

/-- Nova vyse zalohy. Nulu zapise ten, komu radek 51 zalohu neurcuje: OSVC, ktera uz cinnost nevykonava nebo ma jako
hlavni zdroj prijmu zamestnani, a podle prehledu za rok 2025 i kazdy, pro koho minimum neplati. S minimem se zapise
vyssi z nejnizsi zalohy a radku 51. -/
def newAdvance (t : Printed) (e : Entries) (minimum exempt : Bool) : Option Int :=
  if exempt then some 0
  else if minimum then t.nextAdvance.map fun least => max least (row51 e)
  else some (if t.advanceWithoutMinimum then row51 e else 0)

end CzForms.ZdravotniPojistne.PrehledOsvc
