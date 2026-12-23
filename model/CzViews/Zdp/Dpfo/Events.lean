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
  proportional : Bool

def Event.year (e : Event) : Nat := e.paid.year.toInt.toNat

def Event.received (e : Event) := if e.direction == "prijem" then e.amount else 0
def Event.spent (e : Event) := if e.direction == "vydaj" then e.amount else 0
def Event.charges (e : Event) := (e.fees.map (·.cost)).sum

def Event.cash (e : Event) (year : Nat) : Rat :=
  (if e.year == year then e.received - e.spent else 0) -
    ((e.fees.filter (·.paid.year.toInt == (year : Int))).map (·.cost)).sum

/-- Jedna cast s vlastnim zpusobem vyporadani, pripadne dolozeny otevreny zbytek. -/
structure Position where
  opening : Event
  closing : Option Event
  underlying : Option Event
  events : List Event
  divided : Bool

def Position.endsWith (p : Position) (action : String) := p.closing.any (·.action == action)
def Position.physical (p : Position) := p.endsWith "uplatneni" || p.endsWith "prirazeni"
def Position.future (p : Position) := p.opening.instrument == "future"
def Position.written (p : Position) := p.opening.role == "kratka"

structure Batch where
  opening : Event
  events : List Event
  parts : List Position
  remaining : Nat
  balances : List (String × Nat)

private def earlier (x y : PlainDate) := decide (x.toEpochDay.val < y.toEpochDay.val)

private def requireDirection (e : Event) (expected : String) : Except String Unit := do
  if e.direction != expected || (e.amount == 0) != (expected == "zadny") then
    throw s!"{e.id}: ověřte částku a směr platby, očekávám {expected}"

-- U stejnorodych kusu jen na vyslovnou volbu. Zbytek do halere pripadne dalsim kusum.
private def portion (value : Rat) (n total : Nat) : Rat :=
  if n == total then value else ((value * n * 100 / total).floor : Rat) / 100

private def divideFees (fees : List Fee) (n total : Nat) (rest : Bool) :=
  fees.map fun f =>
    let part := portion f.cost n total
    { f with cost := if rest then f.cost - part else part }

/-- Stejne rozdeleni pro premii, kazdy poplatek a drivejsi denni platby futures. -/
def Event.divide (e : Event) (n : Nat) : Event × Event :=
  let part := portion e.amount n e.quantity
  ({ e with quantity := n, amount := part, fees := divideFees e.fees n e.quantity false },
   { e with quantity := e.quantity - n, amount := e.amount - part, fees := divideFees e.fees n e.quantity true })

private theorem fees_conserved (fees : List Fee) (n total : Nat) :
    ((divideFees fees n total false).map (·.cost)).sum + ((divideFees fees n total true).map (·.cost)).sum =
      (fees.map (·.cost)).sum := by
  induction fees with
  | nil => simp [divideFees, Rat.add_zero]
  | cons f tail ih =>
    simp only [divideFees, List.map_cons, List.sum_cons, Bool.false_eq_true, ite_false, ite_true] at ih ⊢
    rw [Rat.add_assoc, Rat.add_left_comm _ (f.cost - _), ← Rat.add_assoc, ih,
        Rat.add_comm (portion _ _ _), Rat.sub_add_cancel]

theorem Event.divide_conserved (e : Event) (n : Nat) (h : n ≤ e.quantity) :
    (e.divide n).1.quantity + (e.divide n).2.quantity = e.quantity ∧
    (e.divide n).1.amount + (e.divide n).2.amount = e.amount ∧
    (e.divide n).1.charges + (e.divide n).2.charges = e.charges := by
  simp only [divide, charges]
  exact ⟨Nat.add_sub_of_le h, by rw [Rat.add_comm, Rat.sub_add_cancel], fees_conserved ..⟩

private def checkStock (o c : Event) (underlying : Option Event) : Except String Unit := do
  let written := o.role == "kratka"
  let stockBuy := (o.instrument == "call") != written
  if (c.action == "prirazeni") != written then throw s!"{c.id}: ověřte roli při vypořádání akciemi."
  if c.stock.isNone || c.shares.getD 0 == 0 then throw s!"{c.id}: chybí ID a počet akcií."
  if stockBuy && c.futureTransfer.isSome then throw s!"{c.id}: posouzení budoucího převodu patří k převodu dříve držených akcií."
  requireDirection c (if stockBuy then "vydaj" else "prijem")
  if let some a := underlying then
    if a.stock != c.stock || a.shares != c.shares then throw s!"{a.id}: nesouhlasí ID nebo počet akcií."
    if a.quantity != o.quantity then
      throw s!"{a.id}.mnozstvi: pohyb akcií patří k celé pozici, očekávám počet kontraktů {o.quantity}."
    if stockBuy != (a.action == "prodejAkcii") then throw s!"{a.id}: chybí opačný pohyb akcií."
    requireDirection a (if stockBuy then "prijem" else "vydaj")
    if (if stockBuy then earlier a.settled c.settled else earlier c.settled a.settled) then
      throw s!"{a.id}: převod akcií předchází jejich nabytí."
  else if !stockBuy then throw s!"{c.id}: chybí původní nákup již držených akcií."

private def Event.stockSettlement (e : Event) := ["prirazeni", "uplatneni"].contains e.action
private def Event.asset (e : Event) := ["nakupAkcii", "prodejAkcii"].contains e.action

private def checkEvents (o : Event) (events : List Event) : Except String Unit := do
  let future := o.instrument == "future"
  let written := o.role == "kratka"
  requireDirection o (if future then "zadny" else if written then "prijem" else "vydaj")
  for e in events do
    if e.strategy.isSome then throw s!"{e.id}: strategii posuďte společně s dalšími částmi."
    if e.contract != o.contract || e.instrument != o.instrument || e.role != o.role then
      throw s!"{e.id}: nesouhlasí identita kontraktu, instrument nebo role."
    if e.quantity == 0 then throw s!"{e.id}: očekávám kladné množství."
    if earlier e.claim e.trade || earlier e.settled e.trade || earlier e.paid e.trade then
      throw s!"{e.id}: nárok, platba ani vypořádání nesmějí předcházet obchodu."
    if e.action == "souhrn" then throw s!"{e.id}: celkový výsledek pozice nelze přičíst k jednotlivým vypořádáním."
    if e.action == "zajisteni" then
      throw s!"{e.id}: jistina nebo marže vyžaduje samostatný doklad o blokaci a vrácení. Není vypořádáním."
    if !e.final then throw s!"{e.id}: doložte definitivní vypořádání, přecenění nebo blokace nestačí."
    if (e.prior.isSome || e.proportional) && e.id != o.id then
      throw s!"{e.id}: původní zdanění a rozdělení uveďte u otevření."
    if e.futureTransfer.isSome && !e.stockSettlement then
      throw s!"{e.id}: posouzení budoucího převodu patří k převodu dříve držených akcií."
    if !e.asset && earlier e.trade o.trade then throw s!"{e.id}: událost předchází otevření pozice."
    if !e.stockSettlement && !e.asset && (e.stock.isSome || e.shares.isSome) then
      throw s!"{e.id}: doložte vazbu na konkrétní uplatnění nebo přiřazení."
    if e.id == o.id then continue
    if future then
      unless ["denni", "konecne"].contains e.action do throw s!"{e.id}: u futures očekávám denní nebo konečné vypořádání."
      if e.amount == 0 then requireDirection e "zadny"
      else if e.direction == "zadny" then throw s!"{e.id}: ověřte směr vypořádání."
    else if e.action == "expirace" then requireDirection e "zadny"
    else if e.action == "prevod" || e.action == "uzavreni" then
      if e.action == "prevod" && written then throw s!"{e.id}: při odkupu vypsané opce ověřte zánik závazku."
      requireDirection e (if written then "vydaj" else "prijem")
    else if !e.stockSettlement && !e.asset then throw s!"{e.id}: neznámý mechanismus plnění opce."
  let days := (events.filter (·.action == "denni")).map (·.settled.toEpochDay.val)
  if days.eraseDups.length != days.length then throw "Duplicitní denní vypořádání téhož kontraktu."

private def inOrder (a b : Event) : Bool :=
  if a.trade != b.trade then earlier a.trade b.trade
  else if (a.action == "denni") != (b.action == "denni") then a.action == "denni"
  else decide (a.id ≤ b.id)

/-- Mnozstvi overujeme podle dne obchodu. Platby si ponechavaji svuj vlastni rok. -/
def reconstruct (events : List Event) (year : Nat) (confirmed : Option Nat)
    (through : Option PlainDate := none) : Except String Batch := do
  let date := (through.map toString).getD s!"31. 12. {year}"
  if let some day := through then
    for e in events do
      if earlier day e.trade || earlier day e.paid || e.fees.any (fun f => earlier day f.paid) then
        throw s!"{e.id}: obchod nebo platba po konci výpisu {day}."
  let [o] := events.filter (·.action == "otevreni")
    | throw "Doložte právě jedno otevření a úplnou počáteční pozici."
  checkEvents o events
  let assets := events.filter (·.asset)
  if assets.length > 1 then throw "K podkladu přiřaďte jediný nákup nebo prodej celé dávky akcií."
  if !assets.isEmpty && !events.any (·.stockSettlement) then throw "Chybí přiřazení nebo uplatnění opce s vazbou na akcie."
  let rows := (events.filter (fun e => e.id != o.id && !e.asset)).mergeSort inOrder
  let mut opening := o
  let mut daily := []
  let mut parts := []
  let mut balances := [(o.id, o.quantity)]
  let mut remaining := if o.trade.year.toInt ≤ (year : Int) then o.quantity else 0
  for e in rows do
    if opening.quantity == 0 then throw s!"{e.id}: dvojí uzavření nebo pohyb po uzavření pozice."
    if e.action == "denni" then
      if e.quantity != opening.quantity then throw s!"{e.id}: denní pohyb musí pokrýt celé zbývající množství."
      daily := e :: daily
      balances := (e.id, opening.quantity) :: balances
      continue
    if e.quantity > opening.quantity then throw s!"{e.id}: uzavírané množství převyšuje zůstatek {opening.quantity}."
    if e.stockSettlement then
      if e.quantity != o.quantity then throw s!"{e.id}: vypořádání akciemi vyžaduje celou pozici."
      checkStock o e assets.head?
    let divided := e.quantity != o.quantity
    if divided && !o.proportional then
      throw s!"{o.id}.rozdeleni: pro dílčí uzavření doložte stejné kusy a potvrďte pomerne, jinak přiřaďte samostatné dávky."
    let (slice, rest) := opening.divide e.quantity
    let payments := daily.reverse.map (·.divide e.quantity)
    let splitEvents := slice :: (payments.map Prod.fst ++ e :: assets)
    parts := (⟨slice, some e, assets.head?, splitEvents, divided⟩ : Position) :: parts
    opening := rest
    daily := (payments.map Prod.snd).reverse
    balances := (e.id, rest.quantity) :: balances
    if e.trade.year.toInt ≤ (year : Int) then remaining := rest.quantity
  if confirmed.any (· != remaining) then
    throw s!"konecnePozice.{o.contract}.mnozstvi: nesouhlasí s obchody, k {date} zbývá {remaining}."
  if opening.quantity > 0 then
    if confirmed.isNone || remaining == 0 then
      throw s!"konecnePozice.{o.contract}: pozice není uzavřená. Doplňte uzavření, nebo k {date} uveďte mnozstvi a doklad."
    parts := ⟨opening, none, none, opening :: daily.reverse, opening.quantity != o.quantity⟩ :: parts
  if !(events.any (fun e => e.year == year || e.fees.any (·.paid.year.toInt == (year : Int)))) &&
      !(events.any (·.year < year) && events.any (·.year > year)) && remaining == 0 then
    throw s!"{o.contract}: výpis se netýká roku {year}."
  return ⟨o, o :: rows ++ assets, parts.reverse, remaining, balances.reverse⟩

end CzViews.Zdp.Dpfo.Contracts
