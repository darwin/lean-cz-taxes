import CzLaw.Dph.Pohledavky.Model
import CzTax.Vat.Corrections

/-!
# CzTax.Vat.Overdue — odpocet z nezaplacenych nakupu

Odpocet, ktery platci kvuli dluhu chybi, je v kazdem okamziku soucin uplatneneho odpoctu a nezaplacene casti ceny po lhute.
Zaznam v priznani je rozdil dvou po sobe jdoucich stavu. Stejne se proto promitne platba, sleva, pozdejsi uplatneni
odpoctu i rocni oprava podilu.
-/

namespace CzTax.Vat

open Lean (Json toJson)
open Std.Time CzLaw.Dph CzLaw.Dph.Tuzemsko CzLaw.DanovyRad.Deadlines

structure Overdue where
  id : String
  records : List Record
  /-- Chybejici odpocet na konci roku nebo registrace. U odpoctu kraceneho letos jeste pred kracenim. -/
  left : Rat
  /-- Tataz castka po kraceni. -/
  final : Rat
  /-- Splatny dluh vcetne dane pri zruseni registrace, u ktereho lhuta jeste bezi. -/
  debt : Rat
  /-- Letosni nebo drivejsi zmena, kterou jina uprava odpoctu nezna. -/
  touched : Bool
  details : Json

/-- Slevy a vracene zbozi snizuji dluh ke dni, kdy odberatel opravi odpocet. -/
def Purchase.discounts (p : Purchase) (changes : List Adjustment) : List (PlainDate × Rat) :=
  (changes.filter fun c => c.original == p.id && !c.error && c.delta.gross < 0).map fun c =>
    ((c.entries.head?.map (·.date)).getD c.fact, -c.delta.gross)

/-- § 74b odst. 3 a 4 v poradi dnu.
-- MODEL: [vat.overdue-claim] odpocet uplatneny az po lhute se u nezaplacene casti v tomtez priznani zase snizi.
-- MODEL: [vat.overdue-restore] odpocet po zaplaceni zvysujeme v nejblizsim priznani, ackoli zakon dava delsi lhutu. -/
def Purchase.overdue (p : Purchase) (r : Regime) (k : Reduction) (discounts : List (PlainDate × Rat)) : Option Overdue := do
  let arisen ← p.arisen
  guard (!p.parts.isEmpty && p.amount.gross > 0)
  let last := r.ended.getD (dayOf r.year 12 31)
  let paid := ((p.payments ++ discounts).filter (day ·.1 ≤ day last)).mergeSort fun a b => day a.1 ≤ day b.1
  let limit (x : Pohledavky.Part) := (Pohledavky.lapse arisen x.due).map (later arisen)
  -- Delku obdobi v jinych letech nezname a na stav ke konci roku nema vliv.
  let finish (d : PlainDate) := (containing d (d.year.toInt == r.year && quarterlyAt r d)).finish
  let changes := (p.parts.flatMap fun x => (limit x).elim [] fun d => Pohledavky.changes x d (finish d) paid).filter
    fun c => c.price != 0 && day c.date ≤ day last
  let earlier := p.claimed.any (· < r.year)
  let coefficient := p.coefficient r.year k
  let claims : List (PlainDate × Rat × Scope) := if earlier then [] else
    (p.entries.filter fun e => ["odpocet", "registrace", "opravaPomeru"].contains e.source).map fun e => (e.date, e.amount.tax, e.scope)
  let before := (changes.filter (·.date.year.toInt < r.year)).map (·.price)
  let scope := if p.opened.isSome then Scope.revision else .domestic
  let steps := (claims.map fun (d, tax, s) => (d, tax, (0 : Rat), s)) ++
    (changes.filter (·.date.year.toInt == r.year)).map fun c => (c.date, 0, c.price, scope)
  let missing (deduction price : Rat) := cents (Pohledavky.share deduction p.amount.gross price)
  let base (tax : Rat) := if p.inputTax == 0 then 0 else cents (p.amount.base * tax / p.inputTax)
  let start := (if earlier then cents ((p.used + p.revisedBefore) * coefficient / 100) else 0, before.sum)
  let (records, deduction, price) := (steps.mergeSort fun a b => day a.1 ≤ day b.1).foldl (init := (([] : List Record), start))
    fun (done, tax, price) (date, claimed, change, scope) =>
      let old := missing tax price
      let new := missing (tax + claimed) (price + change)
      let entry : Record := {
        date, rate := p.rate, amount := ⟨base old - base new, old - new⟩, source := "neuhrazeno", id := p.id, input := true, scope
        number := p.number, partner := p.partner, reduced := p.reduced && !earlier
        paper := { p.paper with claimed := some date, overdue := true, proportional := p.proportional } }
      (if old == new then done else done ++ [entry], tax + claimed, price + change)
  let left := missing deduction price
  let debt := if r.ended.isNone then 0 else ((p.parts.filter fun x => day x.due ≤ day last && !(limit x).any (day · ≤ day last)).map
    (·.unpaid (paid.map (·.2)).sum)).sum
  return {
    id := p.id, records, left, final := if earlier then left else cents (left * coefficient / 100), debt
    touched := !records.isEmpty || left != 0 || missing start.1 start.2 != 0
    details := Json.mkObj [
      ("casti", toJson (p.parts.map fun x => Json.mkObj [("splatnost", toJson (toString x.due)), ("castka", money x.amount),
        ("zaplatitDo", dateJson ((limit x).map finish))])),
      ("zacatekRoku", money (missing start.1 start.2)),
      ("zmeny", toJson (records.map fun e => Json.mkObj ([("datum", toJson (toString e.date)), ("odpocet", money e.amount.tax),
        ("radek", toJson (line e))] ++ (if e.reduced then [("kraceny", toJson true)] else []) ++ if e.amount.tax > 0 then
          [("nejpozdeji", toJson (toString (Pohledavky.restoreLimit (containing e.date (quarterlyAt r e.date)))))] else []))),
      ("konecRoku", money left)] }

/-- Nakupy s odpoctem, u kterych bez splatnosti nepozname, zda uz ho dluh nesnizuje. -/
def Purchase.undated (p : Purchase) (r : Regime) (discounts : List (PlainDate × Rat)) : Bool :=
  let last := r.ended.getD (dayOf r.year 12 31)
  let paid := (((p.payments ++ discounts).filter (day ·.1 ≤ day last)).map (·.2)).sum
  p.parts.isEmpty && p.used > 0 && p.debt == 0 && paid < p.amount.gross &&
    ((p.arisen.bind fun d => Pohledavky.lapse d p.date).any (day · ≤ day last))

/-- Radek 34 priznani: opravy odpoctu z nezaplacenych nakupu s opacnym znamenkem a po kraceni. V poslednim obdobi roku se
letosni opravy kraceneho odpoctu prepoctou na vyporadaci koeficient. -/
def overdueLine (records inside : List Record) (year advance : Int) (settlement : Option Int) : Option Int :=
  let own := (records.filter fun e => e.input && e.paper.overdue)
  let total (rs : List Record) := (rs.map (·.amount.tax)).sum
  let cut := own.filter fun e => e.reduced && e.date.year.toInt == year
  let mine := inside.filter fun e => e.input && e.paper.overdue
  let late := (settlement.map fun final => total cut * (final - advance) / 100).getD 0
  if mine.isEmpty && late == 0 then none
  else some (rounded (-(total (mine.filter (!·.reduced)) + total (mine.filter (·.reduced)) * advance / 100 + late)))

end CzTax.Vat
