import CzTax.Input
import CzLaw.Dph.Tuzemsko.Periods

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

structure Sale where
  id : String
  item : Item
  kind : Kind
  category : String
  unusualAsset : Bool
  point : PlainDate
  delivery : PlainDate
  invoice : Option PlainDate
  payments : List Payment

def saleKeys := ["id", "druh", "datum", "vystaveno", "smluvniDen", "rezim", "mimoradnyProdejMajetku",
  "platby"] ++ itemKeys

def sale (a : InputObj) : Except String Sale := do
  let id ← requiredText a "id"
  let category ← match a.fields.get? "rezim" with
    | none => pure "zdanitelne"
    | some _ => requiredText a "rezim"
  let kind ← match category with
    | "zdanitelne" => pure Kind.taxable
    | "osvobozenoSNarokem" => pure .exemptCredit
    | "osvobozenoObrat" => pure .exemptIncluded
    | "osvobozenoOstatni" => pure .exemptOther
    | "prilezitostneDoplnkove" => pure .occasional
    | _ => throw s!"{a.path}.rezim: neznámé zařazení do obratu"
  let delivery ← requiredDate a "datum"
  let issued ← optionalDate a "vystaveno"
  let contract ← optionalDate a "smluvniDen"
  let what ← match ← requiredText a "druh" with
    | "sluzba" => pure Delivery.service
    | "zbozi" => pure .goods
    | "dilci" => pure .part
    | "dilo" => pure .work
    | _ => throw s!"{a.path}.druh: čekám sluzba, zbozi, dilci nebo dilo"
  if what != .work && contract.isSome then throw s!"{a.path}.smluvniDen je pro dílčí část díla"
  let point := taxPoint what delivery issued contract
  if point.year.toInt < 2023 || point.year.toInt > 2027 then throw s!"{a.path}: nepodporované období plnění"
  let x ← item point a (kind == .taxable)
  let payments ← (← a.entries "platby" ["datum", "castka", "urcite", "sazba"]).mapM fun p => do
    let date ← requiredDate p "datum"
    let advance := day date < day point && kind == .taxable
    let certain ← if advance then requiredFlag p "urcite" else pure false
    if !certain && (p.fields.get? "sazba").isSome then throw s!"{p.path}: sazba je jen pro určitou zálohu"
    let n ← if certain && (p.fields.get? "sazba").isSome then rate date p else pure x.rate
    if certain && (date.year.toInt < 2023 || !(rates date).contains n) then
      throw s!"{p.path}.sazba: doložte sazbu platnou ke dni zálohy od roku 2023"
    return (⟨date, ← requiredMoney p "castka", certain, n⟩ : Payment)
  return ⟨id, x, kind, category, ← flag a "mimoradnyProdejMajetku", point, delivery, issued, payments⟩

structure Bill where
  sale : Sale
  entries : List Record
  amount : Amount
  turn : Turn
  taxable : Bool

def Sale.bill (s : Sale) (start : Option PlainDate) : Bill :=
  let taxable := active start s.point && s.kind == .taxable
  let paid := advances start s.point s.payments
  let posts := if taxable then paid ++ settle s.point s.item.rate s.item.gross s.item.total paid else []
  let amount := if taxable then sum (posts.map (·.amount)) else ⟨s.item.total, 0⟩
  let turn : Turn := ⟨s.point, amount.base, s.kind, s.unusualAsset⟩
  ⟨s, posts.map (fun p => {p with id := s.id}), amount, turn, taxable⟩

def recordJson (r : Record) : Json :=
  Json.mkObj (amounts r.amount ++ [("id", toJson r.id), ("puvodni", toJson r.original), ("druh", toJson r.source),
    ("datum", toJson (toString r.date)), ("sazba", toJson r.rate), ("radek", toJson (line r))])

def Bill.json (b : Bill) : Json :=
  let s := b.sale
  let paid := (s.payments.map (·.paid)).sum
  let reason := if s.unusualAsset then "Dlouhodobý majetek mimo obvyklou činnost (§ 4a odst. 3)"
    else match s.kind with
      | .taxable => "Zdanitelné plnění (§ 4a odst. 1 písm. a)"
      | .exemptCredit => "Osvobozené s nárokem (§ 4a odst. 1 písm. b)"
      | .exemptIncluded => "Vybrané osvobozené plnění (§ 4a odst. 1 písm. c)"
      | .occasional => "Příležitostná doplňková činnost mimo obrat"
      | .exemptOther => "Ostatní osvobozené plnění bez nároku mimo obrat"
  let advances := sum ((b.entries.filter (·.source == "zaloha")).map (·.amount))
  let movements := s.payments.map fun p => Json.mkObj [
    ("datum", toJson (toString p.date)), ("castka", money p.paid),
    ("danZeZalohy", toJson (decide (day p.date < day s.point) && p.certain &&
      b.entries.any (fun x => x.date == p.date && x.source == "zaloha")))]
  Json.mkObj (s.item.label ++ amounts b.amount ++ [("id", toJson s.id), ("datum", toJson (toString s.delivery)),
    ("vystaveno", dateJson s.invoice), ("uskutecneni", toJson (toString s.point)), ("zdaneno", toJson b.taxable),
    ("rezim", toJson s.category), ("doObratu", money (if included b.turn then b.amount.base else 0)),
    ("duvod", toJson reason), ("prijato", money paid), ("zbyvaUhradit", money (b.amount.gross - paid)),
    ("platby", toJson movements), ("jizPriznano", Json.mkObj (amounts advances)),
    ("vyuctovani", Json.mkObj (amounts (b.amount.minus advances))), ("udalosti", toJson (b.entries.map recordJson))])

end CzTax.Vat
