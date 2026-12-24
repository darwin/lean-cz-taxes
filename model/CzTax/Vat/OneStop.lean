import CzTax.Vat.Returns

/-! Prodej spotrebitelum do jinych statu Evropske unie: soucet pro limit, priznani v rezimu jednoho spravniho mista za
ctvrtleti a prodeje, ktere do nej nepatri. Pravidla jsou v CzLaw. -/

namespace CzTax.Vat

open Lean (Json toJson)
open Std.Time CzLaw.Dph CzLaw.Dph.Tuzemsko CzLaw.DanovyRad.Deadlines

/-- Cast prodeje nebo jeho opravy, ze ktere se dan priznava ve state zakaznika. -/
structure Foreign where
  target : Destination
  currency : String
  /-- Den, podle ktereho castka patri do obdobi. U opravy den, kdy se o ni prodavajici dozvedel. -/
  date : PlainDate
  /-- Den puvodniho plneni, u opravy starsi nez `date`. -/
  supplied : PlainDate
  base : Rat
  tax : Rat

def foreignSales (bills : List Bill) (changes : List Adjustment) : List Foreign :=
  bills.flatMap fun b => (b.sale.abroad.bind fun x => x.destination.map fun d => (d, x.terms.currency.getD "CZK")).elim [] fun (target, currency) =>
    let own (date : PlainDate) (s : Share) : Foreign := { target, currency, date, supplied := s.date, base := s.base, tax := s.tax }
    (b.shares.map fun s => own s.date s) ++
      ((changes.filter (·.original == b.sale.id)).flatMap fun c => c.shares.map (own c.learned))

/-- Kurz Evropske centralni banky pro jedno ctvrtleti a menu. -/
structure EuroRate where
  period : Period
  currency : String
  perEuro : Rat

def euroRates (a : InputObj) : Except String (List EuroRate) := do
  let mut result : List EuroRate := []
  for x in ← a.entries "kurzyOss" ["obdobi", "mena", "kurz", "denKurzu"] do
    let period := JednoSpravniMisto.period (← requiredDate x "obdobi")
    let currency ← if given x "mena" then requiredText x "mena" else pure "CZK"
    if currency.length != 3 || !currency.toList.all Char.isUpper || currency == "EUR" then
      throw s!"{x.path}.mena: uveďte třípísmenný kód měny, kterou na eura přepočítáváte. Koruny pole vynechají"
    let perEuro ← exchangeRate x ""
    if !JednoSpravniMisto.validRate period (← requiredDate x "denKurzu") then
      throw s!"{x.path}.denKurzu: použijte kurz Evropské centrální banky z {period.finish}, a pokud ho nezveřejnila, z nejbližšího dalšího dne"
    if result.any fun r => r.period.start == period.start && r.currency == currency then
      throw s!"{x.path}: kurz pro toto čtvrtletí a měnu uveďte jen jednou"
    result := result ++ [(⟨period, currency, perEuro⟩ : EuroRate)]
  return result

/-- Den, jehoz obdobi urcuje kurz, spolu s menou prodeje. -/
private def rateKey (x : Foreign) : String × PlainDate := (x.currency, (JednoSpravniMisto.ratePeriod x.supplied).start)

private def lookup (rates : List EuroRate) (key : String × PlainDate) : Option Rat :=
  if key.1 == "EUR" then some 1 else (rates.find? fun r => (r.currency, r.period.start) == key).map (·.perEuro)

/-- Meny a zacatky ctvrtleti, ke kterym kurz chybi. -/
private def unpriced (rates : List EuroRate) (xs : List Foreign) : List (String × PlainDate) :=
  (xs.map rateKey).eraseDups.filter fun key => (lookup rates key).isNone

/-- § 110ze: soucet v eurech. Castky v jedne mene nejdriv secteme. Bez kurzu vysledek neni. -/
private def euro (rates : List EuroRate) (xs : List Foreign) (f : Foreign → Rat) : Option Rat := do
  let parts ← ((xs.map rateKey).eraseDups).mapM fun key => do
    return JednoSpravniMisto.inEuro (← lookup rates key) ((xs.filter (rateKey · == key)).map f).sum
  return parts.sum

private def optional (x : Option Rat) : Json := x.elim .null money

private def kind (d : Destination) : String := if d.goods then "zbozi" else "sluzba"

private def total (xs : List Foreign) (f : Foreign → Rat) : Rat := (xs.map f).sum

/-- Stat, druh a sazba tvori jeden radek priznani. -/
private def grouped (xs : List Foreign) : List (Destination × List Foreign) :=
  let before (a b : Destination) : Bool :=
    if a.state != b.state then a.state < b.state else if a.goods != b.goods then !a.goods else b.rate ≤ a.rate
  ((xs.map (·.target)).eraseDups.mergeSort before).map fun d => (d, xs.filter (·.target == d))

structure OneStop where
  /-- Prvni den registrace v rezimu Evropske unie. -/
  start : Option PlainDate
  rates : List EuroRate
  payments : List Transfer

/-- § 110l odst. 1 a § 110p: registrace doklada vstup, nebo ji urcime ze dne prihlasky a prvniho vybraneho plneni. -/
def oneStop (a : InputObj) (year : Int) (who : Identity) (sales : List Foreign) : Except String OneStop := do
  let given_ ← optionalDate a "ossOd"
  let applied ← optionalDate a "ossPrihlaska"
  if given_.isSome && applied.isSome then throw s!"{a.path}.ossPrihlaska: zadejte jen ossPrihlaska, nebo ossOd"
  let first := (sales.map (·.supplied)).foldl (fun acc d => firstDate acc (some d)) none
  let start := given_.orElse fun _ => applied.map (JednoSpravniMisto.registeredFrom · first)
  if let some d := start then
    if day d < day JednoSpravniMisto.since then throw s!"{a.path}.ossOd: režim OSS evidence počítá od {JednoSpravniMisto.since}"
    if who.payer.isNone && who.start.isNone then
      throw s!"{a.path}.identifikovanaOd: do OSS může vstoupit jen plátce nebo identifikovaná osoba (§ 110l). Doplňte den registrace"
  let rates ← euroRates a
  let payments ← transfers a "vyporadaniOss"
  for t in payments do
    unless start.any fun d => day d ≤ day (JednoSpravniMisto.period t.period).finish do
      throw s!"{t.path}.obdobi: k {t.period} žádné přiznání OSS nepatří"
  if start.isNone && !rates.isEmpty then throw s!"{a.path}.kurzyOss: kurzy patří jen k registraci v OSS, doplňte ossOd nebo ossPrihlaska"
  let late := sales.find? fun (x : Foreign) => start.any (fun d => day d ≤ day x.supplied) && x.date.year.toInt == year &&
    day (JednoSpravniMisto.correctionLimit (JednoSpravniMisto.period x.supplied)) < day x.date
  if let some x := late then
    throw s!"{a.path}.opravy: prodej z {x.supplied} už nejde v OSS opravit (§ 110zd odst. 3). Opravu vyřiďte přímo ve státě {x.target.state}"
  return { start, rates, payments }

/-- Prodeje, na ktere se vztahuje registrace. O opravach rozhoduje puvodni plneni. -/
def OneStop.covers (o : OneStop) (x : Foreign) : Bool := active o.start x.supplied

private def rowsJson (rates : List EuroRate) (xs : List Foreign) : List Json := (grouped xs).map fun (d, own) =>
  Json.mkObj [("stat", toJson d.state), ("druh", toJson (kind d)), ("sazba", money d.rate),
    ("zaklad", optional (euro rates own (·.base))), ("dan", optional (euro rates own (·.tax)))]

/-- § 110zc az 110zg: jedno ctvrtleti. Opravu prodeje z tehoz ctvrtleti odecteme primo z radku, starsi ma vlastni radek
s puvodnim obdobim. -/
private def returnOf (o : OneStop) (sales : List Foreign) (p : Period) : Json :=
  let here := sales.filter fun x => (JednoSpravniMisto.correctedIn x.date).start == p.start
  let origin (x : Foreign) := (JednoSpravniMisto.period x.supplied).start
  let current := here.filter (origin · == p.start)
  let earlier := here.filter (origin · != p.start)
  let states := ((here.map (·.target.state)).eraseDups.mergeSort (· ≤ ·)).map fun state =>
    -- Vyse dane se sklada ze stejnych zaokrouhlenych castek, jake uvadeji radky.
    let changed := earlier.filter (·.target.state == state)
    let parts := ((grouped current).filter (·.1.state == state)).map (·.2) ++
      ((changed.map origin).eraseDups.map fun start => changed.filter (origin · == start))
    (state, (parts.mapM (euro o.rates · (·.tax))).map (·.sum))
  let missing := unpriced o.rates here
  let balances := states.mapM (·.2)
  let due := optional (balances.map JednoSpravniMisto.payable)
  let back := optional (balances.map fun xs => JednoSpravniMisto.payable (xs.map (-·)))
  let corrections := ((earlier.map fun x => (origin x, x.target.state)).eraseDups.mergeSort
      fun a b => day a.1 < day b.1 || (a.1 == b.1 && a.2 ≤ b.2)).map fun (start, state) =>
    let own := earlier.filter fun x => origin x == start && x.target.state == state
    Json.mkObj [("obdobi", Json.mkObj (periodFields (JednoSpravniMisto.period start))), ("stat", toJson state), ("dan", optional (euro o.rates own (·.tax)))]
  let movements := o.payments.filter (p.contains ·.period)
  let last := JednoSpravniMisto.returnDeadline p
  Json.mkObj (periodFields p ++ [("mena", toJson "EUR"), ("radky", toJson (rowsJson o.rates current)), ("opravy", toJson corrections),
    ("staty", toJson (states.map fun (s, x) => Json.mkObj [("stat", toJson s), ("zustatek", optional x)])),
    ("kUhrade", due), ("kVraceni", back),
    ("chybiKurz", toJson (missing.map fun (currency, start) => Json.mkObj [("mena", toJson currency), ("obdobi", toJson (toString start))])),
    ("lhuta", deadlineJson ⟨last, last⟩ ``JednoSpravniMisto.returnDeadline "§ 110zc odst. 1 a 2 ZDPH"),
    ("odvedeno", money (movements.map (·.paid)).sum), ("vraceno", money (movements.map (·.refund)).sum)])

def OneStop.json (o : OneStop) (year : Int) (sales : List Foreign) : List (String × Json) :=
  o.start.elim [] fun start =>
    let quarters := ([1, 4, 7, 10].map fun m => JednoSpravniMisto.period (monthDay year m 1)).filter fun p => day start ≤ day p.finish
    [("oss", Json.mkObj [("od", toJson (toString start)), ("priznani", toJson (quarters.map (returnOf o (sales.filter o.covers))))])]

/-- Soucet pro limit po letech, den prekroceni a prodeje, ze kterych je treba dan priznat primo ve state zakaznika. -/
def abroadJson (year : Int) (l : Limit) (placed : List (Remote × Rat × Bool)) (o : OneStop) (sales : List Foreign) : List (String × Json) :=
  let years := (placed.map (·.1.date.year.toInt)).eraseDups.map fun (y : Int) =>
    let own := placed.filter (·.1.date.year.toInt == y)
    Json.mkObj [("rok", toJson y), ("hodnota", money (cents (own.map (·.2.1)).sum)),
      ("veStateZakaznikaOd", dateJson ((own.find? (·.2.2)).map (·.1.date)))]
  let outside := sales.filter fun x => !o.covers x && x.date.year.toInt == year
  let first := ((sales.filter (!o.covers ·)).map (·.supplied)).foldl (fun acc d => firstDate acc (some d)) none
  let direct := ((outside.map (·.currency)).eraseDups).flatMap fun currency =>
    (grouped (outside.filter (·.currency == currency))).map fun (d, own) =>
      Json.mkObj [("stat", toJson d.state), ("druh", toJson (kind d)), ("sazba", money d.rate), ("mena", toJson currency),
        ("zaklad", money (total own (·.base))), ("dan", money (total own (·.tax)))]
  if placed.isEmpty && sales.isEmpty then [] else [("prodejDoEu", Json.mkObj ([("limit", toJson JednoSpravniMisto.euroLimit), ("mena", toJson "EUR"),
    ("roky", toJson years), ("volbaOd", dateJson l.chosen), ("mimoOss", toJson direct)] ++
    if direct.isEmpty then [] else [("prihlaskaDo", dateJson (if o.start.isSome then none else first.map JednoSpravniMisto.applicationDeadline))]))]

end CzTax.Vat
