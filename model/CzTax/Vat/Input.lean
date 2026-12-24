import CzTax.Input
import CzLaw.Dph.Majetek.Model

namespace CzTax.Vat

open Lean (Json toJson)
open Std.Time CzLaw.Dph.Tuzemsko CzLaw.DanovyRad.Deadlines

def money (x : Rat) : Json :=
  if x.den == 1 then toJson x.num else .num ⟨rounded (x * 100), 2⟩

def amounts (x : Amount) : List (String × Json) :=
  [("zaklad", money x.base), ("dan", money x.tax), ("celkem", money x.gross)]

def periodFields (p : Period) : List (String × Json) :=
  [("od", toJson (toString p.start)), ("do", toJson (toString p.finish))]

def dateJson (d : Option PlainDate) := toJson (d.map toString)

def requiredMoney (a : InputObj) (k : String) : Except String Rat := do
  if (a.fields.get? k).isNone then throw s!"{a.path}.{k} je povinné"
  centAmount a k

def rate (date : PlainDate) (a : InputObj) (k := "sazba") : Except String Int := do
  let n ← requiredAmount a k
  if !(rates date).contains n then
    let expected := String.intercalate " nebo " ((rates date).map toString)
    throw s!"{a.path}.{k}: očekávám {expected} podle data {date}"
  return n

def code (a : InputObj) (k : String) (values : List String) : Except String String := do
  let v ← requiredText a k
  if !values.contains v then throw s!"{a.path}.{k}: očekávám {String.intercalate ", " values}"
  return v

structure Item where
  rate : Int
  classification : String
  source : String
  value : Rat
  costs : Rat
  discount : Rat
  gross : Bool

def itemKeys := ["sazba", "zarazeni", "puvod", "cena", "sDani", "vedlejsi", "sleva"]

def item (date : PlainDate) (a : InputObj) (taxable := true) : Except String Item := do
  let value ← requiredMoney a "cena"
  let costs ← centAmount a "vedlejsi"
  let discount ← centAmount a "sleva"
  if discount > value + costs then throw s!"{a.path}.sleva převyšuje cenu včetně vedlejších výdajů"
  if !taxable && (a.fields.get? "sazba").isSome then throw s!"{a.path}: osvobozené plnění je bez sazby"
  return ⟨← if taxable then rate date a else pure 0, ← requiredText a "zarazeni", ← requiredText a "puvod",
    value, costs, discount, ← requiredFlag a "sDani"⟩

def Item.total (x : Item) := x.value + x.costs - x.discount

def Item.label (x : Item) : List (String × Json) :=
  [("sazba", toJson x.rate), ("zarazeni", toJson x.classification), ("puvod", toJson x.source),
   ("cena", money x.value), ("sDani", toJson x.gross), ("vedlejsi", money x.costs), ("sleva", money x.discount)]

def invoice (date : PlainDate) (a : InputObj) : Except String Json := do
  let rows ← (← a.entries "polozky" itemKeys).mapM fun r => do
    let x ← item date r
    let exact := price x.rate x.gross x.value x.costs x.discount
    let billed := invoiced x.gross exact
    let j := Json.mkObj (x.label ++ amounts billed ++ [("presnyZaklad", exactNumber exact.base),
      ("presnaDan", exactNumber exact.tax), ("presneCelkem", exactNumber exact.gross)])
    return (x.rate, billed, j)
  if rows.isEmpty then throw s!"{a.path}.polozky: prázdný doklad"
  let total := sum (rows.map (·.2.1))
  let payment := if ← flag a "hotove" then (rounded total.gross : Rat) else total.gross
  let groups := (rates date).filterMap fun n => do
    let lines := rows.filter (·.1 == n)
    guard (!lines.isEmpty)
    return Json.mkObj (("sazba", toJson n) :: amounts (sum (lines.map (·.2.1))))
  return Json.mkObj (amounts total ++ [("uhrada", money payment), ("zaokrouhleni", money (payment - total.gross)),
    ("sazby", toJson groups), ("polozky", toJson (rows.map (·.2.2)))])

def given (a : InputObj) (k : String) : Bool := (a.fields.get? k).isSome

/-- Podil v procentech. Zakon ho zaokrouhluje na cele procento nahoru. -/
def wholePercent (a : InputObj) (k : String) : Except String Int := return (← percentage a k).ceil

/-- Evidencni cislo danoveho dokladu tak, jak ho uvedl ten, kdo doklad vystavil. Vejde se do pole hlaseni. -/
def documentNumber (a : InputObj) : Except String (Option String) := do
  if !given a "cisloDokladu" then return none
  let v ← label a "cisloDokladu"
  if v.length > 60 then throw s!"{a.path}.cisloDokladu: uveďte nejvýš 60 znaků"
  return some v

/-- Tuzemske DIC. Kmenova cast ma osm az deset cislic. -/
def czechVatId (a : InputObj) : Except String (Option String) := do
  if !given a "dic" then return none
  let v ← requiredText a "dic"
  let number := (v.drop 2).toString
  if !v.startsWith "CZ" || number.length < 8 || number.length > 10 || !number.toList.all Char.isDigit then
    throw s!"{a.path}.dic: u dokladu s českou daní uveďte české DIČ, tedy CZ a 8 až 10 číslic bez mezer"
  return some v

/-- Zaznamy se stejnym cislem jsou jeden doklad, u prijatych jen od tehoz dodavatele. Ruzni dodavatele totiz mohou
pouzit stejne cislo. Bez techto udaju je kazdy zaznam svym dokladem. -/
def paperKey (input : Bool) (partner number : Option String) (own : String) : String :=
  match input, partner, number with
  | true, some who, some n => s!"prijaty/{who}/cislo/{n}"
  | false, _, some n => s!"vydany/cislo/{n}"
  | _, _, _ => (if input then "prijaty" else "vydany") ++ s!"/id/{own}"

/-- Udaje pro hlaseni vypisujeme jen u dokladu, ktere je maji. -/
def identityJson (number partner : Option String) : List (String × Json) :=
  number.toList.map (fun n => ("cisloDokladu", toJson n)) ++ partner.toList.map (fun p => ("dic", toJson p))

def recordJson (r : Record) : Json :=
  Json.mkObj (amounts r.amount ++ (r.number.elim [] fun n => [("cisloDokladu", toJson n)]) ++ [("id", toJson r.id), ("puvodni", toJson r.original), ("druh", toJson r.source),
    ("datum", toJson (toString r.date)), ("sazba", toJson r.rate), ("radek", toJson (line r))] ++
    (if r.reduced then [("kraceny", toJson true)] else []) ++ (if r.uncounted then [("mimoKoeficient", toJson true)] else []))

end CzTax.Vat
