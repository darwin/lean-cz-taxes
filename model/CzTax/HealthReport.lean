import CzTax.Input
import CzForms
import CzLaw.ZdravotniPojistne.Osvc.Advances

/-! Radky prehledu pro zdravotni pojistovnu z vyplnenych radku. Pocita je `CzForms`, k nove zaloze pridame i castku
podle zakona. -/

namespace CzTax.HealthReport

open Lean (Json toJson)
open CzForms.ZdravotniPojistne.PrehledOsvc

/-- Danovy zaklad ma v prehledu za rok 2020 cislo 12, pozdeji 3. -/
def baseRow (year : Nat) : String := if year == 2020 then "12" else "3"

/-- Zaklad je na halere, jeho polovina na tisiciny. Cislo proto zapiseme presne. -/
private def money (x : Rat) : Json := if x.den == 1 then toJson x.num else Json.num ⟨(x * 1000).num, 3⟩

def command (data : Json) : Except String String := do
  let root ← inputObj "$" data ["rok", "radky"]
  let year := (← requiredAmount root "rok").toNat
  let some t := printed year | throw s!"přehled pro zdravotní pojišťovnu počítáme za roky 2020 až 2026, ne za rok {year}"
  let relief := if year == 2020 then ["6a", "6b"] else []
  let rows ← root.object "radky" ([baseRow year, "4", "5", "6", "41"] ++ relief)
  for key in [baseRow year, "4", "5", "6"] do
    if (rows.fields.get? key).isNone then throw s!"{rows.path}.{key}: řádek chybí"
  let paid ← optionalAmount rows "41"
  let e : Entries := {
    base := ← preciseAmount rows (baseRow year) 2 (signed := true), active := ← monthsPaid rows "4", insured := ← monthsPaid rows "5"
    minimum := ← monthsPaid rows "6", paid := paid.getD 0
    waivedMinimum := ← monthsPaid rows "6a" 0, waivedOther := ← monthsPaid rows "6b" 0 }
  if e.active == 0 then throw s!"{rows.path}.4: přehled potřebuje aspoň jeden měsíc činnosti"
  if e.active < e.insured then throw s!"{rows.path}.5 nesmí být vyšší než řádek 4"
  if e.active < e.minimum then throw s!"{rows.path}.6 nesmí být vyšší než řádek 4"
  if min 6 e.insured < e.waivedMinimum + e.waivedOther then
    throw s!"{rows.path}: řádky 6a a 6b mají dohromady nejvýš šest měsíců a ne víc než řádek 5"
  let law := (CzLaw.Zdp.Dpfo.Params.ofYear? (year + 1)).map fun next => Json.mkObj ([("sMinimem", true), ("bezMinima", false)].map
    fun (key, minimum) => (key, toJson (CzLaw.ZdravotniPojistne.Osvc.ordinaryAdvance next minimum (some ⟨row14 t e, e.active⟩))))
  return (Json.mkObj [("rok", toJson year), ("vydano", toJson t.issued),
    ("radky", Json.mkObj ([(baseRow year, money e.base), ("4", toJson e.active), ("5", toJson e.insured), ("6", toJson e.minimum),
        ("9", money (row9 t e)), ("14", money (row14 t e)), ("16", toJson (row16 t e)), ("51", toJson (row51 e))] ++
      (if paid.isSome then [("41", toJson e.paid), ("43", toJson (row43 t e))] else []) ++
      if year == 2020 then [("6a", toJson e.waivedMinimum), ("6b", toJson e.waivedOther), ("40", toJson (row40 t e)),
        ("41a", toJson (row41a t e))] else [])),
    ("novaZaloha", Json.mkObj [("sMinimem", toJson (newAdvance t e true false)), ("bezMinima", toJson (newAdvance t e false false)),
      ("podleZakona", toJson law)])]).compress

end CzTax.HealthReport
