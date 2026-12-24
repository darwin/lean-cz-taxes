import CzLaw.Dph.KontrolniHlaseni.Model
import CzTax.Vat.Returns

/-!
# CzTax.Vat.Statement — kontrolni hlaseni z evidence

Radky sestavujeme ze stejnych zaznamu jako priznani. Obsah hlaseni zavisi na dni: radne hlaseni obsahuje, co platce vedel
do konce lhuty, a kazda pozdejsi oprava chyby nebo doruceny opravny doklad zalozi nasledne hlaseni s uplnym obsahem.
-/

namespace CzTax.Vat

open Lean (Json toJson)
open Std.Time CzLaw.Dph.Tuzemsko CzLaw.Dph.KontrolniHlaseni

def partCode : Part → String
  | .a1 => "A1" | .a2 => "A2" | .a4 => "A4" | .a5 => "A5" | .b1 => "B1" | .b2 => "B2" | .b3 => "B3"

/-- Den, podle ktereho zaznam patri do hlaseni. Mesic odpoctu ve ctvrtletnim priznani zna jen zadani. -/
def statementDay (legal : Bool) (r : Record) : PlainDate := if legal then r.paper.claimed.getD r.date else r.date

/-- Doklad k uprave odpoctu ke dni `today` jeste nedosel, nebo ho dodavatel vystavit nemusi. -/
def awaiting (today : PlainDate) (r : Record) : Bool :=
  r.paper.interim.isSome && r.paper.received.all (day today < day ·)

/-- Zaznamy zname ke dni `today`. Puvodni radek prejde pod opravny doklad, ktery ho v hlaseni cely nahrazuje. -/
def known (today : PlainDate) (rs : List Record) : List Record :=
  let visible := rs.filter (·.paper.found.all (day · ≤ day today))
  visible.map fun r => match visible.find? (·.paper.replaces == some r.paper.key) with
    | some c => { r with number := c.number, paper := c.paper, id := c.id, original := c.original }
    | none => r

/-- Cele doklady pro posouzeni hranice, vcetne osvobozenych plneni a neodectenych nakupu. -/
def papers (bills : List Bill) (purchases : List Purchase) (changes : List Adjustment) : List Record :=
  let issued := (bills.filter (·.sale.abroad.isNone)).flatMap fun b =>
    if b.entries.isEmpty then
      [{ date := b.sale.point, rate := 0, amount := b.amount, source := "", id := b.sale.id
         partner := b.sale.partner, paper := b.sale.paper }]
    else b.entries
  let received := (purchases.filter (·.assessed.all (·.scope == some .assumed))).map fun p =>
    -- Na dokladu v preneseni dan neni, doplnuje ji az odberatel.
    { date := p.date, rate := p.rate, amount := if p.assessed.isSome then ⟨p.amount.base, 0⟩ else p.amount, source := ""
      id := p.id, paper := p.paper }
  issued ++ received ++ (changes.flatMap (·.entries)).filterMap fun r => match r.scope with
    | .domestic | .transferred => some r
    | .assumed => if r.input then none else some { r with amount := ⟨r.amount.base, 0⟩ }
    | _ => none

/-- Pole evidence, ktere je potreba doplnit. DIC se dopisuje k puvodnimu dokladu, cislo k tomu, ktery ho nese. -/
private def missing (row : Record) (part : Part) : List Json :=
  let table := if row.input || part == .a2 || part == .b1 then "nakupy" else "prodeje"
  let own := row.original.elim s!"{table}.{row.id}" fun _ => s!"opravy.{row.id}"
  let number := match row.source with
    | "zaloha" | "uhrada" => s!"{own}.platby.cisloDokladu"
    | "nedobytnost" | "nahrada" => s!"{own}.{if row.source == "nahrada" then "nahrady" else row.source}.cisloDokladu"
    | _ => s!"{own}.cisloDokladu"
  let field (path : String) := Json.mkObj [("pole", toJson path), ("den", toJson (toString row.date))]
  (if row.partner.isNone && !row.paper.unidentified then [field s!"{table}.{row.original.getD row.id}.dic"] else []) ++
    -- U sluzby a zbozi od osoby neusazene v tuzemsku pokyny dovoluji cislo vynechat.
    (if row.number.isNone && part != .a2 then [field number] else [])

private def pair (x : Amount) : Json := Json.mkObj [("zaklad", money x.base), ("dan", money x.tax)]

private def documents (rs : List Record) : String × Json := ("doklady", toJson (rs.map (·.id)).eraseDups)

/-- Zaklad a dan po sloupcich tiskopisu, soucet s dani a pouzite doklady. -/
private def totals (rs : List Record) : List (String × Json) :=
  let columns := [1, 2, 3].filterMap fun n =>
    let x := sum ((rs.filter (column ·.rate == n)).map (·.amount))
    if x.base == 0 && x.tax == 0 then none else some (toString n, pair x)
  [("sazby", Json.mkObj columns), ("celkem", money (rs.map (·.amount.gross)).sum), documents rs]

/-- Samostatny radek: jeden doklad a jeden kalendarni mesic, v preneseni i jeden predmet plneni.
-- MODEL: [vat.statement-row] zaznamy se stejnym cislem v jednom mesici povazujeme za souhrnny doklad a uvedeme posledni
-- den. Kalendar plateb ma radek za kazdy mesic, dve splatky v jednom mesici evidence do dvou radku nerozdeli. -/
private def rowOf (part : Part) (rs : List Record) : Option (Json × List Json) := do
  let head ← rs.head?
  let last := rs.foldl (fun d r => later d (r.paper.taxDay.getD r.date)) (head.paper.taxDay.getD head.date)
  let gaps := (rs.flatMap (missing · part)).foldl (fun known x => if known.contains x then known else known ++ [x]) []
  return (Json.mkObj ([("dic", toJson head.partner), ("cisloDokladu", toJson head.number), ("den", toJson (toString last))] ++
    (if part == .a1 then [("zaklad", money (rs.map (·.amount.base)).sum), documents rs] else totals rs) ++
    head.paper.subject.toList.map (fun k => ("kodPredmetu", toJson k)) ++
    (if part == .b2 && rs.any (·.paper.proportional) then [("pouzitPomer", toJson true)] else []) ++ (if head.paper.overdue then [("priznak", toJson "P")] else []) ++ (if head.source == "interni" then [("interniCislo", toJson true)] else [])), gaps)

/-- Obsah hlaseni za jedno obdobi podle stavu ke dni `today`. -/
def content (today : PlainDate) (whole own : List Record) : List (String × Json) :=
  let whole := known today whole
  let rows := (known today own).map fun r =>
    -- Do doruceni opravneho dokladu se uvadi interni cislo a den, kdy se platce o zmene dozvedel.
    let r := if awaiting today r then
        { r with number := some r.id, source := "interni", paper := { r.paper with taxDay := r.paper.interim } } else r
    (part r ((whole.filter (·.paper.key == r.paper.key)).map (·.amount.gross)).sum, r)
  let month (r : Record) := let d := r.paper.taxDay.getD r.date; (d.year.toInt, d.month.val, r.paper.subject, r.paper.overdue)
  let detail (p : Part) :=
    let mine := (rows.filter (·.1 == p)).map (·.2)
    let groups := (mine.map fun r => (r.paper.key, month r)).eraseDups.filterMap fun k =>
      rowOf p (mine.filter fun r => (r.paper.key, month r) == k)
    if groups.isEmpty then [] else [(partCode p, toJson (groups.map (·.1)), groups.flatMap (·.2))]
  let summed (p : Part) :=
    let mine := (rows.filter (·.1 == p)).map (·.2)
    if mine.isEmpty then [] else [(partCode p, Json.mkObj (totals mine), [])]
  let parts := detail .a1 ++ detail .a2 ++ detail .a4 ++ summed .a5 ++ detail .b1 ++ detail .b2 ++ summed .b3
  let records := rows.map (·.2)
  -- Chybu opravuje jediny zaznam. Mezi doklady k zaloham a vyuctovani ho nerozdelime, ani dve opravy jednoho dokladu.
  let shared (r : Record) := r.paper.replaces.all fun k =>
    records.any fun o => o.paper.replaces == some k && o.paper.key != r.paper.key
  let split := ((records.filter fun r => r.paper.found.isSome && shared r).map fun r => (r.id, r.date)).eraseDups
  let gaps := parts.flatMap (·.2.2) ++ split.map fun (id, date) => Json.mkObj [
    ("pole", toJson s!"opravy.{id}"), ("den", toJson (toString date)),
    ("zprava", toJson "opravu chyby rozdělte v hlášení mezi jednotlivé doklady ručně")]
  let control := (outputLines ++ valueLines ++ inputLines).filterMap fun n =>
    if !records.any (line · == n) then none else
      let x := lineAmount records n
      if x.base == 0 && x.tax == 0 then none
      else some (toString n, if valueLines.contains n then Json.mkObj [("zaklad", money x.base)] else pair x)
  [("casti", Json.mkObj (parts.map fun (k, v, _) => (k, v))), ("kontrolniRadky", Json.mkObj control),
    ("uplne", toJson gaps.isEmpty), ("chybi", toJson gaps)]

private def omitted (r : Record) : String :=
  if r.source == "registrace" then "Odpočet při registraci"
  else if r.source == "vyrovnani" then "Vyrovnání odpočtu"
  else if r.source == "zruseni" then "Snížení odpočtu při zrušení registrace"
  else if r.source == "zruseniDluh" then "Snížení odpočtu z neuhrazeného nákupu"
  else if r.paper.overdue then "Oprava odpočtu z neuhrazeného nákupu"
  else if r.scope == .revision then "Roční oprava poměrného odpočtu"
  else if r.input then "Odpočet daně, kterou plátce přiznal sám"
  else if r.scope == .imported then "Dovoz zboží"
  else if r.scope == .exported then "Vývoz zboží"
  else if r.scope == .shipped then "Dodání zboží do jiného státu EU"
  else if r.scope == .credited || r.scope == .exempt then "Osvobozené plnění"
  else "Plnění s místem mimo tuzemsko"

/-- § 101c az § 101f: hlaseni za kazde obdobi roku, ve kterem k nemu vznikla povinnost. -/
def statements (r : Regime) (legal : Option Bool) (who : Identity) (bills : List Bill) (purchases : List Purchase)
    (changes : List Adjustment) (records : List Record) : Except String (List Json) := do
  let company := legal.getD false
  let date := statementDay company
  let own := (records.filter fun x => active (who.on x.date) x.date && (date x).year.toInt == r.year).mergeSort
    fun a b => day (date a) ≤ day (date b)
  let whole := papers bills purchases changes
  for x in whole do
    if !x.input && x.number.isSome && whole.any (fun y => y.paper.key == x.paper.key && y.partner != x.partner) then
      throw s!"$.prodeje: doklad číslo {x.number.getD ""} má u různých položek jiné dic, sjednoťte je"
  let periods := ((own.filter stated).map fun x => statementPeriod r company (date x)).foldl
    (fun ps p => if ps.any (·.start == p.start) then ps else ps ++ [p]) []
  return periods.map fun p =>
    let here := own.filter fun x => p.contains (date x)
    let mine := here.filter stated
    let due := statementDeadline p
    let news := mine.flatMap fun x => x.paper.found.toList ++ (if awaiting due.last x then x.paper.received.toList else [])
    let later := ((news.filter (amendment due.last · == .subsequent)).mergeSort (day · ≤ day ·)).eraseDups
    let filing := containing p.start (quarterlyAt r p.start)
    let outside := (here.filter (!stated ·)).map fun x =>
      Json.mkObj [("id", toJson x.id), ("radek", toJson (line x)), ("duvod", toJson (omitted x))]
    Json.mkObj (periodFields p ++ [("lhuta", deadlineJson due ``statementDeadline "§ 101e ZDPH, § 33 odst. 4 DŘ"),
        ("priznani", Json.mkObj (periodFields filing)), ("mimoHlaseni", toJson outside)] ++
      content due.last whole mine ++
      (if legal.isNone && quarterlyAt r p.start then [("predpoklad", toJson
        "Hlášení počítáme za čtvrtletí jako u fyzické osoby. Právnická osoba ho podává každý měsíc, doplňte pravnickaOsoba.")]
        else []) ++
      (if later.isEmpty then [] else [("nasledna", toJson (later.map fun found => Json.mkObj ([
        ("zjisteno", toJson (toString found)), ("podatDo", toJson (toString (subsequentDeadline found)))] ++
        content found whole mine)))]))

end CzTax.Vat
