import CzTax.Vat.BadDebt
import CzLaw.Dph.Zbozi.Model

namespace CzTax.Vat

open Lean (Json toJson)
open Std.Time CzLaw.Dph CzLaw.Dph.Tuzemsko CzLaw.Dph.PoskytnuteSluzby CzLaw.DanovyRad.Deadlines

/-- Historicke obraty nejsou prodeje v evidenci. Pocet let zvolime pred jejich pridanim. -/
def firstYear (year : Nat) (turns : List Turn) : Nat :=
  turns.foldl (fun y t => min y t.date.year.toInt.toNat) (min year 2024)

/-- Prazdny seznam potvrzuje nulu. Chybejici mesice v dolozenem soupisu maji nulovy obrat. -/
def history (a : InputObj) (first year : Nat) (turns : List Turn) : Except String (List Turn) := do
  let opening ← optionalDate a "platceOd"
  let decision ← optionalDate a "rozhodnuti"
  let known := opening.orElse fun _ => decision.map (·.addDays 1)
  let needed := year == first || turns.any (·.date.year.toInt == (first : Int))
  let key := s!"obrat{first - 1}"
  for name in ["obrat2019", "obrat2020", "obrat2021", "obrat2022", "obrat2023"] do
    if (name != key || !needed) && (a.fields.get? name).isSome then
      throw s!"{a.path}.{name}: obrat zadejte jen za rok před začátkem evidence v letech 2020 až 2024"
  if (a.fields.get? key).isNone then
    if needed && !active known (dayOf first 1 1) then
      throw s!"{a.path}.{key}: doložte obrat od února do prosince {first - 1}, nulový potvrďte seznamem []"
    return []
  let mut prior : List Turn := []
  for x in ← a.entries key ["mesic", "obrat", "jenBezNaroku"] do
    let m := (← requiredAmount x "mesic").toNat
    if m < 2 || m > 12 || prior.any (·.date.month.val.toNat == m) then
      throw s!"{x.path}.mesic: očekávám měsíc 2 až 12 právě jednou"
    let amount ← requiredMoney x "obrat"
    let kind := if ← flag x "jenBezNaroku" then Kind.exemptIncluded else Kind.taxable
    if amount == 0 then throw s!"{x.path}.obrat: uveďte jen měsíce s kladným obratem"
    prior := ⟨monthDay (first - 1 : Nat) m 1, amount, kind, false⟩ :: prior
  if (prior.map (·.amount)).sum > (CzLaw.Dph.Registrace.rollingLimit (first - 1) 12 : Rat) &&
      prior.any (·.kind == .taxable) && !active known (dayOf first 2 1) then
    throw s!"{a.path}.{key}: limit překročen už před rokem {first}, doložte platceOd"
  return prior

/-- `outside` jsou dny plneni s narokem na odpocet mimo obrat. -/
def register (a : InputObj) (first year : Nat) (turns : List Turn) (month : Nat := 12)
    (earlyChoice := false) (outside : List PlainDate := []) : Except String Status := do
  let opening ← optionalDate a "platceOd"
  let decision ← optionalDate a "rozhodnuti"
  let election ← optionalDate a "volba"
  if opening.isSome && decision.isSome then throw s!"{a.path}: zadejte jen platceOd nebo rozhodnuti"
  if election.any (·.year.toInt < 2025) || (year ≤ 2024 && earlyChoice) then
    throw s!"{a.path}: volbu dřívějšího plátcovství podle § 6 lze použít až od roku 2025"
  let mut result := status first turns opening decision none false (if year == first then month else 12) false outside
  for y in [first + 1:year + 1] do
    result := status y turns result.start decision election (y > 2025 && result.exempt)
      (if y == year then month else 12) (y == year && earlyChoice) outside
  return result

def statusJson (s : Status) (date : PlainDate) (hasHistory := true) (ended : Option PlainDate := none) : Json :=
  let r := s.turnover
  let window := if date.year.toInt < 2025 then
    [("obratZa12Mesicu", if hasHistory || date.month.val == 12 then money r.rolling else Json.null)]
    else []
  Json.mkObj (window ++ [("keDni", toJson (toString date)), ("platce", toJson (active (standing s.start ended date) date)),
    ("platceOd", dateJson s.start)] ++ (ended.toList.map fun d => ("platceDo", toJson (toString d))) ++ [
    ("obrat", money r.turnover), ("nizsi", dateJson r.lowerCrossing),
    ("vyssi", dateJson r.upperCrossing), ("volbaVcas", toJson s.early), ("jenBezNaroku", toJson s.exempt),
    ("povinnostOd", dateJson s.first), ("prihlaskaDo", dateJson (s.first.map application)),
    ("druhaPrihlaskaDo", dateJson (s.second.map application))])

def regime (a : InputObj) (year : Nat) (start : Option PlainDate) : Except String Regime := do
  let q ← flag a "ctvrtletne"
  let r : Regime := {
    year, quarterly := q, kept := ← flag a "pokracovani", group := ← flag a "skupina",
    turnover := ← if q then requiredMoney a "minulyObrat" else centAmount a "minulyObrat",
    notified := ← optionalDate a "oznameno", unreliable := ← optionalDate a "nespolehlivyOd",
    exception := ← flag a "vyjimka", ended := ← optionalDate a "platceDo", succeeded := ← flag a "zruseniBezSnizeni" }
  if r.ended.isNone then forbid a ["zruseniBezSnizeni"] "pole doplňuje platceDo"
  if let some last := r.ended then
    if last.year.toInt != (year : Int) then
      throw s!"{a.path}.platceDo: evidence končí rokem zrušení registrace, zadejte den z roku {year}"
    if !active start last then throw s!"{a.path}.platceDo: v tento den ještě nejde o plátce"
  if q && !start.any (admissible r) then
    throw s!"{a.path}.ctvrtletne: ověřte rok registrace, obrat, skupinu, spolehlivost a včasné oznámení"
  return r

structure Transfer where
  path : String
  period : PlainDate
  date : PlainDate
  paid : Rat
  refund : Rat

def transfers (a : InputObj) (table := "vyporadani") : Except String (List Transfer) := do
  let rows ← a.entries table ["obdobi", "datum", "odvod", "vratka"]
  rows.mapM fun x => do
    let paid ← centAmount x "odvod"
    let refund ← centAmount x "vratka"
    if (paid == 0) == (refund == 0) then throw s!"{x.path}: uveďte právě jeden kladný odvod či vratku"
    return ⟨x.path, ← requiredDate x "obdobi", ← requiredDate x "datum", paid, refund⟩

/-- Platba bez priznani by z vypoctu beze stopy zmizela. Priznani jinych let evidence nesestavuje. -/
def assigned (year : Int) (periods : List Period) (movements : List Transfer) : Except String Unit := do
  for t in movements do
    if t.period.year.toInt == year && !periods.any (·.contains t.period) then
      throw (s!"{t.path}.obdobi: k {t.period} žádné přiznání nepatří. Uveďte den uvnitř období, za které přiznání " ++
        "podáváte")

/-- Odpocet ma na tiskopisu dva sloupce. Dan v plne vysi a dan pred kracenim se proto zaokrouhli zvlast. -/
def rowJson (rs : List Record) (n : Nat) : Json :=
  let x := lineAmount rs n
  let cut := rs.filter (·.reduced)
  let values := if valueLines.contains n then [("hodnota", toJson (rounded x.base))]
    else (if n == 45 then [] else [("zaklad", toJson (rounded x.base))]) ++
      [("dan", toJson (rounded (lineAmount (rs.filter (!·.reduced)) n).tax))] ++
      (if cut.any (line · == n) then [("kraceny", toJson (rounded (lineAmount cut n).tax))] else [])
  Json.mkObj (values ++ [("doklady", toJson ((rs.filter (fun r => line r == n)).map recordJson))])

/-- Radky bezneho platce vypisujeme vzdy, ostatni sledovane radky jen s dokladem. -/
def shown (rs : List Record) (n : Nat) : Bool := [1, 2, 40, 41].contains n || rs.any (line · == n)

/-- § 76 odst. 6 a 7. Vyporadaci koeficient pocitame ze zadanych plneni roku od zacatku platcovstvi. -/
def reduction (a : InputObj) (year : Int) (who : Identity) (records : List Record)
    (purchases : List Purchase) : Except String Reduction := do
  let own := records.filter fun r => r.date.year.toInt == year && active (who.on r.date) r.date
  let final := Kraceni.yearly own
  if (own.any (·.reduced) || purchases.any (·.needsAdvance year)) && !given a "zalohovyKoeficient" then
    throw (s!"{a.path}.zalohovyKoeficient: chybí. Zadejte vypořádací koeficient z minulého roku, a pokud loni žádná plnění " ++
      "nebyla, vlastní odhad v procentech")
  let advance ← if given a "zalohovyKoeficient" then Kraceni.lifted <$> wholePercent a "zalohovyKoeficient" else pure final
  return { advance, final, credit := Kraceni.volume Kraceni.credits own, exempt := Kraceni.volume Kraceni.exempts own }

/-- Radek 53 posledniho priznani. Dorovnani majetku z minulych let k nemu pripocteme v celych korunach. -/
def settled (periods : List Period) (k : Reduction) (aligned : Rat) (records : List Record) : Int :=
  let filed := periods.map fun p =>
    let b := balance (records.filter (p.contains ·.date)) k.advance
    (b.reducible, b.reduced)
  Kraceni.settlement k.final filed + rounded aligned

/-- Koeficienty jednoho priznani. Vyporadani ma jen posledni priznani roku. -/
structure Cut where
  advance : Int := 100
  /-- Koeficient a zmena odpoctu na radku 53. -/
  settlement : Option (Int × Int) := none
  /-- Tataz zmena bez dodatecne opravenych chyb. -/
  before : Int := 0
  /-- Upravy odpoctu z majetku na radku 60. -/
  adjusted : List Adjusted := []
  adjustedBefore : Int := 0

/-- Radek 60 v celych korunach. -/
def Cut.adjustment (c : Cut) : Int := rounded (c.adjusted.map (·.tax)).sum

/-- Cast plneni, kterou platce do koeficientu nezapocte, oba kroky kraceni a uprava odpoctu z majetku. -/
def reducedRows (rs : List Record) (r : Balance) (c : Cut) : List (String × Json) :=
  let aside := rs.filter (·.uncounted)
  let part (n : Record → Bool) := rounded (Kraceni.volume n (aside.map fun x => { x with uncounted := false }))
  (if aside.isEmpty then [] else
    [("51", Json.mkObj [("sNarokem", toJson (part Kraceni.credits)), ("bezNaroku", toJson (part Kraceni.exempts))])]) ++
  (if !rs.any (·.reduced) then [] else [("52", Json.mkObj [("kraceny", toJson r.reducible), ("koeficient", toJson c.advance),
    ("odpocet", toJson r.reduced)])]) ++
  (c.settlement.toList.map fun (k, change) => ("53", Json.mkObj [("koeficient", toJson k), ("zmena", toJson change)])) ++
  (if c.adjusted.isEmpty then [] else [("60", Json.mkObj [("uprava", toJson c.adjustment),
    ("majetek", toJson (c.adjusted.map fun x => Json.mkObj [("id", toJson x.id), ("castka", money x.tax)]))])])

def returnJson (records : List Record) (payments : List Transfer) (p : Period) (identified := false) (cut : Cut := {}) : Json :=
  let rs := records.filter (p.contains ·.date)
  let r := balance rs cut.advance ((cut.settlement.map (·.2)).getD 0 + cut.adjustment)
  let before := balance (rs.filter (·.source != "chyba")) cut.advance (cut.before + cut.adjustedBefore)
  let movements := payments.filter (p.contains ·.period)
  let overdue := overdueLine records rs p.finish.year.toInt cut.advance (cut.settlement.map (·.1))
  let lines := ((outputLines ++ valueLines ++ inputLines).filter (shown rs)).map fun n => (toString n, rowJson rs n)
  -- Obdobi identifikovane osoby je cely mesic, i kdyz se behem nej stala platcem.
  let due := deadline (if identified then containing p.start false else p)
  Json.mkObj (periodFields p ++ (if identified then [("podava", toJson "identifikovanaOsoba")] else []) ++ [
    ("radky", Json.mkObj (lines ++ ((badDebtLine rs).toList.map fun x => ("33", Json.mkObj [("opravaDane", toJson x)])) ++ (overdue.toList.map fun x => ("34", Json.mkObj [("opravaOdpoctu", toJson x)])) ++ reducedRows rs r cut ++ [("46", toJson r.full), ("62", toJson r.output), ("63", toJson r.deducted),
      ("64", toJson r.own), ("65", toJson r.excess)])), ("vystup", toJson r.output),
    ("odpocet", toJson r.deducted), ("vlastniDan", toJson r.own), ("nadmernyOdpocet", toJson r.excess),
    ("predOpravouChyb", toJson (before.output - before.deducted)),
    ("zmenaDodatecnym", toJson (r.output - r.deducted - (before.output - before.deducted))),
    ("lhuta", deadlineJson due ``deadline "§ 101 ZDPH, § 136 odst. 4 a § 135 odst. 3 DŘ"),
    ("odvedeno", money (movements.map (·.paid)).sum), ("vraceno", money (movements.map (·.refund)).sum)])

/-- § 102: souhrnne hlaseni za kazde obdobi roku, ve kterem byla sluzba, dodani zbozi nebo jejich oprava. Osoba, ktera se behem mesice
stane platcem, podava za mesic jedine hlaseni. -/
def reports (r : Regime) (who : Identity) (records : List Record) : List Json :=
  let rows := (records.filter fun x => (x.scope == .reported || x.scope == .shipped) && x.date.year.toInt == r.year).mergeSort
    fun a b => day a.date ≤ day b.date
  let goods := (rows.find? fun x => x.scope == .shipped && x.original.isNone).map (·.date)
  let distinct (known : List Period) (p : Period) := if known.any (·.start == p.start) then known else known ++ [p]
  let grouped := (rows.map fun x => Zbozi.reportPeriod r who.payer goods x.date).foldl distinct []
  grouped.map fun p =>
    let here := rows.filter (p.contains ·.date)
    let lines := (here.map fun (x : Record) => (x.partner, x.scope)).eraseDups.map fun (id, scope) =>
      let own := here.filter fun (x : Record) => x.partner == id && x.scope == scope
      let (count, value) := reportTotal own
      Json.mkObj [("dic", toJson id), ("kod", toJson (if scope == Scope.shipped then 0 else 3 : Nat)), ("pocet", toJson count), ("hodnota", toJson value),
        ("doklady", toJson (own.map recordJson))]
    Json.mkObj (periodFields p ++ [("podava", toJson (who.role p.finish)), ("radky", toJson lines),
      ("lhuta", deadlineJson (Zbozi.reportDeadline r goods p) ``Zbozi.reportDeadline "§ 102 ZDPH, § 136 odst. 4 DŘ")])

end CzTax.Vat
