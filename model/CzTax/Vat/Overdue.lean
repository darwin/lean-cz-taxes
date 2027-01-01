import CzLaw.Dph.Pohledavky.Model
import CzTax.Vat.Corrections

/-!
# CzTax.Vat.Overdue — odpocet z nezaplacenych nakupu

Odpocet, ktery platci kvuli dluhu chybi, je v kazdem okamziku soucin uplatneneho odpoctu a casti ceny, za kterou ho zakon
snizuje. Tu urcuje dluh po lhute a oprava dane u dodavatele. Zaznam v priznani je rozdil dvou po sobe jdoucich stavu.
Stejne se proto promitne platba, sleva, opravny doklad, pozdejsi uplatneni odpoctu i rocni oprava podilu.
-/

namespace CzTax.Vat

open Lean (Json toJson)
open Std.Time CzLaw.Dph CzLaw.Dph.Tuzemsko CzLaw.DanovyRad.Deadlines
open Pohledavky (Withheld Cause)

structure Overdue where
  id : String
  records : List Record
  /-- Chybejici odpocet na konci roku nebo registrace. U odpoctu kraceneho letos jeste pred kracenim. -/
  left : Rat
  /-- Tataz castka po kraceni. -/
  final : Rat
  /-- Splatny dluh vcetne dane pri zruseni registrace, u ktereho lhuta jeste bezi a ktery odpocet jeste nesnizil. -/
  debt : Rat
  /-- Letosni nebo drivejsi zmena, kterou jina uprava odpoctu nezna. -/
  touched : Bool
  details : Json

/-- Oprava dodavatele, ktera od dne `date` meni cast ceny, za kterou odpocet chybi. -/
private structure Applied where
  date : PlainDate
  notice : Notice
  /-- Cast ceny, kterou dodavatel nedostane pred opravou a po ni. -/
  before : Rat
  after : Rat

private def Applied.increase (x : Applied) : Bool := decide (x.after < x.before)

/-- Zmena odpoctu v jednom dni. Bez priciny jde o nove uplatneny odpocet. -/
private structure Step where
  date : PlainDate
  claimed : Rat := 0
  cause : Option Cause := none
  scope : Scope
  source : Option Applied := none

/-- Slevy a vracene zbozi snizuji dluh ke dni, kdy odberatel opravi odpocet. -/
def Purchase.discounts (p : Purchase) (changes : List Adjustment) : List (PlainDate × Rat) :=
  (changes.filter fun c => c.original == p.id && !c.error && c.delta.gross < 0).map fun c =>
    ((c.entries.head?.map (·.date)).getD c.fact, -c.delta.gross)

/-- Nezaplaceny zbytek ceny vcetne dane na konci dne. -/
private def Purchase.unpaidOn (p : Purchase) (paid : List (PlainDate × Rat)) (d : PlainDate) : Rat :=
  max 0 (p.amount.gross - ((paid.filter (day ·.1 ≤ day d)).map (·.2)).sum)

/-- § 74b odst. 1, 2 a 8: castka a den kazde opravy dodavatele. -/
private def Purchase.applied (p : Purchase) (arisen : PlainDate) (paid discounts : List (PlainDate × Rat)) : Except String (List Applied) := do
  let mut result : List Applied := []
  let mut before : Rat := 0
  for n in p.notices do
    if discounts.any (day n.fact < day ·.1) then
      throw s!"{n.path}: slevu nebo vrácené zboží po opravě daně u dodavatele evidence nepočítá"
    let unpaid := p.unpaidOn paid n.fact
    let after := n.lost.getD unpaid
    if unpaid < after then throw s!"{n.path}.neobdrzeno: nezaplacený zbytek ceny je {fmtAmount unpaid} Kč"
    let x : Applied := { date := n.fact, notice := n, before, after }
    if after == before then
      throw s!"{n.path}: částka, kterou dodavatel nedostane, se nemění. Řádek vynechte nebo doplňte neobdrzeno"
    if n.assigned && !x.increase then
      throw s!"{n.path}.postoupeno: pole patří jen k opravě, kterou dodavatel daň zase zvýšil"
    if x.increase && !n.bare && n.delivered.isNone then
      throw s!"{n.path}.doruceno: chybí den, kdy vám přišel opravný doklad. Odpočet zvýšíte nejdřív v jeho období"
    let date := later arisen (Pohledavky.applied n.fact n.known n.delivered x.increase)
    if x.increase && day (Pohledavky.increaseLimit arisen n.fact) < day date then
      throw s!"{n.path}.doruceno: odpočet šlo zvýšit do {Pohledavky.increaseLimit arisen n.fact}, řádek vynechte"
    if result.any (day date < day ·.date) then
      throw s!"{n.path}: předchozí oprava patří k pozdějšímu dni {((result.getLast?).map (·.date)).getD date}, řádky spojte"
    result := result ++ [{ x with date }]
    before := after
  return result

/-- § 74b odst. 5: po postoupeni zvysi odpocet kazda platba postupnikovi, ktera prijde do konce lhuty. -/
private def assignedSteps (arisen : PlainDate) (scope : Scope) (paid : List (PlainDate × Rat)) (x : Applied) (next : Option PlainDate) : List Step :=
  let since (d : PlainDate) := ((paid.filter fun (t, _) => day x.notice.fact ≤ day t && day t ≤ day d).map (·.2)).sum
  let step (d : PlainDate) : Step :=
    { date := d, cause := some (.loss (Pohledavky.assigned x.before x.after (since d))), scope, source := some x }
  let limit := Pohledavky.increaseLimit arisen x.notice.fact
  step x.date :: ((paid.filter fun (t, _) => day x.date < day t && day t ≤ day limit && next.all (day t < day ·)).map (step ·.1))

/-- Zaznam opravy podle dodavatele. Do doruceni dokladu plati v kontrolnim hlaseni interni cislo a den zjisteni, snizeni pak
nese den doruceni a zvyseni den rozhodne skutecnosti. -/
private def Applied.mark (x : Applied) (p : Purchase) (e : Record) : Record :=
  let n := x.notice
  let interim := if x.increase && !n.bare then none else some (if x.increase then n.fact else e.date)
  { e with
    source := "nedobytnost", number := n.number
    paper := { e.paper with
      key := paperKey true p.partner n.number s!"{p.id}/nedobytnost/{n.fact}", received := n.delivered, interim
      taxDay := some (if x.increase then n.fact else n.delivered.getD e.date) } }

/-- § 74b v poradi dnu.
-- MODEL: [vat.overdue-claim] odpocet uplatneny az po lhute se u nezaplacene casti v tomtez priznani zase snizi.
-- MODEL: [vat.overdue-restore] odpocet po zaplaceni zvysujeme v nejblizsim priznani, ackoli zakon dava delsi lhutu.
-- MODEL: [vat.overdue-period] delku obdobi v jinem roce nezname. Lhutu, ktera v nem konci, proto pocitame jako u mesicniho
-- platce. Na stav ke konci roku to nema vliv. -/
def Purchase.overdue (p : Purchase) (r : Regime) (k : Reduction) (discounts : List (PlainDate × Rat)) : Except String (Option Overdue) := do
  let some arisen := p.arisen | return none
  if (p.parts.isEmpty && p.notices.isEmpty) || p.amount.gross ≤ 0 then return none
  let last := r.ended.getD (dayOf r.year 12 31)
  let whole := (p.payments ++ discounts).mergeSort fun a b => day a.1 ≤ day b.1
  let paid := whole.filter (day ·.1 ≤ day last)
  let limit (x : Pohledavky.Part) := (Pohledavky.lapse arisen x.due).map (later arisen)
  let finish (d : PlainDate) := (containing d (d.year.toInt == r.year && quarterlyAt r d)).finish
  let scope := if p.opened.isSome then Scope.revision else .domestic
  let debts : List Step := (p.parts.flatMap fun x => (limit x).elim [] fun d => Pohledavky.changes x d (finish d) paid).map
    fun c => { date := c.date, cause := some (.debt c.price), scope }
  let applied ← p.applied arisen whole discounts
  let losses := (applied.zip ((applied.drop 1).map (some ·.date) ++ [none])).flatMap fun (x, next) =>
    if x.notice.assigned then assignedSteps arisen scope paid x next
    else [({ date := x.date, cause := some (.loss x.after), scope, source := some x } : Step)]
  let causes := ((debts ++ losses).filter (day ·.date ≤ day last)).mergeSort fun a b => day a.date ≤ day b.date
  let (past, current) := causes.partition (·.date.year.toInt < r.year)
  let state := past.foldl (fun x c => c.cause.elim x x.after) ({} : Withheld)
  let known := past.foldl (fun x c => c.source.orElse fun _ => x) (none : Option Applied)
  let earlier := p.claimed.any (· < r.year)
  let coefficient := p.coefficient r.year k
  let claims : List Step := if earlier then [] else
    (p.entries.filter fun e => ["odpocet", "registrace", "opravaPomeru"].contains e.source).map fun e =>
      { date := e.date, claimed := e.amount.tax, scope := e.scope }
  let missing (deduction price : Rat) := cents (Pohledavky.share deduction p.amount.gross price)
  let base (tax : Rat) := if p.inputTax == 0 then 0 else cents (p.amount.base * tax / p.inputTax)
  let start := (if earlier then cents ((p.used + p.revisedBefore) * coefficient / 100) else 0, state, known)
  let (records, deduction, state', _) := ((claims ++ current).mergeSort fun a b => day a.date ≤ day b.date).foldl
    (init := (([] : List (Record × Option Applied)), start)) fun (done, tax, state, known) c =>
      let next := c.cause.elim state state.after
      let known := c.source.orElse fun _ => known
      -- Odpocet uplatneny az po oprave dodavatele snizuje tato oprava, dokud k ni nepribude lhuta.
      let source := if c.cause.isNone && 0 < state.written && state.lapsed == 0 then known else c.source
      let old := missing tax state.total
      let new := missing (tax + c.claimed) next.total
      let entry : Record := {
        date := c.date, rate := p.rate, amount := ⟨base old - base new, old - new⟩, source := "neuhrazeno", id := p.id, input := true
        scope := c.scope, number := p.number, partner := p.partner, reduced := p.reduced && !earlier
        paper := { p.paper with claimed := some c.date, overdue := true, proportional := p.proportional } }
      (if old == new then done else done ++ [(source.elim entry (·.mark p entry), source)], tax + c.claimed, next, known)
  let left := missing deduction state'.total
  -- Dluh, ktery uz odpocet snizil podle dodavatele, se pri zruseni registrace nepocita podruhe.
  let pending := ((p.parts.filter fun x => day x.due ≤ day last && !(limit x).any (day · ≤ day last)).map
    (·.unpaid (paid.map (·.2)).sum)).sum
  let debt := if r.ended.isNone then 0 else max 0 (pending - (state'.total - state'.overdue))
  let expected := missing deduction state'.total - missing deduction (min state'.total (p.unpaidOn paid last))
  let waiting := if applied.isEmpty || (applied.getLast?).any (·.notice.assigned) then 0 else expected
  let row (e : Record) (source : Option Applied) := Json.mkObj ([("datum", toJson (toString e.date)), ("odpocet", money e.amount.tax),
      ("radek", toJson (line e))] ++ (if e.reduced then [("kraceny", toJson true)] else []) ++
    (if e.amount.tax ≤ 0 then [] else [("nejpozdeji", toJson (toString (source.elim
      (Pohledavky.restoreLimit (containing e.date (quarterlyAt r e.date))) (Pohledavky.increaseLimit arisen ·.notice.fact))))]) ++
    source.toList.flatMap fun _ => [("podleDodavatele", toJson true)])
  return some {
    id := p.id, records := records.map (·.1), left, final := if earlier then left else cents (left * coefficient / 100), debt
    touched := !records.isEmpty || left != 0 || missing start.1 state.total != 0
    details := Json.mkObj ([
      ("casti", toJson (p.parts.map fun x => Json.mkObj [("splatnost", toJson (toString x.due)), ("castka", money x.amount),
        ("zaplatitDo", dateJson ((limit x).map finish))])),
      ("zacatekRoku", money (missing start.1 state.total)),
      ("zmeny", toJson (records.map fun (e, source) => row e source)),
      ("konecRoku", money left)] ++ if waiting == 0 then [] else [("cekaNaDoklad", money waiting)]) }

/-- Nakupy s odpoctem, u kterych bez splatnosti nepozname, zda uz ho dluh nesnizuje. Celou ztratu dodavatele uz odpocet
snizuje bez ohledu na splatnost. -/
def Purchase.undated (p : Purchase) (r : Regime) (discounts : List (PlainDate × Rat)) : Bool :=
  let last := r.ended.getD (dayOf r.year 12 31)
  let unpaid := p.unpaidOn (p.payments ++ discounts) last
  p.parts.isEmpty && p.used > 0 && p.debt == 0 && 0 < unpaid &&
    !(p.notices.filter (day ·.known ≤ day last)).getLast?.any (fun n => n.lost.all (unpaid ≤ ·)) &&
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
