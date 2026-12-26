import CzTax.Input
import CzTax.InputNames

/-! Dedeni vstupu mezi variantami a mezi roky. Castky a pripustnost poli kontroluje az vypocet. -/

namespace CzTax

open Lean

/-- RFC 7396: objekty se slucuji do hloubky, klic s hodnotou null se odstrani, jina hodnota vcetne seznamu nahradi puvodni. -/
partial def mergePatch (base patch : Json) : Json :=
  match patch with
  | .obj fields =>
    let start := match base with
      | .obj b => b.toList
      | _ => []
    Json.mkObj <| fields.toList.foldl (init := start) fun acc (key, value) =>
      let rest := acc.filter (·.1 != key)
      if value.isNull then rest else rest ++ [(key, mergePatch ((acc.lookup key).getD .null) value)]
  | other => other

/-- Varianta s klicem `zaklad` prevezme vstup drivejsi varianty a zmeni jen uvedena pole. -/
def expandBase (path : String) (value : Json) (earlier : List (String × Json × Nat × Nat)) :
    Except String (Json × Option (Nat × Nat)) := do
  let .ok fields := value.getObj? | return (value, none)
  let some ref := fields.get? "zaklad" | return (value, none)
  let .str name := ref | throw s!"{path}.zaklad musí být název dřívější varianty"
  match earlier.filter (·.1 == name) with
  | [(_, base, first, count)] =>
    let patch := Json.mkObj (fields.toList.filter (·.1 != "zaklad"))
    let inherited := match base with
      | .obj b => Json.mkObj (b.toList.filter (·.1 != "nazev"))
      | other => other
    return (mergePatch inherited patch, some (first, count))
  | [] => throw s!"{path}.zaklad: dřívější varianta {name} neexistuje"
  | _ => throw s!"{path}.zaklad: název {name} má více dřívějších variant"

/-- Samotne dedeni pro vyber varianty z rozepsaneho dokumentu. Teprve vybrane
vstupy projdou kontrolou a vypoctem, podklad muze jeste obsahovat otaznik. -/
def expandedValues (value : Json) (allowUnnamed := false) : Except String (List Json) := do
  let root ← inputObj "$" (← InputNames.normalize value .draft) ["varianty"]
  let .arr vs := root.field "varianty" .null | throw "$.varianty musí být seznam"
  let mut earlier : List (String × Json × Nat × Nat) := []
  for (v, i) in vs.toList.zipIdx do
    let path := s!"$.varianty[{i}]"
    let fallback := if allowUnnamed then Json.str s!"varianta {i + 1}" else Json.null
    let .str name := (v.getObjVal? "nazev").toOption.getD fallback | throw s!"{path}.nazev musí být text"
    if earlier.any (·.1 == name) then throw s!"{path}.nazev se opakuje, zvolte jedinečné názvy variant"
    let (expanded, _) ← expandBase path v earlier
    earlier := earlier ++ [(name, expanded, i, 1)]
  return earlier.map (·.2.1)

/-- Objekt bez pole na dane ceste. Kdyz v nem pole neni, zustane beze zmeny. -/
private def withoutField (value : Json) : List String → Json
  | [] => value
  | [key] => match value with
    | .obj fields => .obj (fields.erase key)
    | _ => value
  | key :: rest => match value.getObjVal? key with
    | .ok child => value.setObjVal! key (withoutField child rest)
    | .error _ => value

/-- Uverum z doby do konce roku 2020 zustava puvodni limit uroku, od roku 2021 pro ne jsou samostatna pole. -/
private def earlierLoans (value : Json) : Json :=
  [("uroky", "urokyStare"), ("urokyMesicu", "urokyStareMesicu")].foldl (init := value) fun acc (old, name) => Id.run do
    let .ok (.obj fields) := acc.getObjVal? "odpocty" | return acc
    let some amount := fields.get? old | return acc
    let rest := fields.erase old
    let keep := natValue amount == some 0 && rest.contains name
    return acc.setObjVal! "odpocty" (.obj (if keep then rest else rest.insert name amount))

/-- Prispevek na sporeni za prosinec lonskeho roku nalezi jen k roku, ve kterem byl zaplaceny. -/
private def withoutDecember (value : Json) : Json := Id.run do
  let .ok work := value.getObjVal? "prace" | return value
  let .ok (.arr claims) := work.getObjVal? "prispevekNaSporeni" | return value
  let kept := claims.map (withoutField · ["zaProsinec"])
  return value.setObjVal! "prace" (work.setObjVal! "prispevekNaSporeni" (.arr kept))

/-- Rada let: rok se zmenami prevezme rozbaleny vstup predchoziho roku krome poli, ktera patri jen svemu roku. -/
def expandedYears (rows : Array Json) : Except String (List Json) := do
  let yearly := (← (← InputNames.catalog).getObjValAs? (List String) "neprenasiSe").map (·.splitOn ".")
  let mut done : List (Int × Json) := []
  for (row, i) in rows.toList.zipIdx do
    let entry ← inputObj s!"roky[{i}]" row ["rok", "varianta", "zmeny"]
    let year ← requiredAmount entry "rok"
    let value ← match entry.fields.get? "varianta", entry.fields.get? "zmeny", done.head? with
      | some full, none, _ => pure full
      | none, some patch, some (before, base) =>
        let base := if before == 2020 then earlierLoans base else base
        pure (mergePatch (withoutDecember (yearly.foldl withoutField base)) patch)
      | _, _, _ => throw s!"{entry.path}: zadejte jedno z polí varianta a zmeny, u prvního roku variantu"
    done := (year, value) :: done
  return (done.map (·.2)).reverse

def expandNamed (value : Json) : Except String String := do
  let values ← match value.getObjVal? "roky" with
    | .ok (.arr rows) => expandedYears rows
    | _ => expandedValues value
  return (toJson values).compress

end CzTax
