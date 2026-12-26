import CzTax.Format
import CzTax.Input
import CzTax.InputNames

/-! Zmeny zdedenych hodnot. Prekladac je zapisuje znackami `$pricti` a `$odecti`, do vypoctu jdou pevne hodnoty.
Ktera zmena k poli patri, jeho meze i presnost urcuje katalog. Seznamy meni `ListChanges`. -/

namespace CzTax

open Lean

/-- Zmenene pole. `exact` je vysledek pred zaokrouhlenim podilu na presnost pole, `parts` puvod casti zmeneneho seznamu.
`owners` jsou skladane varianty, ze kterych zmena je. U vlastnich radku varianty zustava prazdne. -/
structure Change where
  path : String
  before : Json
  after : Json
  exact : Option JsonNumber := none
  parts : Option Json := none
  owners : List String := []

def Change.json (c : Change) : Json :=
  Json.mkObj ([("pole", toJson c.path), ("pred", c.before), ("po", c.after)] ++
    (c.exact.map fun x => ("presne", .num x)).toList ++ (c.parts.map fun x => ("casti", x)).toList ++
    (if c.owners.isEmpty then [] else [("slozky", toJson c.owners)]))

namespace Changes

/-- Misto, ktere menily dve skladane varianty kazda jinak. Hodnotu nema, dokud ji nerozhodne vlastni radek. -/
def clashed (value : Json) : Bool := (value.getObjVal? "$stret").isOk

def unknown (value : Json) : Bool := value == .str "?" || clashed value

def rational (x : JsonNumber) : Rat := (x.mantissa : Rat) / (10 ^ x.exponent : Nat)

/-- Cisla porovnavame podle hodnoty, 5 a 5,00 je totez. -/
def same (a b : Json) : Bool :=
  match a, b with
  | .num x, .num y => rational x == rational y
  | _, _ => a == b

def typed (kind : Json) : Json := Json.mkObj [("typ", kind)]

/-- Popis koreni varianty. V propojenem planu urcuje druh subjektu, ktera skupina k jeho ID patri. -/
def root (subjects : Option Json) : Json :=
  match subjects with
  | some (.obj ids) =>
    let kinds := ids.toList.map fun (id, subject) => (id, typed ((subject.getObjVal? "druh").toOption.getD .null))
    let fields (entries : List (String × Json)) := typed (Json.mkObj [("pole", Json.mkObj entries)])
    fields [("udaje", fields kinds)]
  | _ => typed (toJson ["varianta", "evidence", "formy", "evidenceNemovitosti"])

def options (spec : Json) : List Json :=
  match spec.getObjVal? "typ" with
  | .ok (.arr kinds) => kinds.toList
  | .ok kind => [kind]
  | .error _ => []

/-- Pole skupiny nebo polozka mapy, u ktere jmeno pole nahrazuje ID. -/
partial def child (catalog spec : Json) (key : String) : Option Json :=
  let field (group : Json) := (group.getObjVal? "pole" >>= (·.getObjVal? key)).toOption
  (options spec).findSome? fun
    | .str name => do
      let group ← (catalog.getObjVal? "skupiny" >>= (·.getObjVal? name)).toOption
      field group <|> ((group.getObjVal? "rozsiruje").toOption >>= fun parent => child catalog (typed parent) key)
    | .obj kind => field (.obj kind) <|> (kind.get? "mapa").map typed
    | _ => none

def scalar (catalog spec : Json) : Option Json :=
  (options spec).findSome? fun
    | .str name => (catalog.getObjVal? "typy" >>= (·.getObjVal? name)).toOption
    | _ => none

/-- Polozky seznamu podle katalogu. U `months` urcuje poradi polozky mesic a nula znamena mesic bez smlouvy. -/
structure Items where
  spec : Json
  months : Bool

def items (spec : Json) : Option Items :=
  (options spec).findSome? fun
    | .obj kind => (kind.get? "seznam").map fun item => ⟨typed item, kind.get? "podle" == some (.str "mesic")⟩
    | _ => none

/-- Nejkratsi zapis cisla, ktere ma nejvyse `places` desetinnych mist. -/
private def decimal (x : Rat) (places : Nat) : JsonNumber := shorten (x * (10 ^ places : Nat)).floor places
where shorten (m : Int) : Nat → JsonNumber
  | 0 => ⟨m, 0⟩
  | e + 1 => if m % 10 == 0 then shorten (m / 10) e else ⟨m, e + 1⟩

def shown (value : Json) : String :=
  match value with
  | .num x => fmtAmount (rational x)
  | .str text => text
  | .bool flag => if flag then "ano" else "ne"
  | _ => value.compress

/-- Zapis zmeny ve vlastnich polich varianty. Jina hodnota je bezna zaplata. -/
def marker (value : Json) : Option (Bool × Json) :=
  match value with
  | .obj fields => ((fields.get? "$pricti").map (false, ·)) <|> ((fields.get? "$odecti").map (true, ·))
  | _ => none

/-- Posun o pevnou castku nebo pocet dnu. Vic takovych na jednom miste vyjde v kazdem poradi stejne. -/
def fixedStep (step : Json) : Bool :=
  match step with
  | .num _ | .str "?" => true
  | _ => (step.getObjVal? "dnu").isOk

/-- Cislo z popisu typu, treba nejmensi pripustna hodnota nebo pocet desetinnych mist. -/
private def limit (kind : Option Json) (field : String) : Option JsonNumber :=
  (kind.bind fun k => (k.getObjVal? field).toOption).bind fun
    | .num x => some x
    | _ => none

/-- Jedina zmena jednoho pole bez kontroly mezi. Podil se pocita ze zdedene hodnoty a vysledek zaokrouhli na presnost pole,
polovinu nahoru. -/
private def shifted (catalog spec : Json) (key : String) (before : Json) (minus : Bool) (step : Json) :
    Except String (Json × Option JsonNumber) := do
  let kind := scalar catalog spec
  let allowed := match kind with
    | some type => if (spec.getObjVal? "hodnoty").isOk then [] else (type.getObjValAs? (List String) "zmena").toOption.getD []
    -- Neznamy klic ohlasi az nacteni vstupu, vcetne navrhu spravneho nazvu.
    | none => ["cislo"]
  let sign : Rat := if minus then -1 else 1
  match before with
  | .obj _ => throw "změnu zapište u jednotlivých polí skupiny"
  | .arr _ => throw (if (items spec).any (·.months) then
      "hodnota je v základu rozepsaná po měsících. Vyberte je, například [mesic = 7..12], všechny pomocí []."
    else "seznam nelze zvýšit ani snížit. Položky přidejte pomocí +: a uberte pomocí -:.")
  | _ => pure ()
  if allowed.isEmpty then throw "hodnotu tohoto pole nelze zvýšit ani snížit. Novou zapište pomocí =."
  if before == .str "?" || step == .str "?" then return (.str "?", none)
  let days := (step.getObjValAs? Nat "dnu").toOption
  let months := (step.getObjValAs? Nat "mesicu").toOption
  if allowed.contains "doba" then
    let day ← match before with
      | .str text => (Std.Time.PlainDate.fromLeanDateString text).mapError fun _ => s!"základ {text} není datum"
      | _ => throw s!"základ {shown before} není datum"
    let some moved := (days.map fun n => day.addDays (.ofInt (if minus then -n else n))) <|>
        (months.map fun n => day.addMonthsClip (.ofInt (if minus then -n else n)))
      | throw "u data zapište změnu ve dnech, měsících nebo letech, například += 10 dni"
    return (toJson (toString moved), none)
  if days.isSome || months.isSome then throw "o dny, měsíce a roky lze posunout jen datum"
  let .num base := before | throw s!"základ {shown before} není číslo"
  let value := rational base
  if let .num x := step then return (.num (decimal (value + sign * rational x) (max base.exponent x.exponent)), none)
  let some share := (step.getObjVal? "procent" >>= (·.getNum?)).toOption | throw "neznámý zápis změny"
  unless allowed.contains "podil" do
    let percents := ((catalog.getObjValAs? (List String) "znakProcenta").toOption.getD []).contains key ||
      (kind.bind fun k => (k.getObjVal? "jednotka").toOption) == some (.str "%")
    throw (if percents then "pole je v procentech. Změnu zapište v procentních bodech bez znaku %, například += 5."
      else "podíl v procentech patří k částkám a množství. Změnu zapište číslem.")
  if value < 0 then throw s!"podíl ze záporné hodnoty {shown before} není jednoznačný. Změnu zapište číslem."
  let exact := value + sign * CzLaw.percent (rational share) value
  let whole := kind.any fun k => (k.getObjVal? "json").toOption == some (.str "integer")
  let places := if whole then 0 else ((limit kind "desetinnychMist").map (·.mantissa.toNat)).getD 20
  let rounded := decimal ((exact * (10 ^ places : Nat) + 1 / 2).floor / (10 ^ places : Nat)) places
  let precise := decimal exact (base.exponent + share.exponent + 2)
  return (.num rounded, if precise == rounded then none else some precise)

/-- Misto v zakladu, ke kteremu zmena patri. `month` ma jednotlivy mesic hodnoty rozepsane po mesicich. -/
structure Place where
  spec : Json
  path : List String := []
  base : Option Json
  siblings : List String := []
  month : Bool := false

def Place.name (p : Place) : String := String.intercalate "." p.path.reverse

/-- Cesta, jak ji zna uzivatel. Obal `udaje` propojeneho planu ve scenari neni. -/
def Place.shortName (p : Place) : String := (p.name.dropPrefix "udaje.").toString

def Place.enter (catalog : Json) (p : Place) (key : String) : Place :=
  { spec := (child catalog p.spec key).getD .null, path := key :: p.path
    base := p.base.bind fun b => if clashed b then some b else (b.getObjVal? key).toOption
    siblings := match p.base with
      | some (.obj fields) => fields.toList.map Prod.fst
      | _ => [] }

/-- Zdedena hodnota. `yearly` jsou pole, ktera se do dalsiho roku neprenaseji. -/
def Place.value (yearly : List String) (p : Place) : Except String Json := do
  let some value := p.base
    | throw (if yearly.any fun name => p.name == name || p.name.startsWith (name ++ ".") then
          "toto pole se do dalšího roku nepřenáší, hodnotu zapište pomocí ="
        else if (items p.spec).any (!·.months) then
          s!"v základu tento seznam není, zapište ho celý{keyHint (p.path.headD "") p.siblings []}"
        else s!"v základu toto pole není, hodnotu zapište pomocí ={keyHint (p.path.headD "") p.siblings []}")
  return value

/-- Posun hodnoty bez kontroly mezi. Soucet nekolika posunu je smi prekrocit jen cestou k vysledku. -/
def Place.moved (catalog : Json) (p : Place) (before : Json) (minus : Bool) (step : Json) : Except String Change := do
  let (after, exact) ← shifted catalog p.spec (p.path.headD "") before minus step
  return { path := p.name, before, after, exact }

/-- Meze pole z katalogu pro hodnotu, ktera zmenou vysla. -/
def Place.checked (catalog : Json) (p : Place) (before after : Json) : Except String Unit := do
  let .num result := after | return
  let limit := limit (scalar catalog p.spec)
  let outcome := s!"z {shown before} vychází po změně {shown after}."
  if let some low := limit "minimum" then
    if result < low then throw s!"{outcome} Nejmenší přípustná hodnota je {shown (.num low)}."
  if let some low := limit "vetsiNez" then
    if !(low < result) then throw s!"{outcome} Hodnota musí být větší než {shown (.num low)}."
  if let some high := limit "maximum" then
    if high < result then throw s!"{outcome} Největší přípustná hodnota je {shown (.num high)}."

def Place.change (catalog : Json) (yearly : List String) (p : Place) (minus : Bool) (step : Json) :
    Except String Change := do
  let before ← p.value yearly
  if clashed before then return { path := p.name, before, after := before }
  if (p.month || (items p.spec).any (·.months)) && natValue before == some 0 then
    throw "nula v základu znamená měsíc bez smlouvy. Novou mzdu zapište pomocí =."
  if p.month && before matches .obj _ then
    throw "měsíc má v základu víc polí. Změňte jeho částku, například [mesic = 7..12].castka."
  let c ← p.moved catalog before minus step
  p.checked catalog before c.after
  return c

/-- Misto pole v danem vstupu. -/
def Place.find (catalog spec base : Json) (field : String) : Place :=
  (field.splitOn ".").foldl (·.enter catalog ·) { spec, base := some base }

/-- Moznosti jedne volby pruzkumu zapsane jako zmeny proti jeho zakladu. -/
def choice (spec : Json) (at' field : String) (base : Json) (steps : List (Bool × Json)) : Except String Change := do
  let catalog ← InputNames.catalog
  let place := Place.find catalog spec base field
  let results ← steps.mapM fun (minus, step) =>
    (place.change catalog [] minus step).mapError fun e => s!"{at'}: {e}"
  return { path := field, before := place.base.getD .null, after := .arr (results.map (·.after)).toArray }

end Changes

end CzTax
