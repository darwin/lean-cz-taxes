import CzViews.Zdp.Dpfo.Events
import CzLaw.Zdp.Dpfo.Securities

/-! Jedna fyzicky vyporadana opce a jedina dolozena davka akcii. -/

namespace CzViews.Zdp.Dpfo.Contracts
open CzLaw.Zdp.Dpfo

structure Lot where
  id : String
  contract : String
  quantity : Nat
  acquired : Event
  sale : Option Event
  basis : Rat
  proceeds : Rat
  expenses : Rat
  attached : Bool

def Lot.transfer (lot : Lot) : Option ShareSale :=
  lot.sale.map fun e =>
    { acquired := lot.acquired.settled, transferred := e.settled,
      proceeds := lot.proceeds, purchase := lot.basis, expenses := lot.expenses }

def Position.acquiring (p : Position) := (p.opening.instrument == "call") != p.written

def Position.disposal (p : Position) := if p.acquiring then p.underlying else p.closing

/-- Prijata premie vypisovatele putu snizi cenu, u callu zvysi trzbu. Zaplacena premie
kupce putu je vydajem pri prodeji, nema vliv na hrubou trzbu. -/
def Position.lot (p : Position) (attach : Bool) : Except String Lot := do
  let some c := p.closing | throw s!"{p.opening.id}: chybí vypořádání akciemi"
  let some id := c.stock | throw s!"{c.id}: chybí vazba na akcie"
  let some buy := (if p.acquiring then some c else p.underlying)
    | throw s!"{c.id}: chybí původní pořízení akcií"
  let sale := p.disposal
  let credit := if attach then p.opening.received else 0
  let debit := if attach then p.opening.spent else 0
  let basis := buy.spent + if p.acquiring then debit - credit else 0
  if basis < 0 then throw s!"{buy.id}.castka: prémie převyšuje cenu akcií, zápornou pořizovací cenu posuďte samostatně"
  let proceeds := (sale.map (·.received)).getD 0 + if p.acquiring then 0 else credit
  let fees := buy.charges + (sale.map (·.charges)).getD 0 + if attach then p.opening.charges else 0
  let expenses := fees + if p.acquiring then 0 else debit
  let lot : Lot := ⟨id, c.contract, c.shares.getD 0, buy, sale, basis, proceeds, expenses, attach⟩
  if let some sold := sale then
    if sold.year != sold.settled.year.toInt.toNat then
      throw s!"{sold.id}.den: platbu a převod akcií v různých letech posuďte zvlášť"
    if let some e := p.events.find? fun e => e.fees.any (·.paid.year.toInt > (sold.year : Int)) then
      throw s!"{e.id}.nakladyKontraktu: poplatek po roce prodeje akcií posuďte samostatně"
    if !p.acquiring && c.futureTransfer == some true then
      throw s!"{c.id}.budouciPrevod: příjem z budoucího převodu posuďte samostatně"
    if !p.acquiring && lot.transfer.any ShareSale.longHeld && c.futureTransfer.isNone then
      throw s!"{c.id}.budouciPrevod: doložte, zda se neuplatní výluka pro příjem z budoucího převodu"
  return lot

theorem lot_keeps_dates (lot : Lot) (sale : Event) (h : lot.sale = some sale) :
    lot.transfer.map (fun x => (x.acquired, x.transferred)) = some (lot.acquired.settled, sale.settled) := by
  simp [Lot.transfer, h]

end CzViews.Zdp.Dpfo.Contracts
