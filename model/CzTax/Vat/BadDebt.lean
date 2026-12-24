import CzLaw.Dph.NedobytnePohledavky.Model
import CzTax.Vat.Overdue

/-!
# CzTax.Vat.BadDebt — dan z nezaplacenych prodeju

Prodej nese duvody opravy, uhrady a dalsi prijate castky. Model je projde v poradi dnu, u kazde zmeny neobdrzene uplaty
zalozi zaznam do priznani a zkontroluje, zda duvod v ten den opravu dovoloval.
-/

namespace CzTax.Vat

open Lean (Json toJson)
open Std.Time CzLaw.Dph CzLaw.Dph.Tuzemsko CzLaw.DanovyRad.Deadlines
open NedobytnePohledavky (Ground Wording Receivable Event Proceeding)

/-- Duvody v poradi pismen § 46 odst. 1. -/
def grounds : List (String × Ground) := [("exekuce", .enforcement), ("zastavenaExekuce", .exhausted),
  ("insolvence", .insolvency), ("pozustalost", .estate), ("odhad", .estimate), ("neprihlaseno", .unfiled),
  ("zastavenaJinaExekuce", .otherExhausted), ("jinaExekuce", .otherEnforcement), ("vyzvy", .reminders)]

def writeOffKeys := ["duvod", "datum", "doruceno", "bezDokladu", "cisloDokladu", "neobdrzeno", "exekucniPrikaz",
  "konecExekuce"]

/-- Oprava podle § 46 odst. 1 pro rocni souhrn za dluznika. -/
structure Written where
  date : PlainDate
  wording : Wording
  ground : Ground
  /-- Pohledavka vcetne dane v den opravy. -/
  claim : Rat

structure BadDebt where
  id : String
  path : String
  debtor : Option String
  records : List Record := []
  written : List Written := []
  details : Json

/-- Udalost mimo duvody opravy: uhrada, jina prijata castka nebo zmena ceny. -/
private structure Movement where
  date : PlainDate
  event : Event
  source : String
  number : Option String := none
  /-- Oprava ceny podle § 42, ktera zmenu zpusobila. -/
  repricing : Option String := none
  /-- Den, od ktereho bezi lhuta pro vystaveni dokladu.
  -- MODEL: [vat.bad-debt-document] u zakladni opravy bezi od zjisteni, pro ktere se veritel rozhodl opravu provest. Ten den
  evidence nezna, lhutu proto neukaze. -/
  fact : Option PlainDate := some date

/-- Prubezny stav jednoho prodeje. -/
private structure Progress where
  claim : Receivable
  rest : List Movement
  records : List (Record × Movement) := []
  written : List Written := []
  /-- Posledni duvod podle § 46 a posledni den pro dodatecne opravy. -/
  ground : Option Ground := none
  until_ : Option PlainDate := none

private structure Context where
  regime : Regime
  who : Identity
  sale : Sale
  proceedings : List Proceeding

private def Context.period (x : Context) (d : PlainDate) : Period :=
  containing d (d.year.toInt == x.regime.year && quarterlyAt x.regime d)

private def Context.paid (x : Context) (d : PlainDate) : Bool := active (x.who.on d) d

/-- Zmena stavu ke dni `date`. Bez zmeny dane zaznam nevznikne. -/
private def Context.move (x : Context) (p : Progress) (m : Movement) : Except String Progress := do
  let next := p.claim.after m.event
  let change := p.claim.reduction.minus next.reduction
  let p := { p with claim := next }
  if change.base == 0 && change.tax == 0 then return p
  -- MODEL: [vat.bad-debt-closed] opravu veritele, ktery uz neni platce (§ 46fa), evidence nepocita.
  if !x.paid m.date then
    throw s!"$.prodeje.{x.sale.id}: opravu daně z nezaplaceného prodeje po zrušení registrace evidence neumí ({m.date})"
  let s := x.sale
  let entry : Record := {
    date := m.date, rate := s.item.rate, amount := change, source := m.source, number := m.number, partner := s.partner
    id := m.repricing.getD s.id, original := m.repricing.map fun _ => s.id, uncounted := s.uncounted
    paper := { key := paperKey false s.partner m.number s!"{s.id}/{m.source}/{p.records.length}"
               unidentified := s.unidentified, overdue := true } }
  return { p with records := p.records ++ [(entry, m)] }

/-- Uhrady a zmeny ceny do dne `date` vcetne. Dodatecnou opravu po peti letech uz nelze provest. -/
private def Context.advance (x : Context) (p : Progress) (date : Option PlainDate) : Except String Progress := do
  let (now, rest) := p.rest.partition fun m => date.all (day m.date ≤ day ·)
  now.foldlM (init := { p with rest }) fun p m =>
    if p.until_.any (day · < day m.date) then pure p else x.move p m

/-- § 46f: jeden radek pole nedobytnost. -/
private def Context.step (x : Context) (sale : InputObj) (p : Progress) (a : InputObj) : Except String Progress := do
  let s := x.sale
  let reason ← code a "duvod" (grounds.map (·.1) ++ ["dodatecna", "zruseniKonkursu"])
  let fact ← requiredDate a "datum"
  let delivered ← optionalDate a "doruceno"
  let bare ← flag a "bezDokladu"
  let number ← documentNumber a
  let amount ← if given a "neobdrzeno" then some <$> centAmount a "neobdrzeno" else pure none
  if bare then forbid a ["doruceno", "cisloDokladu"] "s polem bezDokladu opravný doklad nevzniká"
  if bare && s.point.year.toInt < 2025 then
    throw s!"{a.path}.bezDokladu: opravu bez dokladu dovoluje zákon až u plnění od roku 2025"
  if day fact < day s.point || delivered.any (day · < day fact) || fact.year.toInt > 2027 then
    throw s!"{a.path}: nesouhlasí pořadí dnů. Po dni plnění následuje datum, po něm doruceno. Počítáme do konce roku 2027"
  let p ← x.advance p (some fact)
  if p.records.any (day fact < day ·.1.date) then
    throw s!"{a.path}.datum: řádky nedobytnosti seřaďte podle dne, předchozí oprava patří k pozdějšímu dni"
  let ground := grounds.lookup reason
  if reason != "exekuce" && reason != "jinaExekuce" then forbid a ["exekucniPrikaz"] "pole patří k důvodům exekuce a jinaExekuce"
  if reason != "zastavenaJinaExekuce" then forbid a ["konecExekuce"] "pole patří k důvodu zastavenaJinaExekuce"
  let event ← match ground with
    | some g => pure (Event.corrected amount (g == .estimate))
    | none => do
      if p.ground.isNone then throw s!"{a.path}.duvod: {reason} navazuje na předchozí opravu, zapište nejdřív její důvod"
      if reason == "zruseniKonkursu" then
        if !p.ground.any [.insolvency, .unfiled].contains then throw s!"{a.path}.duvod: předchozí oprava nevznikla kvůli insolvenci"
        forbid a ["neobdrzeno"] "zrušený konkurs vrací celou opravu"
        pure .cancelled
      else pure (.revised (← requiredMoney a "neobdrzeno"))
  let short (c : Receivable) := s!"{a.path}.neobdrzeno: nezaplacený zbytek ceny je {fmtAmount c.unpaid} Kč"
  if amount.any (p.claim.unpaid < ·) then throw (short p.claim)
  if (ground == some .estimate || ground == some .unfiled) && amount.isNone then
    throw s!"{a.path}.neobdrzeno: chybí kvalifikovaný odhad částky včetně daně, kterou nedostanete"
  let decrease := decide (p.claim.reduction.base < (p.claim.after event).reduction.base)
  if reason == "dodatecna" && !decrease then
    throw s!"{a.path}.neobdrzeno: dodatečná oprava zvyšuje neobdrženou částku. Její snížení vyplyne z plateb a náhrad"
  if decrease && !bare && delivered.isNone then
    throw s!"{a.path}.doruceno: chybí den, kdy odběratel dostal opravný doklad. Tím dnem se daň snižuje (§ 46f odst. 1)"
  let date := NedobytnePohledavky.effective fact delivered decrease
  let p ← x.advance p (some date)
  if amount.any (p.claim.unpaid < ·) then throw (short p.claim)
  let since := if ground.isSome && !p.claim.estimated then none else some fact
  let next ← x.move p { date, event, source := "nedobytnost", number := number, fact := since }
  let some g := ground | do
    return if reason == "zruseniKonkursu" then { next with ground := none, until_ := none } else next
  -- Podminky duvodu.
  let w := NedobytnePohledavky.wording s.point date
  if !g.available w then throw s!"{a.path}.duvod: {reason} lze použít až u plnění od roku 2025"
  if w == .until2024 && s.unidentified then
    throw s!"{a.path}: u plnění do konce roku 2024 musel být odběratel plátce, prodej ale DIČ nemá"
  let due ← optionalDate sale "splatnost"
  let order ← optionalDate a "exekucniPrikaz"
  if [.otherExhausted, .otherEnforcement, .reminders].contains g && due.isNone then
    throw s!"{sale.path}.splatnost: chybí den splatnosti, od kterého běží čekací doba"
  if [.enforcement, .otherEnforcement].contains g && order.isNone then
    throw s!"{a.path}.exekucniPrikaz: chybí den vydání prvního exekučního příkazu"
  let current := s.point.year.toInt == x.regime.year
  if current then forbid sale ["puvodneCtvrtletne"] "délku období letošního prodeje určuje pole ctvrtletne"
  let quarter ← if current then pure (quarterlyAt x.regime s.point)
    else if g == .estimate then requiredFlag sale "puvodneCtvrtletne" else flag sale "puvodneCtvrtletne"
  let supplied := containing s.point quarter
  if let some last := g.waiting w { supplied, due, order } then
    if day fact ≤ day last then throw s!"{a.path}.datum: z tohoto důvodu lze daň opravit nejdřív {last.addDays 1}"
  if g == .otherExhausted then
    let ended ← requiredDate a "konecExekuce"
    if day fact < day ended || !due.any (NedobytnePohledavky.recent ended) then
      throw s!"{a.path}.konecExekuce: exekuce musela skončit do dne opravy a nejdřív v roce před rokem splatnosti"
  -- Zmena odhadu podle § 46b lhutu nema.
  if !p.claim.estimated then
    if let some last := NedobytnePohledavky.limit supplied NedobytnePohledavky.correctionYears x.proceedings then
      if day last.last < day date then
        throw (s!"{a.path}: lhůta pro opravu skončila {last.last}. Po dobu exekuce, insolvence a dalších řízení neběží, " ++
          "zapište je do pole rizeni")
  if g == .reminders then
    if !NedobytnePohledavky.smallEnough w p.claim.unpaid then
      throw s!"{a.path}.duvod: po dvou výzvách lze opravit pohledávku nejvýš {if w == .from2027 then "20 000" else "10 000"} Kč včetně daně"
    let last := x.period (((x.regime.ended.filter (·.year == date.year)).getD (dayOf date.year.toInt 12 31)))
    if !NedobytnePohledavky.onTime w fact date last then
      throw (s!"{a.path}.doruceno: do konce roku 2026 patří oprava po dvou výzvách do posledního období roku, ve kterém se " ++
        "podmínky splnily (§ 46 odst. 9). Doklad doručte v něm, nebo opravu uplatněte od roku 2027")
  return { next with
    ground := some g, written := next.written ++ [⟨date, w, g, p.claim.unpaid⟩]
    until_ := (NedobytnePohledavky.limit (x.period date) NedobytnePohledavky.additionalYears x.proceedings).map (·.last) }

private def recordRow (e : Record) (m : Movement) : Json :=
  Json.mkObj ([("datum", toJson (toString e.date)), ("zaklad", money e.amount.base), ("dan", money e.amount.tax),
    ("radek", toJson (line e)), ("druh", toJson e.source)] ++ identityJson e.number none ++
    m.fact.toList.map fun d => ("vystavitDo", toJson (toString (NedobytnePohledavky.issueLimit d).last)))

/-- Kdy lze u male nezaplacene pohledavky nejdriv opravit dan po dvou vyzvach. -/
private def Context.possible (x : Context) (c : Receivable) (due : PlainDate) : Option Json := do
  let s := x.sale
  let final := dayOf x.regime.year 12 31
  let w := NedobytnePohledavky.wording s.point final
  guard (Ground.available .reminders w && 0 < c.unpaid && NedobytnePohledavky.smallEnough w c.unpaid && x.regime.ended.isNone)
  let waited := (← Ground.waiting .reminders w { supplied := x.period s.point, due := some due }).addDays 1
  guard (day waited ≤ day final)
  let first := if w == .from2025 then (x.period final).start else dayOf x.regime.year 1 1
  let last := (NedobytnePohledavky.limit (x.period s.point) NedobytnePohledavky.correctionYears x.proceedings).map (·.last)
  guard (!last.any (day · < day (later first waited)))
  return Json.mkObj [("neuhrazeno", money c.unpaid), ("od", toJson (toString (later first waited))), ("do", dateJson last)]

/-- Oprava dane z prodeje podle § 46 az 46g. Prodej bez teto opravy vrati jen moznost, ktera se nabizi. -/
def badDebt (r : Regime) (who : Identity) (a : InputObj) (b : Bill) (changes : List Adjustment) : Except String (Option BadDebt) := do
  let s := b.sale
  let rows ← a.entries "nedobytnost" writeOffKeys
  let received ← (← a.entries "nahrady" ["datum", "castka", "cisloDokladu"]).mapM fun x => do
    let value ← requiredMoney x "castka"
    if value == 0 then throw s!"{x.path}.castka: uveďte kladnou částku"
    return ({ date := ← requiredDate x "datum", event := .paid value, source := "nahrada", number := ← documentNumber x } : Movement)
  let proceedings ← (← a.entries "rizeni" ["od", "do"]).mapM fun x => do
    let start ← requiredDate x "od"
    let finish ← optionalDate x "do"
    if finish.any (day · < day start) then throw s!"{x.path}.do: řízení skončilo dřív, než začalo"
    return (⟨start, finish⟩ : Proceeding)
  if given a "dluznik" && s.partner.isSome then throw s!"{a.path}.dluznik: odběratele určuje dic, pole vynechte"
  let debtor ← if given a "dluznik" then some <$> label a "dluznik" else pure s.partner
  let due ← optionalDate a "splatnost"
  if due.any (day · < day (dayOf 2020 1 1)) then throw s!"{a.path}.splatnost: uveďte den od roku 2020"
  if rows.isEmpty then
    forbid a ["nahrady", "rizeni", "dluznik", "puvodneCtvrtletne"] "pole doplňuje nedobytnost"
  let x : Context := { regime := r, who, sale := s, proceedings := proceedings.mergeSort fun p q => day p.start ≤ day q.start }
  let mine := changes.filter (·.original == s.id)
  let uniform := b.taxable && !s.reversed && b.entries.all (·.rate == s.item.rate) && b.amount.gross > 0
  if !uniform then
    if rows.isEmpty then return none
    throw s!"{a.path}.nedobytnost: opravit lze jen prodej, ze kterého jste přiznali daň v jediné sazbě"
  let paid := s.payments.map fun p => ({ date := p.date, event := .paid p.paid, source := "uhrada", number := if day p.date < day s.point then none else p.number } : Movement)
  -- § 46a odst. 8: po oprave ceny se vychazi z opraveneho zakladu. Vracene penize snizi prijatou uplatu.
  let repriced := mine.flatMap fun c =>
    let change (date : PlainDate) (event : Event) : Movement :=
      { date, event, source := "zmenaCeny", number := c.entries.head?.bind (·.number), repricing := some c.id }
    change ((c.entries.head?.map (·.date)).getD c.fact) (.repriced c.delta) :: c.received.toList.map fun d => change d (.paid c.cash)
  let all := (paid ++ received ++ repriced).mergeSort fun p q => day p.date ≤ day q.date
  let start : Progress := { claim := { amount := b.amount }, rest := all }
  if rows.isEmpty then
    let some due := due | return none
    let final ← x.advance start (some (dayOf r.year 12 31))
    return (x.possible final.claim due).map fun j => { id := s.id, path := a.path, debtor, details := Json.mkObj [("moznaOprava", j)] }
  if mine.any fun c => c.error || c.delta.gross > 0 then
    throw s!"{a.path}.nedobytnost: opravu daně z nezaplaceného prodeje s opravou chyby nebo zvýšením ceny nepočítáme"
  let last ← rows.foldlM (init := start) fun p row => x.step a p row
  let final ← x.advance last none
  if final.written.any (·.ground == .reminders) && debtor.isNone then
    throw s!"{a.path}.dluznik: doplňte dic nebo označení odběratele. Opravy po dvou výzvách mají roční souhrn za jednoho dlužníka"
  let records := final.records.map (·.1)
  let yearly := records.filter (·.date.year.toInt ≤ r.year)
  let total := sum (yearly.map (·.amount))
  let quarter := if s.point.year.toInt == r.year then quarterlyAt r s.point else (a.fields.get? "puvodneCtvrtletne") == some (.bool true)
  let limit := NedobytnePohledavky.limit (containing s.point quarter) NedobytnePohledavky.correctionYears x.proceedings
  return some {
    id := s.id, path := a.path, debtor, records, written := final.written
    details := Json.mkObj [("zmeny", toJson (final.records.map fun (e, m) => recordRow e m)), ("snizenyZaklad", money (-total.base)),
      ("snizenaDan", money (-total.tax)), ("opravitDo", dateJson (limit.map (·.last))),
      -- MODEL: [vat.bad-debt-obstacles] prekazky podle § 46 odst. 3 a 4 evidence nezna.
      ("predpoklad", toJson ("Opravu daně počítáme bez překážek podle § 46 odst. 3 a 4, například u spojené osoby nebo " ++
        "nespolehlivého odběratele. K přiznání patří příloha podle § 46f."))] }

/-- § 46 odst. 1 pism. i) bod 3: rocni souhrn malych pohledavek za kazdym dluznikem. Pohledavka opravena v roce z vice
duvodu se pocita jednou. -/
def yearlyClaims (debts : List BadDebt) : Except String Unit := do
  for d in debts do
    for c in d.written do
      if c.ground == .reminders then
        let total (counts : Written → Bool) := (debts.filterMap fun o => do
          guard (o.debtor == d.debtor)
          return (← o.written.find? fun e => e.date.year == c.date.year && counts e).claim).sum
        let (all, small) := (total fun _ => true, total (·.ground == .reminders))
        if !NedobytnePohledavky.withinYear c.wording all small then
          let (shown, limit) := if c.wording == .from2027 then (small, "100 000") else (all, "20 000")
          throw (s!"{d.path}.nedobytnost: opravené pohledávky za jedním odběratelem dávají za rok {c.date.year.toInt} " ++
            s!"{fmtAmount shown} Kč. Po dvou výzvách smí být souhrn nejvýš {limit} Kč včetně daně")

/-- Radek 33 priznani: opravy dane z nezaplacenych prodeju s opacnym znamenkem. -/
def badDebtLine (inside : List Record) : Option Int :=
  let mine := inside.filter fun e => !e.input && e.paper.overdue
  if mine.isEmpty then none else some (rounded (-(mine.map (·.amount.tax)).sum))

end CzTax.Vat
