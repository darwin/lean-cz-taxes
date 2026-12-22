import Lean.Data.Json
import Std.Data.TreeMap
import Std.Data.TreeMap.Raw.AdditionalOperations

/-! Jmena prijimana na vstupu. Slovnik je spolecny s prekladacem Markdownu.
    Prevadi jen pole konkretniho objektu a hodnoty na vyjmenovanych cestach. -/

namespace CzTax.InputNames

open Lean

def catalog : Except String Json := Json.parse (include_str "../../doc/gramatika/katalog-v1.json")

private abbrev Pairs := List (String × String)

private structure Vocabulary where
  keys : Pairs
  choices : List (List String × Pairs)

private def read (context : String) : Except String Vocabulary := do
  let names ← (← catalog).getObjVal? "nazvoslovi"
  let mut keys := []
  let mut choices := []
  for (key, spec) in (← (← names.getObjVal? "pole").getObj?).toList do
    if (← spec.getObjValAs? (List String) "kontexty").contains context then
      keys := (key, ← spec.getObjValAs? String "nazev") :: keys
  for (path, spec) in (← (← names.getObjVal? "hodnoty").getObj?).toList do
    if (← spec.getObjValAs? (List String) "kontexty").contains context then
      let entries ← (← (← spec.getObjVal? "nazvy").getObj?).toList.mapM fun (key, value) => do
        return (← value.getStr?, key)
      choices := (path.splitOn ".", entries) :: choices
  return ⟨keys.reverse, choices⟩

private def annual := read "varianta"
private def personal := read "osoba"

def annualKeys := (annual.toOption.map (·.keys)).getD []
def personKeys := (personal.toOption.map (·.keys)).getD []

/-- Doporuceni v chybove zprave, vnitrni hodnota v dokladu se nemeni. -/
def preferred (path key : String) : String := Id.run do
  let .ok names := annual | return key
  let some pairs := names.choices.lookup (path.splitOn ".") | return key
  return ((pairs.find? (·.2 == key)).map Prod.fst).getD key

private def spelling (base : String) (data : Json) (keys : Pairs) (line : String) : String := Id.run do
  for (key, name) in keys do
    let path := base ++ "." ++ key
    unless line.startsWith path && (data.getObjVal? name).isOk do continue
    let tail := line.drop path.length
    -- Preklep se stejnou predponou nepovazujeme za zadanou skupinu.
    unless tail.startsWith "." || tail.startsWith ":" || tail.startsWith " " do continue
    let suffix := tail.takeWhile fun c => c != ':' && c != ' '
    return s!"{line} Zadáno jako {base}.{name}{suffix}."
  return line

/-- V primem JSON nema prikaz k dispozici pozice z Markdownu. U chyb ponechame
vnitrni cestu a pripojime skutecny zapis, jen pokud jej zadal prislusny subjekt. -/
def diagnostic (value : Json) (message : String) : String := Id.run do
  let source := (value.getObjVal? "vstup").toOption.getD value
  let .ok (.arr rows) := source.getObjVal? "varianty" | return spelling "$" source annualKeys message
  return String.intercalate "\n" <| (message.splitOn "\n").map fun line => Id.run do
    unless line.startsWith "$.varianty[" do return line
    let some i := ((line.drop "$.varianty[".length).takeWhile Char.isDigit).toString.toNat? | return line
    let some row := rows[i]? | return line
    let path := s!"$.varianty[{i}]"
    if let .ok (.obj subjects) := row.getObjVal? "udaje" then
      for (id, person) in subjects.toList do
        let location := s!"{path}.udaje.{id}"
        if line.startsWith (location ++ ".") then return spelling location person personKeys line
    return spelling path row annualKeys line

private def mapField (value : Json) (key : String) (f : Json → Json) : Json :=
  match value.getObjVal? key with
  | .ok old => value.setObjVal! key (f old)
  | .error _ => value

private def mapItems (value : Json) (f : Json → Json) : Json :=
  match value with
  | .arr items => .arr (items.map f)
  | _ => value

/-- Hvezdicka spotrebuje jedine ID mapy. Jmena samotna se v mape nikdy nemeni. -/
private def choice (entries : Pairs) (path : List String) (value : Json) : Json :=
  match path, value with
  | [], .str key => .str ((entries.lookup key).getD key)
  | "*" :: rest, .obj items => .obj (items.map fun _ item => choice entries rest item)
  | key :: rest, _ => mapField value key (choice entries rest)
  | _, _ => value

-- U kazdeho pole evidujeme, jestli ho v prislusne vetvi uz nekdo zadal cesky.
private abbrev Active := List (String × Bool)
private abbrev History := Std.TreeMap String Active

private def fields (names : Vocabulary) (path : String) (value : Json) (previous : Active) :
    Except String (Json × Active) := do
  let .obj obj := value | return (value, [])
  let mut result := obj
  let mut active := []
  for (key, alias) in names.keys do
    let old := obj.get? key
    let newName := obj.get? alias
    if old.isSome && newName.isSome then
      throw s!"{path}.{alias}: pole {alias} a {key} označují totéž. Použijte jen jeden název."
    let earlier := previous.lookup key
    if let some item := newName then
      if item.isNull && earlier == some false then
        throw (s!"{path}.{alias}: základ používá {key}. Pro odebrání zadejte " ++
          s!"\"{key}\": null, pro zachování údaj vynechte.")
      result := (result.erase alias).insert key item
    match newName <|> old with
    | some .null => pure ()
    | some _ => active := (key, newName.isSome || earlier == some true) :: active
    | none => if let some flag := earlier then active := (key, flag) :: active
  let converted := names.choices.foldl (fun row (route, entries) => choice entries route row) (.obj result)
  return (converted, active)

/-- Samostatna kontrola kontraktu cte vypis primo v koreni. -/
def statement (value : Json) : Except String Json := do
  return (← fields (← annual) "$" value []).1

inductive Scope where
  | annual
  | linked (people : List String)
  | draft

private def variant (scope : Scope) (path : String) (raw : Json) (history : History) :
    Except String (Json × History) := do
  let mut row := raw
  let mut state := history
  -- Prazdne ID je vyhrazeno pro samostatnou variantu, i pri rozbaleni bez registru.
  unless scope matches .linked _ do
    let (converted, active) ← fields (← annual) path raw (state.getD "" [])
    row := converted
    state := if active.isEmpty then state.erase "" else state.insert "" active
    if scope matches .annual then return (row, state)
  let .ok data := row.getObjVal? "udaje" | return (row, state)
  let .obj subjects := data | return (row, {})
  let mut result := subjects
  for (id, person) in subjects.toList do
    if let .linked people := scope then
      unless people.contains id do continue
    let (converted, active) ← fields (← personal) s!"{path}.udaje.{id}" person (state.getD id [])
    state := if active.isEmpty then state.erase id else state.insert id active
    result := result.insert id converted
  return (row.setObjVal! "udaje" (.obj result), state)

private def survey (names : Vocabulary) (people : List String) (plan : Json) : Json :=
  let field := fun value => Id.run do
    let .str text := value | return value
    let id :: key :: rest := text.splitOn "." | return value
    unless people.contains id do return value
    let some (name, _) := names.keys.find? (·.2 == key) | return value
    return Json.str (String.intercalate "." (id :: name :: rest))
  let plan := mapField plan "volby" fun items => mapItems items fun item => mapField item "pole" field
  mapField plan "seskupitPodle" fun items => mapItems items field

/-- Pred sloucenim upravime kazdou variantu zvlast. Kontrola nazvu zakladu, typu a
pripustnosti patri dal ctecce vstupu, nikoliv slovniku. -/
def normalize (value : Json) (scope : Scope := .annual) : Except String Json := do
  let .ok (.arr rows) := value.getObjVal? "varianty" | return value
  let mut earlier : Std.TreeMap String History := {}
  let mut result := #[]
  for row in rows, i in [:rows.size] do
    let base := (row.getObjValAs? String "zaklad").toOption
    let inherited := (base.bind earlier.get?).getD {}
    let (converted, state) ← variant scope s!"$.varianty[{i}]" row inherited
    let name := (row.getObjValAs? String "nazev").toOption.getD s!"varianta {i + 1}"
    earlier := if state.isEmpty then earlier.erase name else earlier.insert name state
    result := result.push converted
  let root := value.setObjVal! "varianty" (.arr result)
  if let .linked people := scope then
    let plan := survey (← personal) people
    return mapField root "pruzkumy" fun items => mapItems items plan
  return root

end CzTax.InputNames
