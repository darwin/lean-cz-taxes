import CzTax.ListChanges

/-! Vlastni radky varianty nad zdedenym vstupem a jejich skladani. Varianta `X z A + B + C` prevezme rozbaleny vstup A,
vlastni radky variant B a C a nakonec sve vlastni. Vysledek nesmi zaviset na poradi skladanych variant. -/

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

namespace Changes

/-- Zmeny ve vlastnich polich vrstvy nahradi vyslednymi hodnotami. -/
private partial def resolve (catalog : Json) (yearly : List String) (at' : String) (p : Place) (patch : Json) :
    StateT (Array Change) (Except String) Json := do
  let change ← match marker patch, statements patch with
    | some (minus, step), _ => some <$> (p.change catalog yearly minus step).mapError fun e => s!"{at'}.{p.name}: {e}"
    | _, some entries => some <$> (p.list catalog yearly [("", entries)]).mapError fun e => s!"{at'}.{p.name}{e}"
    | _, _ => pure none
  if let some c := change then
    modify (·.push c)
    return c.after
  let .obj fields := patch | return patch
  let mut result := fields
  for (key, value) in fields.toList do
    result := result.insert key (← resolve catalog yearly at' (p.enter catalog key) value)
  return .obj result

/-- Vlastni pole vrstvy s pevnymi hodnotami a seznam provedenych zmen. -/
def fixed (catalog spec : Json) (at' : String) (base patch : Json) (yearly : List String := []) :
    Except String (Json × Array Change) :=
  (resolve catalog yearly at' { spec, base := some base } patch).run #[]

/-- Vlastni radky jedne varianty. `base` je rozbaleny vstup, ke kteremu byly zapsane. -/
structure Patch where
  owner : String
  base : Option Json
  fields : Json

private def Patch.enter (key : String) (p : Patch) : Option Patch :=
  match p.fields with
  | .obj fields => (fields.get? key).map fun value =>
    { p with base := p.base.bind fun b => (b.getObjVal? key).toOption, fields := value }
  | _ => none

/-- Skupina, ve ktere varianta meni jen nektera pole. -/
private def Patch.group (p : Patch) : Bool :=
  p.fields matches .obj _ && (marker p.fields).isNone && (statements p.fields).isNone

/-- Zapisy v seznamu. Posun cele mzdy je totez co posun kazdeho jejiho mesice. -/
private def Patch.statements (p : Patch) (months : Bool) : Option (List Json) :=
  let everyMonth := Json.mkObj [("cesta", toJson [Json.mkObj [("zapis", ""), ("kde", .arr #[])]]), ("hodnota", p.fields)]
  Changes.statements p.fields <|> if months && (marker p.fields).isSome then some [everyMonth] else none

/-- Vlastni radky skladane varianty nad dosavadnim vysledkem. V `others` jsou radky, ktere uz v nem jsou a se kterymi jeji
autor nepocital. Kde meni totez misto, sectou se jen pevne posuny a stejna hodnota zustane. Stret rozhodne az varianta,
ktera vychazi ze vsech jeho stran. Jinak by zalezelo na poradi. -/
private partial def join (catalog : Json) (p : Place) (others : List Patch) (own : Patch) :
    StateT (Array Change) (Except String) Json := do
  if others.isEmpty then
    let (value, found) ← (resolve catalog [] own.owner p own.fields).run #[]
    modify (· ++ found.map ({ · with owners := [own.owner] }))
    return value
  let all := others ++ [own]
  let unresolved := p.base.any clashed
  if all.all (·.group) && !unresolved then
    let .obj fields := own.fields | return own.fields
    let mut result := fields
    for (key, value) in fields.toList do
      let inner := (own.enter key).getD { own with fields := value }
      result := result.insert key (← join catalog (p.enter catalog key) (others.filterMap (·.enter key)) inner)
    return .obj result
  let place (x : Patch) := Json.mkObj [("varianta", toJson x.owner), ("pole", toJson p.name), ("zapis", "")]
  let done (outcome : Except String Change) (owners : List String) : StateT (Array Change) (Except String) Json := do
    let c := match outcome with
      | .ok c => c
      | .error e => { path := p.name, before := p.base.getD .null, after := clash (all.map place) e }
    modify (·.push { c with owners })
    return c.after
  if unresolved then
    let after := widened (p.base.getD .null) (place own)
    return ← done (.ok { path := p.name, before := .null, after }) [own.owner]
  let steps := all.map (marker ·.fields)
  if let (some (minus, step), true) := (marker own.fields, steps.all (·.isSome)) then
    return ← done (if steps.all fun step => step.any (fixedStep ·.2) then p.moved catalog (p.base.getD .null) minus step
      else .error (reason false true)) [own.owner]
  if let some layers := all.mapM fun x => (x.statements ((items p.spec).any (·.months))).map (x.owner, ·) then
    if all.all (·.base == own.base) then
      return ← done (({ p with base := own.base } : Place).list catalog [] layers) (layers.map (·.1))
    return ← done (.error "každá vychází z jiné podoby seznamu") [own.owner]
  let plain (x : Patch) := !x.group && (marker x.fields).isNone && (Changes.statements x.fields).isNone
  if all.all fun x => plain x && same x.fields own.fields then return own.fields
  done (.error (reason (all.any (·.fields.isNull)) false)) [own.owner]

/-- Zaklad s radky vsech skladanych variant. `applied` jsou radky, ze kterych uz vznikl zaklad. -/
def combine (catalog spec base : Json) (applied : List Patch) (parts : List (List Patch)) :
    Except String (Json × List Patch × Array Change) := do
  let mut value := base
  let mut applied := applied
  let mut changes := #[]
  for patches in parts do
    let some own := patches.getLast? | continue
    let others := applied.filter fun p => !patches.any (·.owner == p.owner)
    let (patch, found) ← (join catalog { spec, base := some value } others own).run #[]
    value := mergePatch value patch
    applied := applied ++ [own]
    changes := changes ++ found
  -- Meze musi splnit az soucet posunu, jinak by zalezelo na poradi variant.
  for path in (changes.toList.map (·.path)).eraseDups do
    let keys := path.splitOn "."
    let found := (applied.filterMap fun patch => keys.foldlM (fun p key => p.enter key) patch).filter
      fun p => (marker p.fields).isSome
    let before := (found.head?.bind (·.base)).getD .null
    let place := Place.find catalog spec value path
    if let .error why := place.checked catalog before (place.base.getD .null) then
      let clashed := clash (limits := true) (why := why) (found.map fun p =>
        Json.mkObj [("varianta", toJson p.owner), ("pole", toJson path), ("zapis", "")])
      value := mergePatch value (keys.foldr (fun key inner => Json.mkObj [(key, inner)]) clashed)
  return (value, applied, changes)

/-- Strety, ktere nerozhodly ani vlastni radky. -/
partial def clashes (path : String) (value : Json) : List Json :=
  match value with
  | .obj fields =>
    match fields.get? "$stret" with
    | some clash => [clash.setObjVal! "pole" (toJson path)]
    | none => fields.toList.flatMap fun (key, inner) => clashes (if path.isEmpty then key else s!"{path}.{key}") inner
  | .arr values => values.toList.zipIdx.flatMap fun (inner, i) => clashes s!"{path}[{i}]" inner
  | _ => []

end Changes

end CzTax
