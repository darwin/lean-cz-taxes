import CzViews.Basic
import Std.Time.Date

/-! Skutkovy stav dolozeny vypisem. Klasifikace plneni je oddelena od rekonstrukce pozice. -/

namespace CzViews.Zdp.Dpfo.Contracts
open Std.Time

structure Fee where
  id : String
  paid : PlainDate
  cost : Rat

structure Event where
  id : String
  contract : String
  instrument : String
  role : String
  action : String
  trade : PlainDate
  claim : PlainDate
  paid : PlainDate
  settled : PlainDate
  quantity : Nat
  direction : String
  amount : Rat
  final : Bool
  terms : String
  fees : List Fee
  stock : Option String
  strategy : Option String
  prior : Option String
  futureTransfer : Option Bool
  shares : Option Nat

def Event.year (e : Event) : Nat := e.paid.year.toInt.toNat

def Event.received (e : Event) := if e.direction == "prijem" then e.amount else 0
def Event.spent (e : Event) := if e.direction == "vydaj" then e.amount else 0
def Event.charges (e : Event) := (e.fees.map (·.cost)).sum

def Event.cash (e : Event) (year : Nat) : Rat :=
  (if e.year == year then e.received - e.spent else 0) -
    ((e.fees.filter (·.paid.year.toInt == (year : Int))).map (·.cost)).sum

structure Position where
  opening : Event
  closing : Event
  daily : List Event
  underlying : Option Event
  events : List Event

def Position.physical (p : Position) := ["uplatneni", "prirazeni"].contains p.closing.action
def Position.future (p : Position) := p.opening.instrument == "future"
def Position.written (p : Position) := p.opening.role == "kratka"

private def earlier (x y : PlainDate) := decide (x.toEpochDay.val < y.toEpochDay.val)

private def requireDirection (e : Event) (expected : String) : Except String Unit := do
  if e.direction != expected || (e.amount == 0) != (expected == "zadny") then
    throw s!"{e.id}: ověřte částku a směr platby, očekávám {expected}"

/-- V jednom ID je jedina uplne uzavrena pozice. Pri chybe zustava cely kontrakt stranou. -/
def reconstruct (events : List Event) : Except String Position := do
  let [o] := events.filter (·.action == "otevreni")
    | throw "Doložte právě jedno otevření a úplnou počáteční pozici."
  let [c] := events.filter (fun e => ["prevod", "uzavreni", "expirace", "konecne", "prirazeni", "uplatneni"].contains e.action)
    | throw "Doložte právě jedno uzavření, včetně případné expirace. Částečné či dvojí uzavření nelze spojit."
  let daily := events.filter (·.action == "denni")
  let assets := events.filter fun e => ["nakupAkcii", "prodejAkcii"].contains e.action
  if assets.length > 1 then throw "K podkladu přiřaďte jediný nákup nebo prodej celé dávky akcií."
  let p : Position := ⟨o, c, daily, assets.head?, events⟩
  let stockBuy := (o.instrument == "call") != p.written
  for e in events do
    if e.strategy.isSome then throw s!"{e.id}: strategii posuďte společně s dalšími částmi."
    if e.contract != o.contract || e.instrument != o.instrument || e.role != o.role then
      throw s!"{e.id}: nesouhlasí identita kontraktu, instrument nebo role."
    if e.quantity == 0 || e.quantity != o.quantity then
      throw s!"{e.id}: nesouhlasí množství, částečné uzavření není podporované."
    if earlier e.claim e.trade || earlier e.settled e.trade || earlier e.paid e.trade then
      throw s!"{e.id}: nárok, platba ani vypořádání nesmějí předcházet obchodu."
    if e.action == "souhrn" then throw s!"{e.id}: celkový výsledek pozice nelze přičíst k jednotlivým vypořádáním."
    if e.action == "zajisteni" then
      throw s!"{e.id}: jistina nebo marže vyžaduje samostatný doklad o blokaci a vrácení. Není vypořádáním."
    if !e.final then throw s!"{e.id}: doložte definitivní vypořádání, přecenění nebo blokace nestačí."
    if e.prior.isSome && e.id != o.id then throw s!"{e.id}: původní zdanění uveďte u otevření."
    if e.futureTransfer.isSome && !(e.id == c.id && p.physical && !stockBuy) then
      throw s!"{e.id}: posouzení budoucího převodu patří k převodu dříve držených akcií."
    if !assets.any (·.id == e.id) && (earlier e.trade o.trade || earlier c.trade e.trade) then
      throw s!"{e.id}: událost je mimo dobu trvání pozice."
    if !(e.id == c.id && p.physical || assets.any (·.id == e.id)) && (e.stock.isSome || e.shares.isSome) then
      throw s!"{e.id}: doložte vazbu na konkrétní uplatnění nebo přiřazení."
    if !["otevreni", "uzavreni", "prevod", "expirace", "denni", "konecne", "prirazeni", "uplatneni",
         "nakupAkcii", "prodejAkcii"].contains e.action then throw s!"{e.id}: neznámý mechanismus plnění."
  if !p.physical && !assets.isEmpty then throw "Chybí přiřazení nebo uplatnění opce s vazbou na akcie."
  if p.future then
    requireDirection o "zadny"
    if c.action != "konecne" then throw s!"{c.id}: u futures očekávám konečné vypořádání."
    for e in c :: daily do
      if e.amount == 0 then requireDirection e "zadny"
      else if e.direction == "zadny" then throw s!"{e.id}: ověřte směr vypořádání."
    if (daily.map (·.settled.toEpochDay.val)).eraseDups.length != daily.length then
      throw "Duplicitní denní vypořádání téhož kontraktu."
  else
    if !daily.isEmpty || c.action == "konecne" then throw "Denní a konečné vyrovnání patří k futures."
    requireDirection o (if p.written then "prijem" else "vydaj")
    if c.action == "expirace" then requireDirection c "zadny"
    else if p.physical then
      if (c.action == "prirazeni") != p.written then throw s!"{c.id}: ověřte roli při vypořádání akciemi."
      if c.stock.isNone || c.shares.getD 0 == 0 then throw s!"{c.id}: chybí ID a počet akcií."
      requireDirection c (if stockBuy then "vydaj" else "prijem")
      if let some a := p.underlying then
        if a.stock != c.stock || a.shares != c.shares then throw s!"{a.id}: nesouhlasí ID nebo počet akcií."
        if stockBuy != (a.action == "prodejAkcii") then throw s!"{a.id}: chybí opačný pohyb akcií."
        requireDirection a (if stockBuy then "prijem" else "vydaj")
        if (if stockBuy then earlier a.settled c.settled else earlier c.settled a.settled) then
          throw s!"{a.id}: převod akcií předchází jejich nabytí."
      else if !stockBuy then throw s!"{c.id}: chybí původní nákup již držených akcií."
    else
      if c.action == "prevod" && p.written then throw s!"{c.id}: při odkupu vypsané opce ověřte zánik závazku."
      requireDirection c (if p.written then "vydaj" else "prijem")
  return p

end CzViews.Zdp.Dpfo.Contracts
