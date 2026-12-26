import CzTax.Changes

/-! Zmeny zdedeneho seznamu. Prekladac posila pod znackou `$seznam` vsechny zapisy, ktere se seznamu v jedne variante
tykaji. Kazdy se vztahuje k seznamu v zakladu, na jejich poradi proto nezalezi a dva nesmeji menit totez misto.
Vysledkem je cely novy seznam a puvod kazde jeho casti. Stejne se spoji i zapisy skladanych variant, tam se navic
pevne posuny na temze miste sectou a rozpor zustane jako stret. -/

namespace CzTax.Changes

open Lean

/-- Krok k casti seznamu. Radek ma poradi podle zakladu. -/
private inductive Step where
  | field (name : String)
  | row (index : Nat)
  deriving BEq

/-- Zmena zdedene hodnoty a jeji zapis, kterym jde posunout i hodnotu zmenenou jinou skladanou variantou. -/
private structure Shift where
  change : Change
  minus : Bool
  step : Json

/-- Zmena jednoho mista. `contested` je vyslovna zmena v radku, ktery jina skladana varianta odebira. -/
private inductive Edit where
  | set (value : Json) (shift : Option Shift := none)
  | remove
  | append (items : List Json) (unique : Bool)
  | drop (items : List Json)
  | contested (removals : List Nat)

/-- Dopad zapisu na jedno misto. `texts` je zneni zapisu po krocich, ktere k mistu jeste zbyvaji, `every` rika, ze posledni
krok vybral vsechny radky. -/
private structure Target where
  statement : Nat
  path : List Step
  texts : List String
  edit : Edit
  every : Bool := false

private def Target.under (step : Step) (t : Target) : Option Target :=
  match t.path with
  | first :: rest => if first == step then
      some { t with path := rest, texts := t.texts.drop 1, every := t.texts.head? == some "[]" } else none
  | [] => none

private def Target.whole (t : Target) : Bool :=
  match t.edit with
  | .append .. | .drop _ => false
  | _ => true

/-- Pridani a ubrani polozek se snese se zmenou jednotliveho radku i navzajem. -/
private def Target.overlaps (a b : Target) : Bool :=
  match a.edit, b.edit with
  | .append .., .append .. | .drop _, .drop _ => a.path == b.path
  | _, _ => (a.whole && a.path.isPrefixOf b.path) || (b.whole && b.path.isPrefixOf a.path)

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
      if found.any fun (i, row) => (cell catalog i row key).any clashed then
        throw s!"podle pole {key} vybírat nelze, skládané varianty ho určují různě"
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
  return .append values unique

/-- Vlastni zmena jednoho mista. Objekt meni jen uvedena pole, stejne jako jinde ve variante. -/
private partial def edits (catalog : Json) (yearly : List String) (p : Place) (value : Json) :
    Except String (List (List Step × Edit)) := do
  if value.isNull then
    if p.month then throw "měsíců je vždy dvanáct. Měsíc bez smlouvy zapište jako = 0."
    if p.base.isNone then throw "takové pole v základu není, nelze ho odebrat"
    return [([], .remove)]
  if let some (minus, step) := marker value then
    let c ← p.change catalog yearly minus step
    return [([], .set c.after (some ⟨c, minus, step⟩))]
  if let some (minus, values) := itemMarker value then
    if p.base.any unknown then return []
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
    if p.base.any unknown then return []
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

/-- Hodnota uvedena primo v zapisu, `at'` je jeji misto v nem. Stejnou muze mit vic skladanych variant. -/
private def written (statements : List Nat) (at' : String) (value : Json) : List Part :=
  (places value).map fun path =>
    ⟨path, none, statements.map fun i => Json.mkObj [("zapis", toJson i), ("misto", toJson (at' ++ path))]⟩

/-- Zmena zdedene hodnoty. Presny vysledek podilu uvedeme, jen kdyz je pro vsechna zmenena mista stejny. -/
private def shift (t : Target) (before : Json) (exact : List (Option JsonNumber)) : Json :=
  let precise := match exact.eraseDups with
    | [some x] => [("presne", Json.num x)]
    | _ => []
  Json.mkObj ([("zapis", toJson t.statement), ("pred", before), ("vyber", toJson (String.join t.texts))] ++ precise)

/-- Proc se zapisy ruznych variant na jednom miste nedaji spojit. -/
def reason (removed shifts : Bool) : String :=
  if removed then "jedna z nich toto místo odebírá"
  else if shifts then "sečíst lze jen posuny o pevnou částku"
  else "každá určuje jinou hodnotu"

/-- Stret na miste, ktere meni vic skladanych variant. Prekladac podle nej ukaze na jejich zapisy. U `limits` si zapisy
neodporuji, jen jejich soucet nesplni meze pole. -/
def clash (places : List Json) (why : String) (limits := false) : Json :=
  Json.mkObj [("$stret", Json.mkObj ([("mista", toJson places), ("duvod", toJson why)] ++
    if limits then [("meze", toJson true)] else []))]

/-- Trvajici stret, ke kteremu pribyl dalsi zapis. -/
def widened (value place : Json) : Json := Id.run do
  let .ok found := value.getObjVal? "$stret" | return value
  let places := ((found.getObjVal? "mista" >>= (·.getArr?)).toOption.getD #[]).push place
  return Json.mkObj [("$stret", found.setObjVal! "mista" (.arr places))]

/-- Rozpor mezi zapisy uvedenych poradi, jeho duvod a zda jde jen o meze pole. -/
private abbrev Describe := List Nat → String → Bool → Json

mutual

/-- Nova hodnota mista po vsech zapisech a puvod jejich casti. V jedne vrstve meni misto nejvys jeden zapis. Skladane
varianty se tu mohou potkat, o miste pak rozhodnou vsechny jejich zapisy najednou a nezalezi na poradi. -/
private partial def rebuild (catalog : Json) (describe : Describe) (p : Place) (targets : List Target) :
    Option Json × List Part :=
  -- Cislo u mesice je jeho castka, jeji posun se proto snese i se zmenou jineho pole tehoz mesice.
  let amounts := p.month && targets.any (!·.path.isEmpty) && targets.all fun t =>
    !t.path.isEmpty || t.edit matches .set _ (some _)
  let targets := if !amounts then targets else
    targets.map fun t => if t.path.isEmpty then { t with path := [.field "castka"] } else t
  let (here, others) := targets.partition fun t => t.path.isEmpty && t.whole
  let clashed (why : String) (limits := false) : Option Json × List Part :=
    let statements := targets.flatMap fun t => match t.edit with
      | .contested removals => removals ++ [t.statement]
      | _ => [t.statement]
    (some (describe statements why limits), [⟨"", some "", []⟩])
  let removals := here.filter (·.edit matches .remove)
  let shifts := here.filterMap fun t => match t.edit with
    | .set _ (some s) => some (t, s)
    | _ => none
  let plain := here.filterMap fun t => match t.edit with
    | .set value none => some (t, value)
    | _ => none
  if targets.isEmpty then
    (p.base, (p.base.map places).getD [] |>.map fun path => ⟨path, some path, []⟩)
  else if here.isEmpty then
    let listed := targets.any fun t => match t.path with
      | .field _ :: _ => false
      | _ => true
    if listed then rebuildList catalog describe p targets else rebuildObject catalog describe p targets
  else if removals.length == here.length then
    -- Zmena vsech radku se tyka jen tech, ktere zbyly. Vyslovne zmenit a zaroven odebrat radek nejde.
    if others.all (·.every) then (none, []) else
      rebuild catalog describe p (others.map fun t =>
        if t.every then t else { t with edit := .contested (removals.map (·.statement)) })
  else if !others.isEmpty || shifts.length + plain.length != here.length then
    clashed (reason (shifts.length + plain.length != here.length) false)
  else match shifts, plain.head? with
    | [], some (_, value) =>
      if plain.all fun (_, other) => same other value then (some value, written (plain.map (·.1.statement)) "" value)
      else clashed (reason false false)
    | (first, s) :: rest, none =>
      let start := (s.change.after, [shift first s.change.before [s.change.exact]])
      let sum : Except String (Json × List Json) := do
        let (value, steps) ← rest.foldlM (init := start) fun (value, steps) (t, other) => do
          let c ← p.moved catalog value other.minus other.step
          return (c.after, steps ++ [shift t value [c.exact]])
        p.checked catalog s.change.before value
        return (value, steps)
      if rest.isEmpty then (some start.1, [⟨"", some "", start.2⟩])
      else if shifts.any (!fixedStep ·.2.step) then clashed (reason false true)
      else match sum with
        | .ok (value, steps) => (some value, [⟨"", some "", steps⟩])
        | .error e => clashed e true
    | _, _ => clashed (reason false false)

private partial def rebuildObject (catalog : Json) (describe : Describe) (p : Place) (targets : List Target) :
    Option Json × List Part :=
  let p := inside p
  let old := match p.base with
    | some (.obj fields) => fields.toList.map Prod.fst
    | _ => []
  let new := targets.filterMap fun t => match t.path with
    | .field key :: _ => some key
    | _ => none
  let entries := (old ++ new).eraseDups.filterMap fun key =>
    let (value, parts) := rebuild catalog describe (p.enter catalog key) (targets.filterMap (·.under (.field key)))
    value.map fun v => ((key, v), parts.map (Part.within s!".{key}" s!".{key}"))
  (some (Json.mkObj (entries.map (·.1))), entries.flatMap (·.2))

private partial def rebuildList (catalog : Json) (describe : Describe) (p : Place) (targets : List Target) :
    Option Json × List Part :=
  let dropped := targets.flatMap fun t => match t.edit with
    | .drop values => if t.path.isEmpty then values else []
    | _ => []
  let appended := targets.flatMap fun t => match t.edit with
    | .append values unique => if t.path.isEmpty then values.zipIdx.map fun (value, i) => (value, t.statement, i, unique) else []
    | _ => []
  -- Tutez polozku muze pridat vic variant. Kde se smi opakovat, neni jasne, jestli ma byt v seznamu jednou, nebo dvakrat.
  let (repeated, added) := appended.partition fun (value, statement, _) =>
    appended.any fun (other, earlier, _) => earlier < statement && same other value
  let doubled := repeated.filter fun (_, _, _, unique) => !unique
  let rebuilt : List (String × Option Json × List Part) := ((rows [] p).toOption.getD []).zipIdx.map fun ((row, origin), i) =>
    if dropped.any fun value => row.base.any (same value) then (origin, none, []) else
      (origin, rebuild catalog describe row (targets.filterMap (·.under (.row i))))
  let kept := rebuilt.filterMap fun (origin, value, parts) => value.map fun v => (v, origin, parts)
  let values := kept.map (·.1) ++ added.map (·.1)
  let after := Json.arr values.toArray
  if !doubled.isEmpty then
    let statements := appended.filterMap fun (value, statement, _) =>
      if doubled.any (same value ·.1) then some statement else none
    (some (describe statements "obě přidávají stejný řádek" false), [⟨"", some "", []⟩])
  else if values.any isObject then
    -- Vedle poli ma vlastni misto i radek sam. Ukazuje na nej chyba, ktera se netyka jedineho pole.
    let inherited : List (List Part) := kept.map fun (value, origin, parts) =>
      (if isObject value then ⟨"", some "", []⟩ :: parts else parts).map (Part.within "" origin)
    let new : List (List Part) := added.map fun (value, statement, i, _) =>
      (if isObject value then written [statement] s!"[{i}]" .null else []) ++ written [statement] s!"[{i}]" value
    (some after, (inherited ++ new).zipIdx.flatMap fun (parts, i) => parts.map (Part.within s!"[{i}]" ""))
  else
    -- Seznam bez radku ukazujeme jako jednu hodnotu. Zapisy na nej navazuji v poradi, v jakem stoji. Jen odebrani vsech
    -- polozek patri na zacatek, jinak by zakrylo puvod tech pridanych. Zmena odebraneho radku uz v nem videt neni.
    let (removals, others) := targets.partition (·.edit matches .remove)
    let effective := others.filter fun t => match t.path with
      | .row i :: _ => (rebuilt[i]?).any (·.2.1.isSome)
      | _ => true
    let order := ((removals ++ effective).map (·.statement)).eraseDups
    let steps := order.zipIdx.filterMap fun (statement, i) => do
      let own := targets.filter (·.statement == statement)
      let before := (rebuild catalog describe p (targets.filter fun t => (order.take i).contains t.statement)).1
      return shift (← own.head?) (before.getD .null) (own.map fun t => match t.edit with
        | .set _ (some s) => s.change.exact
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

/-- Novy seznam po vsech zapisech jedne varianty nebo roku. Skladane varianty maji kazda vlastni zapisy a vsechny vychazeji
z tehoz seznamu. Hlaseni zacina znenim zapisu. -/
def Place.list (catalog : Json) (yearly : List String) (p : Place) (layers : List (String × List Json)) :
    Except String Change := do
  let mut targets : List Target := []
  let mut known : List (String × String) := []
  for (owner, entries) in layers do
    let first := known.length
    for entry in entries do
      let statement := known.length
      let steps := ((entry.getObjVal? "cesta" >>= (·.getArr?)).toOption.getD #[]).toList
      let texts := steps.map fun
        | .str key => "." ++ key
        | selection => (selection.getObjValAs? String "zapis").toOption.getD "[]"
      let text := String.join texts
      let found ← (locate catalog yearly p steps ((entry.getObjVal? "hodnota").toOption.getD .null)).mapError
        fun e => s!"{text}: {e}"
      for (path, edit) in found do
        -- Tentyz radek muze byt ve vyberu uvedeny dvakrat.
        if targets.any fun t => t.statement == statement && t.path == path then continue
        let target : Target := { statement, path, texts, edit }
        if let some other := targets.find? fun t =>
            first ≤ t.statement && t.statement != statement && t.overlaps target then
          throw s!"{text}: totéž místo mění i zápis {p.shortName}{(known[other.statement]?.map (·.2)).getD ""}"
        targets := targets ++ [target]
      known := known ++ [(owner, text)]
  let entries := known
  let describe (statements : List Nat) (why : String) (limits : Bool) : Json :=
    clash (limits := limits) (why := why) (statements.eraseDups.filterMap fun i => entries[i]?.map fun (owner, text) =>
      Json.mkObj [("varianta", toJson owner), ("pole", toJson p.name), ("zapis", toJson text)])
  let (after, parts) := rebuild catalog describe p targets
  return { path := p.name, before := p.base.getD .null, after := after.getD .null
           parts := some (toJson (parts.map Part.json)) }

end CzTax.Changes
