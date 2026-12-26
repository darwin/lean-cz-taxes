import CzTax.Changes

/-! Zmeny zdedeneho seznamu. Prekladac posila pod znackou `$seznam` vsechny zapisy, ktere se seznamu v jedne variante
tykaji. Kazdy se vztahuje k seznamu v zakladu, na jejich poradi proto nezalezi a dva nesmeji menit totez misto.
Vysledkem je cely novy seznam a puvod kazde jeho casti. -/

namespace CzTax.Changes

open Lean

/-- Krok k casti seznamu. Radek ma poradi podle zakladu. -/
private inductive Step where
  | field (name : String)
  | row (index : Nat)
  deriving BEq

private inductive Edit where
  | set (value : Json) (change : Option Change := none)
  | remove
  | append (items : List Json)
  | drop (items : List Json)

/-- Dopad zapisu na jedno misto. `texts` je zneni zapisu po krocich, ktere k mistu jeste zbyvaji. -/
private structure Target where
  statement : Nat
  path : List Step
  texts : List String
  edit : Edit

private def Target.under (step : Step) (t : Target) : Option Target :=
  match t.path with
  | first :: rest => if first == step then some { t with path := rest, texts := t.texts.drop 1 } else none
  | [] => none

/-- Pridani a ubrani polozek se snese se zmenou jednotliveho radku i navzajem. -/
private def Target.overlaps (a b : Target) : Bool :=
  let whole (t : Target) := match t.edit with
    | .append _ | .drop _ => false
    | _ => true
  match a.edit, b.edit with
  | .append _, .append _ | .drop _, .drop _ => a.path == b.path
  | _, _ => (whole a && a.path.isPrefixOf b.path) || (whole b && b.path.isPrefixOf a.path)

private def same (a b : Json) : Bool :=
  match a, b with
  | .num x, .num y => rational x == rational y
  | _, _ => a == b

private def isObject : Json → Bool
  | .obj _ => true
  | _ => false

/-- Radky zdedeneho seznamu a jejich mista v nem. Hodnota pro cely rok nebo pololeti se rozepise na mesice. -/
private def rows (yearly : List String) (p : Place) : Except String (List (Place × String)) := do
  let base ← p.value yearly
  let some kind := items p.spec | throw "pole není seznam. Řádky ani položky v něm měnit nelze."
  let row (value : Json) (origin : String) : Place × String :=
    ({ spec := kind.spec, path := p.path, base := some value, month := kind.months }, origin)
  let listed (values : Array Json) := values.toList.zipIdx.map fun (value, i) => row value s!"[{i}]"
  match kind.months, base with
  | false, .arr values => return listed values
  | true, .arr #[a, b] => return List.replicate 6 (row a "[0]") ++ List.replicate 6 (row b "[1]")
  | true, .arr values =>
    if values.size != 12 then throw "v základu nejsou dvě pololetí ani dvanáct měsíců"
    return listed values
  | true, _ => return List.replicate 12 (row base "")
  | false, .obj _ =>
    let named := (options p.spec).any fun
      | .obj kind => kind.contains "mapa"
      | _ => false
    throw (if named then "řádky mají v základu jména. Pište je do cesty místo výběru, nový řádek pod vlastním jménem."
      else "v základu je jediný záznam. Změňte přímo jeho pole, nebo zapište celý seznam pomocí =.")
  | false, _ => throw s!"základ {shown base} není seznam"

/-- Vstup do radku. Cislo u mesice je jeho castka, stejne ho cte i vypocet mzdy. Nula je mesic bez smlouvy. -/
private def inside (p : Place) : Place :=
  match p.month, p.base with
  | true, some (.num x) => if x.mantissa == 0 then p else { p with base := some (Json.mkObj [("castka", .num x)]) }
  | _, _ => p

/-- Hodnota, podle ktere se radek vybira. Vynechane pole ma vychozi hodnotu z katalogu. -/
private def cell (catalog : Json) (index : Nat) (row : Place) (key : String) : Option Json :=
  if row.month then some (toJson (index + 1)) else
    (row.base.bind fun value => (value.getObjVal? key).toOption) <|>
      ((child catalog row.spec key).bind fun spec => (spec.getObjVal? "vychozi").toOption)

private def described (combination : List (String × Json)) : String :=
  String.intercalate ", " (combination.map fun (key, value) => s!"{key} = {shown value}")

/-- Pole, ktere vybrane radky odlisi. Prednost ma povinne pole s ruznou hodnotou v kazdem z nich. -/
private def distinguishing (catalog : Json) (found : List (Nat × Place)) : Option String :=
  let keys := match found.head?.bind (·.2.base) with
    | some (.obj fields) => fields.toList.map Prod.fst
    | _ => []
  let values (key : String) := (found.filterMap fun (i, row) => cell catalog i row key).map shown
  let simple := keys.filter fun key => found.all fun (_, row) =>
    ((child catalog row.spec key).bind (scalar catalog)).isSome
  let unique := simple.filter fun key => (values key).eraseDups.length == found.length
  let required (key : String) := found.any fun (_, row) =>
    ((child catalog row.spec key).bind fun spec => (spec.getObjVal? "povinne").toOption).isSome
  unique.find? required <|> unique.head? <|> simple.find? fun key => (values key).eraseDups.length > 1

/-- Podminky vyberu z jednoho zapisu v poradi, v jakem je uzivatel uvedl. -/
private def conditions (selection : Json) : List (String × List Json) :=
  let entries := (selection.getObjVal? "kde" >>= (·.getArr?)).toOption.getD #[]
  entries.toList.filterMap fun entry => do
    let key ← (entry.getObjValAs? String "pole").toOption
    let values ← (entry.getObjVal? "hodnoty" >>= (·.getArr?)).toOption
    return (key, values.toList)

/-- Vybrane radky s popisem do hlaseni. Kazda vyjmenovana kombinace musi urcit prave jeden radek,
jinak by zmena mohla bez upozorneni zasahnout jiny nebo zadny. Prazdny vyber znamena vsechny radky. -/
private def select (catalog : Json) (yearly : List String) (p : Place) (selection : Json) :
    Except String (List (Nat × Place × String)) := do
  let rows := (← rows yearly p).zipIdx.map fun ((row, _), i) => (i, row)
  let some (_, first) := rows.head? | throw "seznam je v základu prázdný"
  let chosen := conditions selection
  if chosen.isEmpty then
    return rows.map fun (i, row) => (i, row, if row.month then s!"mesic = {i + 1}" else s!"řádek {i + 1}")
  for (key, _) in chosen do
    if first.month then
      if key != "mesic" then throw "měsíce vyberte podle mesic, například [mesic = 7..12]"
    else
      let some (.obj fields) := first.base | throw "položky seznamu nemají pole. Všechny vyberete pomocí []."
      match child catalog first.spec key with
      | some spec => if (scalar catalog spec).isNone then throw s!"podle pole {key} vybírat nelze, nemá jednoduchou hodnotu"
      | none =>
        -- Neznamy klic v zakladu ohlasi nacteni vstupu primo v jeho radku.
        unless rows.any fun (i, row) => (cell catalog i row key).isSome do
          throw s!"řádek nemá pole {key}{keyHint key (fields.toList.map Prod.fst) []}"
  let combinations := chosen.foldr (init := [[]]) fun (key, values) rest =>
    values.flatMap fun value => rest.map ((key, value) :: ·)
  combinations.mapM fun combination => do
    let mut found := rows
    let mut used := []
    for (key, value) in combination do
      let next := found.filter fun (i, row) => (cell catalog i row key).any (same value)
      if next.isEmpty then
        let present := ((found.filterMap fun (i, row) => cell catalog i row key).map shown).eraseDups
        let known := String.intercalate ", " (present.take 12) ++ if present.length > 12 then " a další" else ""
        let scope := if used.isEmpty then "V základu je" else s!"Pro {described used} je v základu"
        throw (s!"výběru {described combination} neodpovídá žádný řádek. " ++
          if present.isEmpty then s!"Pole {key} v základu vyplněné není." else s!"{scope} {key} = {known}.")
      used := used ++ [(key, value)]
      found := next
    match found with
    | [(i, row)] => return (i, row, described combination)
    | _ =>
      let advice := match distinguishing catalog found with
        | some key => s!"Doplňte do něj {key}."
        | none => "Řádky se neliší, zapište celý seznam pomocí =."
      throw s!"výběru {described combination} odpovídá víc řádků, celkem {found.length}. {advice}"

private def itemMarker (value : Json) : Option (Bool × List Json) :=
  let listed : Json → List Json
    | .arr items => items.toList
    | other => [other]
  match value with
  | .obj fields => ((fields.get? "$pridej").map fun v => (false, listed v)) <|>
      ((fields.get? "$odeber").map fun v => (true, listed v))
  | _ => none

/-- Pridane polozky a ubrane hodnoty. V seznamu bez opakovani nesmi pridana polozka uz byt, ubrana musi byt prave jednou. -/
private def members (yearly : List String) (p : Place) (minus : Bool) (values : List Json) : Except String Edit := do
  let found ← rows yearly p
  if found.any (·.1.month) then throw "měsíců je vždy dvanáct. Změňte je výběrem, například [mesic = 7..12]."
  let current := found.filterMap (·.1.base)
  let known := values.filter (· != .str "?")
  if minus then
    if current.any isObject then throw s!"řádky odeberte výběrem, tedy odeber {p.shortName}[pole = hodnota]"
    for (value, i) in known.zipIdx do
      let count := current.countP (same value)
      if count == 0 then throw s!"položka {shown value} v základu není"
      if count > 1 then throw s!"položka {shown value} je v základu víckrát. Zapište celý seznam pomocí =."
      if (known.take i).any (same value) then throw s!"položku {shown value} odebíráte dvakrát"
    return .drop known
  let unique := (p.spec.getObjVal? "jedinecne").isOk || (items p.spec).any (·.spec == typed (.str "mesic"))
  if unique then
    for (value, i) in known.zipIdx do
      if current.any (same value) then throw s!"položka {shown value} už v základu je"
      if (known.take i).any (same value) then throw s!"položku {shown value} přidáváte dvakrát"
  return .append values

/-- Vlastni zmena jednoho mista. Objekt meni jen uvedena pole, stejne jako jinde ve variante. -/
private partial def edits (catalog : Json) (yearly : List String) (p : Place) (value : Json) :
    Except String (List (List Step × Edit)) := do
  if value.isNull then
    if p.month then throw "měsíců je vždy dvanáct. Měsíc bez smlouvy zapište jako = 0."
    if p.base.isNone then throw "takové pole v základu není, nelze ho odebrat"
    return [([], .remove)]
  if let some (minus, step) := marker value then
    let c ← p.change catalog yearly minus step
    return [([], .set c.after (some c))]
  if let some (minus, values) := itemMarker value then
    if p.base == some (.str "?") then return []
    return [([], ← members yearly p minus values)]
  match value with
  | .obj fields =>
    let parts ← fields.toList.mapM fun (key, inner) =>
      (·.map fun (path, edit) => (Step.field key :: path, edit)) <$> edits catalog yearly ((inside p).enter catalog key) inner
    return parts.flatten
  | _ => return [([], .set value)]

/-- Mista zakladu, na ktera zapis dopada. Neznamy seznam zustane neznamy. -/
private partial def locate (catalog : Json) (yearly : List String) (p : Place) (steps : List Json) (value : Json) :
    Except String (List (List Step × Edit)) := do
  match steps with
  | [] => edits catalog yearly p value
  | .str key :: rest =>
    return (← locate catalog yearly ((inside p).enter catalog key) rest value).map fun (path, edit) =>
      (.field key :: path, edit)
  | selection :: rest =>
    if p.base == some (.str "?") then return []
    let found ← select catalog yearly p selection
    let parts ← found.mapM fun (i, row, label) => do
      let inner ← (locate catalog yearly row rest value).mapError fun e => if found.length == 1 then e else s!"{label}: {e}"
      return inner.map fun (path, edit) => (Step.row i :: path, edit)
    return parts.flatten

/-- Cast noveho seznamu. `base` je jeji misto v zakladu, `steps` zapisy, ktere ji zmenily nebo pridaly. -/
private structure Part where
  path : String
  base : Option String
  steps : List Json := []

private def Part.json (p : Part) : Json :=
  Json.mkObj ([("pole", toJson p.path), ("zapisy", toJson p.steps)] ++ (p.base.map fun x => ("z", toJson x)).toList)

private def Part.within (path base : String) (p : Part) : Part :=
  { p with path := path ++ p.path, base := p.base.map (base ++ ·) }

/-- Radky a hodnoty uvnitr hodnoty pod stejnymi cestami, jake jim dava prekladac. Seznam bez radku je jedina hodnota. -/
private partial def places (value : Json) : List String :=
  match value with
  | .obj fields => if fields.isEmpty then [""] else
      fields.toList.flatMap fun (key, inner) => (places inner).map (s!".{key}" ++ ·)
  | .arr values => if !values.any isObject then [""] else
      values.toList.zipIdx.flatMap fun (inner, i) =>
        (if isObject inner then [s!"[{i}]"] else []) ++ (places inner).map (s!"[{i}]" ++ ·)
  | _ => [""]

/-- Hodnota uvedena primo v zapisu, `at'` je jeji misto v nem. -/
private def written (statement : Nat) (at' : String) (value : Json) : List Part :=
  (places value).map fun path =>
    ⟨path, none, [Json.mkObj [("zapis", toJson statement), ("misto", toJson (at' ++ path))]]⟩

/-- Zmena zdedene hodnoty. Presny vysledek podilu uvedeme, jen kdyz je pro vsechna zmenena mista stejny. -/
private def shift (t : Target) (before : Json) (exact : List (Option JsonNumber)) : Json :=
  let precise := match exact.eraseDups with
    | [some x] => [("presne", Json.num x)]
    | _ => []
  Json.mkObj ([("zapis", toJson t.statement), ("pred", before), ("vyber", toJson (String.join t.texts))] ++ precise)

mutual

/-- Nova hodnota mista po vsech zapisech a puvod jejich casti. -/
private partial def rebuild (catalog : Json) (p : Place) (targets : List Target) : Option Json × List Part :=
  let whole := targets.findSome? fun t => match t.path, t.edit with
    | [], .remove => some (none, [])
    | [], .set value (some c) => some (some value, [⟨"", some "", [shift t c.before [c.exact]]⟩])
    | [], .set value none => some (some value, written t.statement "" value)
    | _, _ => none
  let listed := targets.any fun t => match t.path with
    | .field _ :: _ => false
    | _ => true
  if targets.isEmpty then
    (p.base, (p.base.map places).getD [] |>.map fun path => ⟨path, some path, []⟩)
  else whole.getD (if listed then rebuildList catalog p targets else rebuildObject catalog p targets)

private partial def rebuildObject (catalog : Json) (p : Place) (targets : List Target) : Option Json × List Part :=
  let p := inside p
  let old := match p.base with
    | some (.obj fields) => fields.toList.map Prod.fst
    | _ => []
  let new := targets.filterMap fun t => match t.path with
    | .field key :: _ => some key
    | _ => none
  let entries := (old ++ new).eraseDups.filterMap fun key =>
    let (value, parts) := rebuild catalog (p.enter catalog key) (targets.filterMap (·.under (.field key)))
    value.map fun v => ((key, v), parts.map (Part.within s!".{key}" s!".{key}"))
  (some (Json.mkObj (entries.map (·.1))), entries.flatMap (·.2))

private partial def rebuildList (catalog : Json) (p : Place) (targets : List Target) : Option Json × List Part :=
  let dropped := targets.flatMap fun t => match t.edit with
    | .drop values => if t.path.isEmpty then values else []
    | _ => []
  let added := targets.flatMap fun t => match t.edit with
    | .append values => if t.path.isEmpty then values.zipIdx.map fun (value, i) => (value, t.statement, i) else []
    | _ => []
  let kept := ((rows [] p).toOption.getD []).zipIdx.filterMap fun ((row, origin), i) =>
    if dropped.any fun value => row.base.any (same value) then none else
      let (value, parts) := rebuild catalog row (targets.filterMap (·.under (.row i)))
      value.map fun v => (v, origin, parts)
  let values := kept.map (·.1) ++ added.map (·.1)
  let after := Json.arr values.toArray
  if values.any isObject then
    -- Vedle poli ma vlastni misto i radek sam. Ukazuje na nej chyba, ktera se netyka jedineho pole.
    let inherited : List (List Part) := kept.map fun (value, origin, parts) =>
      (if isObject value then ⟨"", some "", []⟩ :: parts else parts).map (Part.within "" origin)
    let new : List (List Part) := added.map fun (value, statement, i) =>
      (if isObject value then written statement s!"[{i}]" .null else []) ++ written statement s!"[{i}]" value
    (some after, (inherited ++ new).zipIdx.flatMap fun (parts, i) => parts.map (Part.within s!"[{i}]" ""))
  else
    -- Seznam bez radku ukazujeme jako jednu hodnotu. Zapisy na nej navazuji v poradi, v jakem stoji. Jen odebrani vsech
    -- polozek patri na zacatek, jinak by zakrylo puvod tech pridanych.
    let (removals, others) := targets.partition fun t => match t.edit with
      | .remove => true
      | _ => false
    let order := ((removals ++ others).map (·.statement)).eraseDups
    let steps := order.zipIdx.filterMap fun (statement, i) => do
      let own := targets.filter (·.statement == statement)
      let before := (rebuild catalog p (targets.filter fun t => (order.take i).contains t.statement)).1
      return shift (← own.head?) (before.getD .null) (own.map fun t => match t.edit with
        | .set _ (some c) => c.exact
        | _ => none)
    let inherits := kept.isEmpty || !dropped.isEmpty || !added.isEmpty ||
      kept.any fun (_, _, parts) => parts.any (·.base.isSome)
    (some after, [⟨"", if inherits then some "" else none, steps⟩])

end

/-- Zapisy ve zdedenem seznamu, ktere prekladac sebral z jedne vrstvy. -/
def statements (patch : Json) : Option (List Json) :=
  match patch with
  | .obj fields => (fields.get? "$seznam").bind fun
    | .arr entries => some entries.toList
    | _ => none
  | _ => none

/-- Novy seznam po vsech zapisech jedne varianty nebo roku. Hlaseni zacina znenim zapisu. -/
def Place.list (catalog : Json) (yearly : List String) (p : Place) (entries : List Json) : Except String Change := do
  let mut targets : List Target := []
  let mut texts : List String := []
  for (entry, statement) in entries.zipIdx do
    let steps := ((entry.getObjVal? "cesta" >>= (·.getArr?)).toOption.getD #[]).toList
    let parts := steps.map fun
      | .str key => "." ++ key
      | selection => (selection.getObjValAs? String "zapis").toOption.getD "[]"
    let text := String.join parts
    let found ← (locate catalog yearly p steps ((entry.getObjVal? "hodnota").toOption.getD .null)).mapError
      fun e => s!"{text}: {e}"
    for (path, edit) in found do
      let target : Target := ⟨statement, path, parts, edit⟩
      if let some other := targets.find? fun t => t.statement != statement && t.overlaps target then
        throw s!"{text}: totéž místo mění i zápis {p.shortName}{texts[other.statement]?.getD ""}"
      targets := targets ++ [target]
    texts := texts ++ [text]
  let (after, parts) := rebuild catalog p targets
  return { path := p.name, before := p.base.getD .null, after := after.getD .null
           parts := some (toJson (parts.map Part.json)) }

end CzTax.Changes
