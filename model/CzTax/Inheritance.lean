import CzTax.Composition

/-! Dedeni vstupu mezi variantami a mezi roky. Castky a pripustnost poli kontroluje az vypocet. -/

namespace CzTax

open Lean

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

/-- Rozbalena varianta nebo rok a zmeny zdedenych hodnot, ktere k nim vedly. `patches` jsou vlastni radky vsech variant,
ze kterych je varianta odvozena, `clashes` strety skladanych variant, ktere nerozhodla. `error` ma jen kombinace
pruzkumu, jejiz zmenu nejde provest. -/
structure Layer where
  name : String
  value : Json
  changes : Array Change := #[]
  patches : List Changes.Patch := []
  clashes : List Json := []
  error : Option String := none

/-- Objekt bez pole na dane ceste. Kdyz v nem pole neni, zustane beze zmeny. -/
private def withoutField (value : Json) : List String → Json
  | [] => value
  | [key] => match value with
    | .obj fields => .obj (fields.erase key)
    | _ => value
  | key :: rest => match value.getObjVal? key with
    | .ok child => value.setObjVal! key (withoutField child rest)
    | .error _ => value

/-- Samotne dedeni pro vyber varianty z rozepsaneho dokumentu. Teprve vybrane
vstupy projdou kontrolou a vypoctem, podklad muze jeste obsahovat otaznik. -/
private def variantLayers (value : Json) (allowUnnamed : Bool) : Except String (List Layer) := do
  let root ← inputObj "$" (← InputNames.normalize value .draft) ["varianty", "subjekty", "pruzkumy"]
  let .arr vs := root.field "varianty" .null | throw "$.varianty musí být seznam"
  let catalog ← InputNames.catalog
  let spec := Changes.root (root.fields.get? "subjekty")
  let mut layers : List Layer := []
  for (v, i) in vs.toList.zipIdx do
    let path := s!"$.varianty[{i}]"
    let fallback := if allowUnnamed then Json.str s!"varianta {i + 1}" else Json.null
    let .str name := (v.getObjVal? "nazev").toOption.getD fallback | throw s!"{path}.nazev musí být text"
    let earlier (name : String) := layers.find? (·.name == name)
    if (earlier name).isSome then throw s!"{path}.nazev se opakuje, zvolte jedinečné názvy variant"
    let some base := (v.getObjValAs? String "zaklad").toOption.bind earlier
      | let (value, _) ← expandBase path v []
        layers := layers ++ [{ name, value }]
    let parts ← ((v.getObjValAs? (List String) "slozky").toOption.getD []).mapM fun part =>
      match (earlier part).map (·.patches) with
      | some (first :: rest) => pure (first :: rest)
      | _ => throw s!"{path}.slozky: {part} není dřívější odvozená varianta"
    let entered := ["slozky", "kombinace"].foldl (withoutField · [·]) v
    let layer : Except String Layer := do
      let (start, patches, joined) ← Changes.combine catalog spec base.value base.patches parts
      let (patch, changes) ← Changes.fixed catalog spec path start entered
      let (value, _) ← expandBase path patch [(base.name, start, i, 1)]
      let own := ["nazev", "zaklad"].foldl (withoutField · [·]) entered
      return { name, value, changes := joined ++ changes, patches := patches ++ [⟨name, some start, own⟩]
               clashes := if parts.isEmpty then [] else Changes.clashes "" value }
    -- Jedina kombinace pruzkumu mimo meze pole nesmi zastavit ostatni.
    let trial := (v.getObjVal? "kombinace").isOk
    layers := layers ++ [← layer.tryCatch fun e =>
      if trial then pure { name, value := .null, error := some e } else throw e]
  return layers

def expandedValues (value : Json) (allowUnnamed := false) : Except String (List Json) :=
  (·.map Layer.value) <$> variantLayers value allowUnnamed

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
private def yearLayers (rows : Array Json) : Except String (List Layer) := do
  let yearly ← (← InputNames.catalog).getObjValAs? (List String) "neprenasiSe"
  let mut layers : List Layer := []
  for (row, i) in rows.toList.zipIdx do
    let entry ← inputObj s!"roky[{i}]" row ["rok", "varianta", "zmeny"]
    let year := toString (← requiredAmount entry "rok")
    let layer ← match entry.fields.get? "varianta", entry.fields.get? "zmeny", layers.head? with
      | some full, none, _ => pure { name := year, value := full }
      | none, some patch, some before =>
        let base := if before.name == "2020" then earlierLoans before.value else before.value
        let kept := withoutDecember (yearly.foldl (fun acc key => withoutField acc (key.splitOn ".")) base)
        let (patch, changes) ← Changes.fixed (← InputNames.catalog) (Changes.root none) s!"rok {year}: $" kept patch yearly
        pure { name := year, value := mergePatch kept patch, changes }
      | _, _, _ => throw s!"{entry.path}: zadejte jedno z polí varianta a zmeny, u prvního roku variantu"
    layers := layer :: layers
  return layers.reverse

private def layers (value : Json) : Except String (List Layer) :=
  match value.getObjVal? "roky" with
  | .ok (.arr rows) => yearLayers rows
  | _ => variantLayers value false

def expandNamed (value : Json) : Except String String := do
  return (toJson ((← layers value).map Layer.value)).compress

/-- Volby pruzkumu zapsane jako zmeny proti jeho zakladu. Chybny zaklad nebo pole ohlasi az nacteni pruzkumu. -/
private def surveyChanges (value : Json) (variants : List Layer) : Except String (List (List Change)) := do
  let items (parent : Json) (key : String) := match parent.getObjVal? key with
    | .ok (.arr values) => values.toList.zipIdx
    | _ => []
  let spec := Changes.root (value.getObjVal? "subjekty").toOption
  (items value "pruzkumy").mapM fun (plan, i) => do
    let base := (plan.getObjValAs? String "zaklad").toOption.bind fun name => variants.find? (·.name == name)
    let found ← (items plan "volby").mapM fun (option, j) => do
      let steps := (items option "hodnoty").mapM (Changes.marker ·.1)
      match base, option.getObjValAs? String "pole", steps with
      | some base, .ok field, some (step :: rest) =>
        some <$> Changes.choice spec s!"$.pruzkumy[{i}].volby[{j}]" ("udaje." ++ field) base.value (step :: rest)
      | _, _, _ => pure none
    return found.filterMap id

/-- Zmeny zdedenych hodnot po variantach nebo letech a po pruzkumech, ve stejnem poradi jako na vstupu. Vedle nich strety,
ktere skladane varianty nechaly bez rozhodnuti, a kombinace pruzkumu, ktere slozit nejde. -/
def changedFields (value : Json) : Except String String := do
  let found ← layers value
  let clashes := found.zipIdx.flatMap fun (layer, i) => layer.clashes.map (·.setObjVal! "oddil" (toJson i))
  let failed := found.zipIdx.filterMap fun (layer, i) => layer.error.map fun e =>
    Json.mkObj [("oddil", toJson i), ("zprava", toJson e)]
  return (Json.mkObj [("oddily", toJson (found.map (·.changes.map Change.json))),
    ("pruzkumy", toJson ((← surveyChanges value found).map (·.map Change.json))), ("strety", toJson clashes),
    ("chyby", toJson failed)]).compress

end CzTax
