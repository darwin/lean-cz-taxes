import CzTax.Vat.Sales

namespace CzTax.Vat

open Lean (Json toJson)
open Std.Time CzLaw.Dph CzLaw.Dph.Tuzemsko CzLaw.Dph.MistoPlneni CzLaw.Dph.PrijateSluzby

/-- Zauctovany nakup, ze ktereho dan priznava prijemce. Sluzba z ciziny bez ceske dane nema radek priznani. -/
structure Assessed where
  scope : Option Scope
  events : List Event
  /-- Den uskutecneni, u zbozi z jineho clenskeho statu den, ke kteremu vznikla povinnost dan priznat. -/
  day : PlainDate
  /-- Dovoz. Zmenu jeho zakladu urcuje rozhodnuti celniho uradu. -/
  imported : Bool := false

/-- K cemu nakup slouzi a v jake casti. -/
structure Use where
  purpose : String
  /-- Spolecny nakup pro zdanitelna a osvobozena plneni, odpocet se krati podle § 76. -/
  reduced : Bool
  /-- Pomerny koeficient podle § 75 pri uplatneni odpoctu, u plneho odpoctu 100. -/
  estimate : Int
  /-- Pomerny koeficient podle skutecneho pouziti. -/
  actual : Option Int
  /-- Rok pouziti, u dlouhodobeho majetku rok porizeni. -/
  year : Option Int
  /-- Vyporadaci koeficient roku, ve kterem platce odpocet uplatnil. -/
  coefficient : Option Int

def Use.deductible (u : Use) : Bool := u.purpose == "plny" || u.reduced
/-- § 72: odpocet v castecne vysi. -/
def Use.partly (u : Use) : Bool := u.reduced || u.estimate != 100

/-- Koeficienty pro kraceni v jednom roce. -/
structure Reduction where
  /-- Zalohovy koeficient podle § 76 odst. 6. -/
  advance : Int
  /-- Vyporadaci koeficient podle § 76 odst. 7. -/
  final : Int
  /-- Citatel a zbytek jmenovatele. -/
  credit : Rat
  exempt : Rat

/-- K cemu majetek slouzi od daneho dne. -/
structure Usage where
  since : PlainDate
  deductible : Bool
  reduced : Bool
  share : Rat

def Usage.indicator (u : Usage) (coefficient : Int) : Rat :=
  Majetek.indicator u.deductible u.share (if u.reduced then coefficient else 100)

/-- Podklady pro upravu odpoctu v dalsich letech. -/
structure Asset where
  immovable : Bool
  /-- Rok, od ktereho bezi lhuta. -/
  acquired : Int
  /-- Rok puvodniho odpoctu, bez naroku rok porizeni. -/
  claimed : Int
  /-- Dan na vstupu. -/
  tax : Rat
  origin : Usage
  /-- Zmeny pouziti podle dne. -/
  changes : List Usage
  /-- Den prodeje nebo nedolozene ztraty a zda ma plneni narok na odpocet. -/
  ended : Option (PlainDate × Bool)
  /-- Vyznamna oprava nemovite veci se upravuje jen pri jejim prodeji. -/
  repair : Bool
  /-- Puvodni odpocet platce uplatnil cely. -/
  complete : Bool
  /-- Den, ktery lezi v poslednim priznani roku. -/
  settled : PlainDate
  /-- Pri zruseni registrace nahrazuje rocni upravu snizeni odpoctu za vsechny zbyvajici roky. -/
  closed : Bool

/-- Cast nakupu, ktera platci ke dni zruseni registrace zbyla. -/
structure Held where
  /-- Podil na odpoctu z celeho nakupu. -/
  share : Rat
  /-- Drobny majetek, ktery uz slouzi. Jinak jde o zasoby. -/
  small : Bool

/-- Vyrovnani odpoctu z casti nespotrebovaneho nakupu na radku 45. -/
structure Levelled where
  date : PlainDate
  base : Rat
  /-- Zmena odpoctu v plne vysi a zmena, ktera se jeste krati. -/
  full : Rat
  reduced : Rat
  /-- Proc vyrovnani nevzniklo. -/
  reason : Option String

/-- Oprava dane u dodavatele podle § 46 az 46d, jak se o ni dozvedel odberatel. -/
structure Notice where
  path : String
  /-- Den rozhodne skutecnosti a den, kdy se o ni odberatel dozvedel nebo dozvedet mel. -/
  fact : PlainDate
  known : PlainDate
  delivered : Option PlainDate
  /-- Dodavatel opravny doklad vystavit nemusel. -/
  bare : Bool
  number : Option String
  /-- Cast ceny vcetne dane, kterou dodavatel nedostane. Bez ni cely nezaplaceny zbytek. -/
  lost : Option Rat
  /-- Dodavatel pohledavku postoupil. -/
  assigned : Bool

structure Purchase where
  id : String
  date : PlainDate
  rate : Int
  amount : Amount
  entitlement : Rat
  used : Rat
  /-- Skutecne platby dodavateli v korunach. -/
  payments : List (PlainDate × Rat)
  capital : Bool
  entries : List Record
  details : Json
  assessed : Option Assessed := none
  /-- Dan z prijate sluzby bez odpoctu podle priznani, ve kterych ji prijemce odvadi. -/
  dues : List (Period × Rat) := []
  number : Option String := none
  /-- DIC dodavatele. -/
  partner : Option String := none
  paper : Paper := {}
  /-- Zaklad vybraneho zbozi pod hranici pro preneseni. -/
  under : Option Rat := none
  reduced : Bool := false
  /-- Odpocet je jen pomerna cast dane na dokladu. -/
  proportional : Bool := false
  /-- Letosni oprava dane podle § 75, jeste pred kracenim. -/
  revised : Rat := 0
  /-- Tataz oprava z nektereho z minulych let. -/
  revisedBefore : Rat := 0
  /-- Posledni rok, ve kterem platce odpocet uplatnil. -/
  claimed : Option Int := none
  /-- Koeficient minuleho roku, kdyz ho vstup uvadi. -/
  before : Option Int := none
  /-- Majetek porizeny letos s odpoctem z minulych let, § 76 odst. 10. -/
  aligns : Bool := false
  /-- Odpocet pred kracenim podle priznani, ve kterych prijemce dan odvadi. -/
  reducible : List (Period × Rat) := []
  /-- Rok registrace, za ktery platce odpocet uplatnil podle § 79. -/
  opened : Option Int := none
  /-- Dlouhodoby majetek nebo vyznamna oprava, u kterych se odpocet dal sleduje. -/
  asset : Option Asset := none
  levelled : List Levelled := []
  held : Option Held := none
  /-- Splatny dluh vcetne dane ke dni zruseni registrace, kdyz kvuli nemu dluznik odpocet snizuje. -/
  debt : Rat := 0
  /-- Den vzniku naroku na odpocet dane, kterou uctoval dodavatel. -/
  arisen : Option PlainDate := none
  /-- Konec lhuty pro odpocet dane, kterou uctoval dodavatel. -/
  claimable : Option PlainDate := none
  /-- Cela dan na vstupu, ke ktere patri zaklad dokladu. -/
  inputTax : Rat := 0
  /-- Cena vcetne dane podle splatnosti. -/
  parts : List Pohledavky.Part := []
  notices : List Notice := []

/-- Koeficient, kterym platce nakup kratil naposledy pred letosnim dorovnanim. Loni pouzity vyporadaci koeficient je letos
zalohovy, starsi musi uvest vstup.
-- MODEL: [vat.partial-cost] neodectenou cast dane povazujeme za naklad, vydaj nebo soucast porizovaci ceny a pocitame ji
-- z vyporadaciho koeficientu uz k datu nakupu. Rocni oprava a dorovnani patri do roku, za ktery je platce uvede. -/
def Purchase.coefficient (p : Purchase) (year : Int) (k : Reduction) : Int :=
  if !p.reduced then 100 else if p.claimed.any (· < year) then p.before.getD k.advance else k.final

/-- Nakup krateny uz v minulem roce, u ktereho vstup koeficient neuvadi. -/
def Purchase.needsAdvance (p : Purchase) (year : Int) : Bool := p.reduced && p.claimed.any (· < year) && p.before.isNone

/-- § 76 odst. 10: dorovnani odpoctu z minulych let. -/
def Purchase.alignment (p : Purchase) (final : Int) : Rat :=
  if p.aligns then Kraceni.alignment p.used (p.before.getD 100) final else 0

/-- O kolik vyrovnani za zvoleny rok zmeni odpocet po kraceni. -/
def Purchase.levelling (p : Purchase) (year : Int) (k : Reduction) : Rat :=
  ((p.levelled.filter (·.date.year.toInt == year)).map fun x => cents (x.full + x.reduced * k.final / 100)).sum

/-- Uprava odpoctu na radku 60. -/
structure Adjusted where
  id : String
  date : PlainDate
  tax : Rat
  details : Json

/-- § 78 az § 78e: uprava za zvoleny rok. V roce prodeje nebo ztraty nahrazuje jednorazova uprava rocni. -/
def Purchase.adjusted (p : Purchase) (year : Int) (k : Reduction) : Option Adjusted := do
  let x ← p.asset
  -- Dorovnani v roce porizeni uz pouzilo letosni koeficient.
  let first := x.origin.indicator (if p.aligns then k.final else p.coefficient year k)
  let left := Majetek.remaining x.immovable x.acquired year
  let result (date : PlainDate) (exact : Rat) (rest : List (String × Json)) : Adjusted :=
    let tax := cents exact
    { id := p.id, date, tax, details := Json.mkObj ([("datum", toJson (toString date)), ("castka", money tax),
        ("puvodniUkazatel", exactNumber first), ("zbyvaLet", toJson left), ("lhutaLet", toJson (Majetek.span x.immovable))] ++ rest) }
  let ending := x.ended.filter (·.1.year.toInt ≤ year)
  if let some (date, credit) := ending then
    guard (date.year.toInt == year && x.claimed ≤ year)
    let current : Rat := if credit then 100 else 0
    return result date (Majetek.single x.tax x.immovable first current x.acquired year)
      [("jednorazova", toJson true), ("ukazatel", exactNumber current)]
  guard (!x.repair && !x.closed && Majetek.adjustable x.immovable x.acquired x.claimed year)
  let use (m : Nat) : Usage := (x.changes.filter fun u =>
    u.since.year.toInt < year || (u.since.year.toInt == year && u.since.month.val.toNat ≤ m)).getLast?.getD x.origin
  let months := (List.range 12).map fun m => (use (m + 1)).indicator k.final
  let parts := months.eraseDups.map fun value => (((months.filter (· == value)).length : Int), value)
  return result x.settled (Majetek.annual x.tax x.immovable first parts) [("jednorazova", toJson false),
    ("pouziti", toJson (parts.map fun (n, value) => Json.mkObj [("mesicu", toJson n), ("ukazatel", exactNumber value)]))]

/-- Snizeni odpoctu pri zruseni registrace na radku 45. -/
structure Closing where
  id : String
  /-- Snizeni z majetku a z neuhrazeneho nakupu, obe kladne. -/
  tax : Rat
  debt : Rat
  details : Json

/-- § 79a a § 79e: o kolik se odpocet z nakupu snizi. U dlouhodobeho majetku vychazi z dane na vstupu a puvodniho ukazatele
stejne jako pri prodeji. `missing` je odpocet, ktery uz snizil dluh po lhute podle § 74b, a `overdue` splatny dluh, u ktereho
lhuta jeste bezi. -/
def Purchase.closing (p : Purchase) (r : Regime) (k : Reduction) (missing overdue : Rat) : Option Closing := do
  let ended ← r.ended
  let coefficient := if p.aligns then k.final else p.coefficient r.year k
  let whole := cents ((p.used + p.revisedBefore + if p.opened.isSome then 0 else p.revised) * coefficient / 100)
  let claimed := whole - missing
  let kept := if whole == 0 then 1 else claimed / whole
  let owed := p.debt + overdue
  let asset := p.asset.filter fun x => x.ended.isNone && !x.repair && x.origin.deductible
  guard (p.held.isSome || owed > 0 || asset.isSome)
  let (kind, base, holding) : String × Rat × Option Majetek.Holding := match p.held, asset with
    | some h, _ => (if h.small then "vUzivani" else "zasoby", cents (claimed * h.share), some (if h.small then .small p.date else .stock))
    | none, some x => ("majetek", cents (x.tax * x.origin.indicator coefficient / 100 * kept), some (.capital x.immovable x.acquired))
    | none, none => ("dluh", claimed, none)
  let tax := if r.succeeded then 0 else cents ((holding.map (Majetek.closing base ended)).getD 0)
  let debt := if owed > 0 then cents (Majetek.unpaid owed p.rate (max 0 (claimed - tax))) else 0
  let years := (asset.toList.filter fun _ => p.held.isNone).flatMap fun x =>
    [("zbyvaLet", toJson (Majetek.remaining x.immovable x.acquired r.year)), ("lhutaLet", toJson (Majetek.span x.immovable))]
  let months := (p.held.toList.filter (·.small)).map fun _ => ("mesicu", toJson (Majetek.idleMonths p.date ended))
  return { id := p.id, tax, debt, details := Json.mkObj ([("datum", toJson (toString ended)), ("druh", toJson kind),
    ("odpocet", money base), ("snizeni", money tax), ("zDluhu", money debt)] ++ years ++ months) }

def Closing.records (c : Closing) (ended : PlainDate) (rate : Int) : List Record :=
  [(c.tax, "zruseni"), (c.debt, "zruseniDluh")].filterMap fun (tax, source) =>
    if tax == 0 then none else some { date := ended, rate, amount := ⟨0, -tax⟩, source, id := c.id, input := true, scope := .revision }

def Purchase.deduction (p : Purchase) (year : Int) (k : Reduction) : Rat :=
  cents (p.entitlement * p.coefficient year k / 100)

/-- O kolik letosni rocni oprava zvysi odpocet z tohoto nakupu. -/
def Purchase.correction (p : Purchase) (k : Reduction) : Rat :=
  cents ((if p.reduced then p.revised * k.final / 100 else p.revised) + p.alignment k.final)

def Purchase.cost (p : Purchase) (year : Int) (k : Reduction) : Rat := p.amount.gross - p.deduction year k

/-- Naklad ke dni nakupu.
-- MODEL: [vat.registration-cost] odpocet pri registraci snizi naklady, vydaje nebo porizovaci cenu az v roce registrace. -/
def Purchase.charged (p : Purchase) (year : Int) (k : Reduction) : Rat :=
  if p.opened == some year then p.amount.gross else p.cost year k

def useKeys := ["pomer", "skutecnyPomer", "rokPouziti", "koeficientUplatneni"]

/-- Vybrany osobni automobil s limitem odpoctu. -/
def carKeys := ["vybranyAutomobil", "drivejsiDanAutomobilu"]

/-- Zivot dlouhodobeho majetku a vyznamne opravy po nakupu. -/
def assetKeys := ["nemovitost", "uvedenoDoUzivani", "vyuziti", "vyrazeno", "duvodVyrazeni", "hodnotaOpravy"]

/-- Nakup pred registraci. -/
def openingKeys := ["zbyvaKRegistraci"]

/-- Stav nakupu ke dni zruseni registrace. -/
def closingKeys := ["zbyvaKeZruseni", "vUzivani", "dluhKeZruseni"]

/-- Splatnost ceny, od ktere bezi lhuta pro snizeni odpoctu. -/
def dueKeys := ["splatnost", "splatky"]

/-- Oprava dane z nezaplaceneho prodeje u dodavatele. -/
def noticeKeys := ["datum", "zjisteno", "doruceno", "bezDokladu", "cisloDokladu", "neobdrzeno", "postoupeno"]

def purchaseKeys := ["id", "datum", "vystaveno", "doruceno", "zaklad", "dan", "sazba", "ucel",
  "uplatneni", "zaplaceno", "majetek", "puvodneCtvrtletne", "dodavatel", "urcite", "platby", "dic", "cisloDokladu", "dodavatelPlatce", "nedobytnost"] ++ useKeys ++ carKeys ++ assetKeys ++ openingKeys ++ closingKeys ++ dueKeys ++ crossKeys ++ reverseKeys ++ arrivalKeys

/-- Nakup, u ktereho dan nepriznava dodavatel, pred tim, nez vime, kdo ji priznava za prijemce. -/
structure Incoming where
  /-- Skupina radku priznani. Sluzba s mistem plneni v cizine a osvobozena sluzba ceskou dan nemaji. -/
  scope : Option Scope
  /-- Misto plneni sluzby od osoby neusazene v tuzemsku. Tuzemske preneseni ho nema. -/
  place : Option Territory
  /-- Dodavatel nema DIC v jinem clenskem state. -/
  unidentified : Bool
  terms : Terms
  /-- DIC dodavatele. -/
  partner : Option String
  reverse : Option Reverse := none
  goods : Option Arrival := none

def Incoming.taxed (x : Incoming) : Bool := x.scope.isSome

/-- § 6h: sluzba zdarma neni zdanitelnym plnenim, a identifikovanou osobu proto nezalozi. Preneseni se tyka jen platcu. -/
def Incoming.status (x : Incoming) : Option PlainDate :=
  if let some goods := x.goods then goods.status
  else if x.place.isSome && x.taxed && x.terms.service.value != 0 then some (statusDay x.terms.service) else none

/-- Kdo dan z nakupu uctuje nebo priznava. -/
inductive Source where
  /-- Dodavatel. Podklady pro preneseni ma jen nakup, u ktereho se o nem rozhodovalo. -/
  | supplier (reverse : Option Reverse)
  | recipient (x : Incoming)

def purchaseOffered (a : InputObj) : Except String (Option Offered) := do
  if (← supplier a) != .domestic then
    forbid a ("dodavatelPlatce" :: reverseKeys) "přenesení daňové povinnosti se týká jen tuzemského dodavatele"
    return none
  let some r ← reverse a "dodavatelPlatce" | return none
  let key := paperKey true (← czechVatId a) (← documentNumber a) (← requiredText a "id")
  return some ⟨key, r, ← requiredMoney a "zaklad"⟩

/-- Platby za tuzemsky doklad: cela cena v jediny den, nebo seznam uhrad. -/
private def payments (a : InputObj) (total : Rat) : Except String (List (PlainDate × Rat)) := do
  if let some date := ← optionalDate a "zaplaceno" then
    if given a "platby" then throw s!"{a.path}.platby: zadejte jen zaplaceno, nebo seznam plateb"
    return [(date, total)]
  let rows ← (← a.entries "platby" ["datum", "castka"]).mapM fun x => do
    let value ← requiredMoney x "castka"
    if value == 0 then throw s!"{x.path}.castka: uveďte kladnou částku"
    return (← requiredDate x "datum", value)
  if (rows.map (·.2)).sum > total then
    throw s!"{a.path}.platby: platby převyšují cenu. Uveďte původně sjednanou cenu a její snížení zapište do oprav"
  return rows

/-- Casti ceny podle splatnosti od nejstarsi. -/
private def dueParts (a : InputObj) (total : Rat) : Except String (List Pohledavky.Part) := do
  if given a "splatnost" then
    if given a "splatky" then throw s!"{a.path}.splatky: zadejte jen splatnost, nebo seznam splátek"
    return [⟨← requiredDate a "splatnost", 0, total⟩]
  let rows ← (← a.entries "splatky" ["datum", "castka"]).mapM fun x => do
    let value ← requiredMoney x "castka"
    if value == 0 then throw s!"{x.path}.castka: uveďte kladnou částku"
    return (← requiredDate x "datum", value)
  if rows.isEmpty then return []
  if (rows.map (·.2)).sum != total then throw s!"{a.path}.splatky: součet splátek se liší od ceny včetně daně"
  return ((rows.mergeSort fun x y => day x.1 ≤ day y.1).foldl (init := (([] : List Pohledavky.Part), (0 : Rat)))
    fun (done, before) (due, amount) => (done ++ [⟨due, before, amount⟩], before + amount)).1

/-- § 92a odst. 1: v preneseni vznika dan prijemci jen ke dni uskutecneni. -/
private def assumed (a : InputObj) (date : PlainDate) (r : Reverse) : Except String Incoming := do
  if (← centAmount a "dan") != 0 then
    throw s!"{a.path}.dan: daň přiznává odběratel a dodavatel ji účtovat neměl. Vyžádejte si opravený doklad"
  let value ← requiredMoney a "zaklad"
  let service : Service := { date, value, rate := ← rate date a, number := ← documentNumber a }
  let paid ← payments a value
  return { scope := some .assumed, place := none, unidentified := false, partner := ← czechVatId a, reverse := some r
           terms := ⟨service, paid, (paid.map (·.2)).sum, none, none, []⟩ }

/-- `offered` jsou podklady vsech nakupu, protoze o hranici rozhoduje cely doklad. `acquired` je den, od ktereho neplatci
podleha dani zbozi porizene z jineho clenskeho statu, `identified` den, od ktereho je identifikovanou osobou. -/
def incoming (payer ended acquired identified : Option PlainDate) (offered : List Offered) (a : InputObj) : Except String Source := do
  let origin ← supplier a
  if origin == .domestic then
    forbid a ("urcite" :: crossKeys ++ arrivalKeys) "pole patří jen k dodavateli neusazenému v tuzemsku"
    let some own ← purchaseOffered a | return .supplier none
    let date ← requiredDate a "datum"
    let r := own.reverse.settle (active (standing payer ended date) date) offered own.key
    if r.applies date then return .recipient (← assumed a date r)
    return .supplier (some r)
  let what ← subject a
  if what.toward .domestic != what then
    throw s!"{a.path}.plneni: výjimka platí jen pro službu spotřebiteli, u nákupu zadejte sluzbaPodleOdberatele"
  if let .goods := what then
    if origin != .registered then forbid a ["dic"] "pole patří jen k dodavateli registrovanému v tuzemsku nebo v jiném státě EU"
    let partner ← if given a "dic" then some <$> vatId a (goods := true) else pure none
    let x ← arrival (standing payer ended (← requiredDate a "datum")) identified acquired origin a
    return .recipient { scope := x.scope, place := some x.place, unidentified := origin != .registered, terms := x.terms, partner, goods := some x }
  forbid a arrivalKeys "pole patří jen ke zboží, doplňte plneni = zbozi"
  -- Prijemcem je tuzemska osoba, obecne pravidlo proto vede do tuzemska.
  let site ← territory a what .domestic
  let (rule, exempt) := match what with
    | .service r => (r, false)
    | _ => (Rule.recipient, true)
  if origin != .registered then forbid a ["dic"] "pole patří jen k dodavateli registrovanému v tuzemsku nebo v jiném státě EU"
  let partner ← if given a "dic" then some <$> vatId a else pure none
  let taxed := site == .domestic && !exempt
  if (← centAmount a "dan") != 0 then
    throw (s!"{a.path}.dan: " ++ (if taxed then "daň z této služby přiznává příjemce. Pokud ji účtoval dodavatel, vyžádejte si opravený doklad"
      else "cizí daň zahrňte do základu, česká daň z tohoto nákupu není"))
  let supply := completionDay (rule == .recipient) (← requiredDate a "datum") (← optionalDate a "vystaveno")
  let paid ← optionalDate a "zaplaceno"
  if paid.isSome && given a "platby" then throw s!"{a.path}.platby: zadejte jen zaplaceno, nebo seznam plateb"
  let certain ← if taxed && paid.any (day · < day supply) then requiredFlag a "urcite" else flag a "urcite"
  let value ← requiredMoney a "zaklad"
  let terms ← terms a supply value taxed taxed (taxed && rule == .recipient) (paid.map (·, certain))
  return .recipient { scope := if taxed then some (scope origin rule) else none, place := some site
                      unidentified := origin != .registered, terms, partner }

structure Claim where
  path : String
  /-- Zadany den uvnitr obdobi. -/
  day : PlainDate
  period : Period
  submitted : Option PlainDate
  value : Rat

/-- Delka zdanovaciho obdobi. V jinych letech ji doklada vstup. -/
def periodLength (r : Regime) (original : Bool) (d : PlainDate) : Bool :=
  if d.year.toInt == r.year then quarterlyAt r d else original

/-- Uplatneni odpoctu v poradi zapisu. Lhutu a vysi naroku overi vlastni pravidlo nakupu. -/
def claimRows (r : Regime) (a : InputObj) (d : PlainDate) (original : Bool) : Except String (List Claim) := do
  let mut result : List Claim := []
  for c in ← a.entries "uplatneni" ["obdobi", "castka", "podano", "ctvrtletne"] do
    let whenApplied ← requiredDate c "obdobi"
    if whenApplied.year.toInt == d.year.toInt && d.year.toInt < 2025 && d.year.toInt != r.year &&
        given c "ctvrtletne" && (← flag c "ctvrtletne") != original then
      throw s!"{c.path}: čtvrtletí neodpovídá původnímu režimu"
    let freq ← if whenApplied.year.toInt == r.year then pure (periodLength r original whenApplied)
      else requiredFlag c "ctvrtletne"
    if given c "ctvrtletne" && (← flag c "ctvrtletne") != freq then
      throw s!"{c.path}: nesouhlasí délka zdaňovacího období"
    let p := containing whenApplied freq
    if whenApplied.year.toInt < d.year.toInt || whenApplied.year.toInt > r.year then
      throw s!"{c.path}: čerpání musí patřit do historie nebo zvoleného roku"
    if let some last := r.ended then
      if day last < day p.start then throw s!"{c.path}: odpočet uplatněte nejpozději v přiznání, do kterého patří {last}"
    if result.any (·.period.start == p.start) then throw s!"{c.path}: dvojí uplatnění v témže období"
    result := result ++ [⟨c.path, whenApplied, p, ← optionalDate c "podano", ← requiredMoney c "castka"⟩]
  return result

/-- Den, ke kteremu odpocet zapiseme. V poslednim obdobi registrace jeste musi jit o platce. -/
private def booked (r : Regime) (c : Claim) : PlainDate :=
  (r.ended.filter fun last => day last < day c.period.finish).getD c.period.finish

private def overclaimed (c : Claim) : String := s!"{c.path}: odpočet převyšuje zbývající nárok nebo je nulový"

/-- Zaklad pripadajici na dalsi cast odpoctu. Rozdil zaokrouhlenych souctu zabrani ztrate halere. -/
private def share (whole : Amount) (used part : Rat) : Amount :=
  let upTo (x : Rat) := cents (whole.base * x / whole.tax)
  ⟨upTo (used + part) - upTo used, part⟩

private def useOf (a : InputObj) (capital : Bool) : Except String Use := do
  let purpose ← code a "ucel" ["plny", "kraceny", "bezNaroku", "reprezentace", "smiseny"]
  if purpose == "smiseny" then
    throw (s!"{a.path}.ucel: smíšené použití zapište podle důvodu. Společný nákup pro zdanitelná i osvobozená plnění má " ++
      "ucel kraceny, soukromou nebo jinou neekonomickou část vyjádří pole pomer")
  let reduced := purpose == "kraceny"
  if purpose != "plny" && !reduced then forbid a useKeys "pole patří jen k nákupu s nárokem na odpočet"
  if !reduced then forbid a ["koeficientUplatneni"] "pole patří jen k účelu kraceny"
  if !capital && !given a "vyuziti" then
    forbid a ["koeficientUplatneni"] "pole patří jen k dlouhodobému majetku, doplňte majetek = ano"
  if given a "rokPouziti" && !given a "skutecnyPomer" && !given a "koeficientUplatneni" then
    throw s!"{a.path}.rokPouziti: pole doplňuje skutecnyPomer nebo koeficientUplatneni, samo nic nemění"
  if capital && given a "koeficientUplatneni" && !given a "rokPouziti" then
    throw s!"{a.path}.rokPouziti: chybí rok, ve kterém jste majetek pořídili"
  let read (k : String) := if given a k then some <$> wholePercent a k else pure none
  let estimate := (← read "pomer").getD 100
  if estimate == 0 then throw s!"{a.path}.pomer: nákup bez použití pro podnikání zapište s účelem bezNaroku"
  let year ← if given a "rokPouziti" then some <$> requiredAmount a "rokPouziti" else pure none
  if year.any fun y => y < 2020 || y > 2027 then throw s!"{a.path}.rokPouziti: očekávám rok 2020 až 2027"
  return { purpose, reduced, estimate, actual := ← read "skutecnyPomer", year
           coefficient := (← read "koeficientUplatneni").map Kraceni.lifted }

/-- § 73 odst. 4: castecny odpocet nelze prenest do dalsiho roku.
-- MODEL: [vat.partial-deadline] vyjimku pro kraceny odpocet s vyporadacim koeficientem od 95 % evidence neposuzuje.
-- Takovy odpocet se nekrati a lze ho zapsat s ucelem plny. -/
private def claimYear (use : Use) (c : Claim) (earliest : PlainDate) : Except String Unit := do
  if use.partly && !Kraceni.sameYear earliest c.period then
    throw s!"{c.path}: částečný odpočet lze uplatnit nejpozději za poslední období roku {earliest.year.toInt} (§ 73 odst. 4)"

/-- § 75 odst. 5 az 9: rozdil proti odhadu za cast zakladu a dane, ze ktere platce odpocet uplatnil. -/
private def revision (r : Regime) (a : InputObj) (use : Use) (capital : Bool) (claims : List Claim) (complete : Bool)
    (wholes : List Amount) : Except String (Option Amount) := do
  let some last := (claims.map (·.period.finish.year.toInt)).max? | return none
  let year := use.year.getD last
  if year < last then throw s!"{a.path}.rokPouziti: rok nesmí předcházet uplatnění odpočtu"
  if use.reduced && capital && year == r.year && last < year && use.coefficient.isNone then
    throw (s!"{a.path}.koeficientUplatneni: chybí vypořádací koeficient roku {last}, kterým jste odpočet krátili. " ++
      "Uplatnili-li jste ho celý, zadejte 100")
  if use.coefficient.isSome && last ≥ year && r.year ≤ last then
    throw s!"{a.path}.koeficientUplatneni: pole patří jen k odpočtu uplatněnému v některém z minulých let"
  let some actual := use.actual | return none
  if year != r.year || !Kraceni.revises capital year use.estimate actual then return none
  if !complete then
    throw s!"{a.path}.uplatneni: opravu podle skutečného použití spočítáme až z celého uplatněného odpočtu"
  let part (share : Int) := sum (wholes.map (Kraceni.proportional · share))
  return some ((part actual).minus (part use.estimate))

private def revisionRecord (r : Regime) (id : String) (rate : Int) (use : Use) (amount : Amount) : Record :=
  { date := Kraceni.settlementDay r.year r.ended, rate, amount, id, source := "opravaPomeru", input := true, scope := .revision
    reduced := use.reduced }

private def readyDay (a : InputObj) (d : PlainDate) : Except String (Option PlainDate) := do
  let ready ← optionalDate a "uvedenoDoUzivani"
  if ready.any (day · < day d) then throw s!"{a.path}.uvedenoDoUzivani: den předchází nákupu"
  return ready

/-- § 79: co z nakupu zbylo v obchodnim majetku ke dni registrace a jaky z toho ma platce odpocet. -/
structure Opening where
  start : PlainDate
  left : Rat
  tax : Rat
  /-- Cela dan ze zbyvajici casti nakupu. -/
  whole : Rat
  /-- Zbyvajici a cela lhuta dlouhodobeho majetku v letech. -/
  years : Option (Int × Int)
  /-- Proc odpocet nevznikl. -/
  reason : Option String

private def openingOf (r : Regime) (start : Option PlainDate) (a : InputObj) (d : PlainDate) (doc used : Option PlainDate)
    (use : Use) (capital : Bool) (base tax : Rat) : Except String (Option Opening) := do
  if !given a "zbyvaKRegistraci" then return none
  if !capital then forbid a ["vyuziti"] "vyrovnání u zboží s odpočtem při registraci nepočítáme"
  forbid a ("uplatneni" :: useKeys.filter (· != "pomer"))
    "odpočet při registraci patří celý do prvního přiznání, pole vynechte. Podíl použití pro podnikání vyjádří pomer"
  let left ← requiredMoney a "zbyvaKRegistraci"
  if left > base then throw s!"{a.path}.zbyvaKRegistraci: zbytek převyšuje základ dokladu"
  let immovable ← flag a "nemovitost"
  let some start := start | return none
  if day start ≤ day d then
    throw s!"{a.path}.zbyvaKRegistraci: nákup následuje po registraci {start}, odpočet zapište do uplatneni"
  let year := start.year.toInt
  if r.year < year then return none
  let asset := if capital then some (immovable, (used.getD d).year.toInt) else none
  let filed := containing start (year == r.year && quarterlyAt r start)
  let reason :=
    if !Majetek.eligible start d used then some ("Nákup je starší než " ++
      if !capital then "12 měsíců" else if !Majetek.within Majetek.constructionMonths start d then "60 měsíců"
      else "12 měsíců a majetek nezačal sloužit v posledních 12 měsících před registrací")
    else if tax == 0 then some "Z nákupu není nárok na odpočet"
    else if !doc.any (day · ≤ day filed.finish) then some s!"Doklad nebyl doručen do {filed.finish}, tedy do konce prvního přiznání"
    else none
  let share := if base == 0 then tax else tax * left / base
  return some { start, left, reason, whole := share, years := (asset.filter fun _ => reason.isNone).map fun (real, acquired) => (Majetek.remaining real acquired year, Majetek.span real)
                tax := if reason.isSome then 0 else cents (Majetek.opening (share * use.estimate / 100) asset year) }

/-- Zmeny pouziti po nakupu. U majetku maji podil, u zbozi zaklad casti, ktere se tykaji. -/
private def usages (a : InputObj) (d : PlainDate) (capital : Bool) : Except String (List (Usage × Option Rat)) := do
  let rows ← (← a.entries "vyuziti" ["od", "ucel", "pomer", "zaklad"]).mapM fun x => do
    let since ← requiredDate x "od"
    if day since < day d || (capital && day since == day d) then throw s!"{x.path}.od: změna použití musí následovat po nákupu"
    let purpose ← code x "ucel" ["plny", "kraceny", "bezNaroku"]
    if purpose == "bezNaroku" then forbid x ["pomer"] "pole patří jen k použití s nárokem na odpočet"
    if capital then forbid x ["zaklad"] "majetek mění použití jako celek, jeho podíl vyjádří pomer"
    else forbid x ["pomer"] "pole patří jen k dlouhodobému majetku. U zboží uveďte zaklad části, které se změna týká"
    let share : Int ← if given x "pomer" then wholePercent x "pomer" else pure 100
    let part ← if given x "zaklad" then some <$> requiredMoney x "zaklad" else pure none
    return (({ since, deductible := purpose != "bezNaroku", reduced := purpose == "kraceny", share } : Usage), part)
  for ((x, _), (y, _)) in rows.zip (rows.drop 1) do
    if day y.since < day x.since || (capital && day y.since == day x.since) then
      throw (s!"{a.path}.vyuziti: změny seřaďte podle dne" ++ if capital then " a každý den uveďte jen jednou" else "")
  return rows

/-- Podil, ze ktereho platce puvodni odpocet nakonec ma. -/
private def Use.settled (use : Use) (capital : Bool) (acquired : Int) : Int := match use.actual with
  | some actual => if Kraceni.revises capital acquired use.estimate actual then actual else use.estimate
  | none => use.estimate

/-- § 75 odst. 5 az 9: oprava podilu, kterou platce uvedl uz v nekterem z minulych let. -/
private def Use.revisedBefore (use : Use) (r : Regime) (capital : Bool) (claims : List Claim) (complete : Bool)
    (wholes : List Amount) : Rat :=
  match (claims.map (·.period.finish.year.toInt)).max?.map use.year.getD with
  | some year =>
    let part (share : Int) := (wholes.map fun x => (Kraceni.proportional x share).tax).sum
    if complete && year < r.year then part (use.settled capital year) - part use.estimate else 0
  | none => 0

/-- § 77: vyrovnani u zbozi, zasob a drobnych veci. `whole` je zaklad a dan na vstupu, `limit` konec lhuty pro odpocet.
-- MODEL: [vat.levelling-reduced] odpocet kraceny v nekterem z minulych let vracime v uz zkracene vysi. -/
private def levelledOf (r : Regime) (a : InputObj) (d : PlainDate) (use : Use) (whole : Amount) (limit : PlainDate)
    (claimed : Option Int) (complete : Bool) : Except String (List Levelled) := do
  if !given a "vyuziti" then return []
  let building ← flag a "nemovitost"
  let rows ← usages a d false
  if !use.deductible || !complete || claimed.isNone then
    throw s!"{a.path}.vyuziti: vyrovnání spočítáme až z celého uplatněného odpočtu"
  let last := claimed.getD r.year
  let parts := rows.map fun (_, part) => part.getD whole.base
  if parts.any (· ≤ 0) || whole.base < parts.sum then
    throw s!"{a.path}.vyuziti: součet základů částí převyšuje základ dokladu nebo je některý nulový"
  (rows.zip parts).mapM fun ((u, _), base) => do
    if u.reduced == use.reduced && u.deductible then
      throw s!"{a.path}.vyuziti: účel od {u.since} je stejný jako při nákupu, řádek vynechte"
    if r.ended.any (day · < day u.since) then throw s!"{a.path}.vyuziti: změnu po zrušení registrace nezapisujte"
    if u.since.year.toInt < last then throw s!"{a.path}.vyuziti: odpočet uplatněný až po změně použití zapište rovnou podle skutečného účelu"
    if !Majetek.levelled limit u.since building then
      return { date := u.since, base, full := 0, reduced := 0, reason := some s!"Lhůta pro vyrovnání skončila {limit}" }
    let tax := cents ((Kraceni.proportional whole (use.settled false last)).tax * base / whole.base)
    -- V roce uplatneni se kraceny odpocet teprve vyporada, pozdeji uz ma konecnou vysi.
    let open? := use.reduced && u.since.year.toInt == last
    let some coefficient := if use.reduced && !open? then use.coefficient else some 100
      | throw s!"{a.path}.koeficientUplatneni: zadejte vypořádací koeficient roku {last}, kterým jste odpočet krátili"
    let original := if use.reduced && !open? then tax * coefficient / 100 else tax
    let toFull := if u.deductible && !u.reduced then tax else 0
    let toReduced := if u.reduced then tax else 0
    return { date := u.since, base, reason := none
             full := cents (Majetek.levelling (if open? then 0 else original) toFull)
             reduced := cents (Majetek.levelling (if open? then original else 0) toReduced) }

private def Levelled.records (x : Levelled) (id : String) (rate : Int) : List Record :=
  [(x.full, false), (x.reduced, true)].filterMap fun (tax, reduced) =>
    if tax == 0 then none else some { date := x.date, rate, amount := ⟨0, tax⟩, source := "vyrovnani", id, input := true
                                      scope := .revision, reduced }

private def levelledJson (xs : List Levelled) : List (String × Json) :=
  if xs.isEmpty then [] else [("vyrovnani", toJson (xs.map fun x => Json.mkObj [("datum", toJson (toString x.date)),
    ("zaklad", money x.base), ("castka", money x.full), ("kraceny", money x.reduced), ("duvod", toJson x.reason)]))]

/-- § 79a a § 79e: co platci z nakupu zbylo a kolik z nej dluzi. `basis` je zaklad, ze ktereho odpocet pochazi, a `moved` zaklad
casti, u kterych uz se odpocet vyrovnal.
-- MODEL: [vat.closing-small] hranici 2 100 Kc porovnavame s odpoctem z casti dokladu, ktera platci zbyla. -/
private def heldOf (r : Regime) (a : InputObj) (d : PlainDate) (capital : Bool) (basis moved gross : Rat) (rate : Int) (charged : Bool)
    : Except String (Option Held × Rat) := do
  let some ended := r.ended | do forbid a closingKeys "pole patří jen ke zrušení registrace, doplňte platceDo"; return (none, 0)
  if day ended < day d then
    forbid a closingKeys s!"nákup následuje po zrušení registrace {ended}"
    return (none, 0)
  if capital then forbid a ["zbyvaKeZruseni", "vUzivani"] "u dlouhodobého majetku spočítáme zbývající roky sami. Vyřazený majetek má mít vyrazeno"
  if !given a "zbyvaKeZruseni" then forbid a ["vUzivani"] "pole doplňuje zbyvaKeZruseni"
  let held : Option Held ← if !given a "zbyvaKeZruseni" then pure none else do
    let left ← requiredMoney a "zbyvaKeZruseni"
    if left ≤ 0 || basis - moved < left then
      throw s!"{a.path}.zbyvaKeZruseni: zbytek je nulový nebo převyšuje základ, ze kterého odpočet pochází"
    pure (some { share := left / basis, small := ← flag a "vUzivani" })
  if dueKeys.any (given a) then forbid a ["dluhKeZruseni"] "dluh spočítáme ze splatnosti a plateb, pole vynechte"
  if !given a "dluhKeZruseni" then return (held, 0)
  if !charged then throw s!"{a.path}.dluhKeZruseni: neuhrazený nákup počítáme jen tam, kde daň účtoval dodavatel"
  if r.year < 2022 then throw s!"{a.path}.dluhKeZruseni: snížení odpočtu z neuhrazených nákupů počítáme od roku 2022"
  let debt ← requiredMoney a "dluhKeZruseni"
  if debt ≤ 0 || gross < debt then throw s!"{a.path}.dluhKeZruseni: dluh je nulový nebo převyšuje cenu včetně daně"
  let supplied := containing d (periodLength r (← flag a "puvodneCtvrtletne") d)
  return (held, if rate > 0 && Majetek.owed supplied ended then debt else 0)

/-- Puvodni odpocet a historie pouziti. `tax` je cela dan na vstupu, `claimed` rok puvodniho odpoctu a `complete` rika,
ze ho platce uplatnil cely. -/
private def assetOf (r : Regime) (start : Option PlainDate) (a : InputObj) (d : PlainDate) (use : Use) (capital : Bool) (tax used : Rat)
    (claimed : Option Int) (complete : Bool) : Except String (Option Asset) := do
  let total ← if given a "hodnotaOpravy" then some <$> requiredMoney a "hodnotaOpravy" else pure none
  if total.isSome && capital then throw s!"{a.path}.hodnotaOpravy: oprava není dlouhodobý majetek, vynechte majetek"
  if !capital && total.isNone then
    forbid a (["uvedenoDoUzivani", "vyrazeno", "duvodVyrazeni"] ++ if given a "vyuziti" then [] else ["nemovitost"])
      "pole patří jen k dlouhodobému majetku, doplňte majetek = ano. U zboží zapište jiné použití i ztrátu do vyuziti"
    return none
  if total.isSome then forbid a ["nemovitost", "vyuziti"] "oprava nemovité věci se upravuje jen při jejím prodeji, pole vynechte"
  let ready ← readyDay a d
  let immovable ← flag a "nemovitost"
  let acquired := (ready.map (·.year.toInt)).getD (use.year.getD d.year.toInt)
  let changes := (← usages a d true).map (·.1)
  let ended ← match ← optionalDate a "vyrazeno" with
    | none => forbid a ["duvodVyrazeni"] "doplňte také den vyrazeno"; pure none
    | some date =>
      if day date < day d then throw s!"{a.path}.vyrazeno: den předchází nákupu"
      let reason ← code a "duvodVyrazeni" ["prodejSNarokem", "prodejBezNaroku", "nedolozenaZtrata"]
      if total.isSome && reason == "nedolozenaZtrata" then
        throw s!"{a.path}.duvodVyrazeni: oprava se upravuje jen při prodeji nemovité věci"
      pure (some (date, reason == "prodejSNarokem"))
  if ended.any fun (date, _) => changes.any (day date ≤ day ·.since) then
    throw s!"{a.path}.vyuziti: změna použití musí předcházet dni vyrazeno"
  if r.ended.any fun last => changes.any (day last < day ·.since) || ended.any (day last < day ·.1) then
    throw s!"{a.path}: změnu použití ani vyřazení po zrušení registrace nezapisujte, majetek už odpočet vrátil"
  -- Nakup neplatce upravam nepodleha, dokud z nej pri registraci neuplatnil odpocet.
  if !active start d && claimed.isNone then
    if !changes.isEmpty || ended.isSome then
      throw s!"{a.path}: změnu použití i prodej počítáme jen u majetku pořízeného plátcem nebo s odpočtem při registraci"
    return none
  if use.deductible && claimed.isNone then
    if !changes.isEmpty || ended.isSome then throw s!"{a.path}.uplatneni: změnu použití i prodej spočítáme až z uplatněného odpočtu"
    return none
  if total.any (· ≤ (Majetek.majorRepair : Rat)) then return none
  let share := use.settled capital acquired
  -- § 78da odst. 3: u opravy rozhoduje skutecne uplatneny podil dane.
  let portion : Rat := if total.isSome && tax != 0 then 100 * used / tax else share
  let long := immovable || total.isSome
  let settled := max acquired (claimed.getD acquired)
  let done := ended.any (·.1.year.toInt < r.year) || (total.isSome && !ended.any (·.1.year.toInt == r.year))
  if use.reduced && use.coefficient.isNone && settled + 1 < r.year && !done && 0 < Majetek.remaining long acquired r.year then
    throw (s!"{a.path}.koeficientUplatneni: zadejte vypořádací koeficient roku {settled}, se kterým porovnáme letošní. " ++
      "Do rokPouziti patří rok pořízení majetku")
  return some { immovable := long, acquired, claimed := settled, tax, changes, ended
                origin := ⟨d, use.deductible, use.reduced, portion⟩, repair := total.isSome
                complete := complete || total.isSome, settled := Kraceni.settlementDay r.year r.ended
                closed := r.ended.isSome && !r.succeeded }

private def Opening.json (o : Opening) : Json :=
  Json.mkObj ([("datum", toJson (toString o.start)), ("zbyva", money o.left), ("odpocet", money o.tax), ("duvod", toJson o.reason)] ++
    o.years.elim [] fun (left, whole) => [("zbyvaLet", toJson left), ("lhutaLet", toJson whole)])

/-- Rozsah odpoctu u castecne vyse. Plny odpocet bez dalsich udaju nic navic nevypisuje. -/
private def useJson (use : Use) (revised : Option Amount) : List (String × Json) :=
  if use.estimate == 100 && use.actual.isNone then [] else
    [("pomer", Json.mkObj [("uplatneny", toJson use.estimate), ("skutecny", toJson use.actual),
      ("oprava", money ((revised.map (·.tax)).getD 0))])]

private def paymentsJson (paid : List (PlainDate × Rat)) : String × Json :=
  ("platby", toJson (paid.map fun (d, v) => Json.mkObj [("datum", toJson (toString d)), ("castka", money v)]))

private def purchaseJson (p : Purchase) (purpose status : String) (issued doc paid : Option PlainDate)
    (first : Option Period) : List (String × Json) :=
  let cost := p.amount.gross - p.entitlement
  [("id", toJson p.id), ("ucel", toJson purpose), ("stav", toJson status), ("datum", toJson (toString p.date)),
    ("vystaveno", dateJson issued), ("doruceno", dateJson doc), ("zaklad", money p.amount.base),
    ("sazba", toJson p.rate), ("dan", money p.amount.tax), ("narok", money p.entitlement), ("uplatneno", money p.used),
    ("zbyva", money (p.entitlement - p.used)), ("nejdrive", toJson (first.map fun x => Json.mkObj (periodFields x))),
    ("kUplatneni", money (if status == "kUplatneni" then p.entitlement - p.used else 0)),
    ("porizovaciCena", money (if p.capital then cost else 0)), ("vydaj", money (if p.capital then 0 else cost)),
    ("zaplaceno", dateJson paid)] ++ (if p.assessed.isSome || paid.isSome || p.payments.isEmpty then [] else [paymentsJson p.payments]) ++ [("uplatneni", toJson ((p.entries.filter fun r => r.input && r.scope != .revision).map recordJson))] ++
    identityJson p.number p.partner

/-- § 74b odst. 1 a 2: rozhodne skutecnosti v poradi dnu. Castky porovna s uhradami az `Purchase.overdue`. -/
private def noticesOf (a : InputObj) (d arisen : PlainDate) : Except String (List Notice) := do
  let rows ← (← a.entries "nedobytnost" noticeKeys).mapM fun x => do
    let fact ← requiredDate x "datum"
    let known := (← optionalDate x "zjisteno").getD fact
    let delivered ← optionalDate x "doruceno"
    let bare ← flag x "bezDokladu"
    if bare then
      forbid x ["doruceno", "cisloDokladu"] "s polem bezDokladu opravný doklad nevzniká"
      if !Pohledavky.documentless arisen then
        throw s!"{x.path}.bezDokladu: opravu bez dokladu dovoluje zákon až u odpočtu, na který vznikl nárok od roku 2025"
    if day fact < day d || day known < day fact || delivered.any (day · < day fact) || fact.year.toInt > 2027 then
      throw s!"{x.path}: nesouhlasí pořadí dnů. Po dni nákupu následuje datum, po něm zjisteno a doruceno. Počítáme do konce roku 2027"
    return ({ path := x.path, fact, known, delivered, bare, number := ← documentNumber x
              lost := ← if given x "neobdrzeno" then some <$> requiredMoney x "neobdrzeno" else pure none
              assigned := ← flag x "postoupeno" } : Notice)
  if (rows.zip (rows.drop 1)).any fun (x, y) => day y.fact < day x.fact then
    throw s!"{a.path}.nedobytnost: řádky seřaďte podle dne"
  if !rows.isEmpty then forbid a ["dluhKeZruseni"] "dluh u nákupu s polem nedobytnost spočítáme ze splatnosti a plateb"
  return rows

/-- Kdyz se preneseni nepouzije, ma dan na dokladu platce a nema ji neplatce. -/
private def supplierTax (a : InputObj) (d : PlainDate) (amount : Amount) (use : Use) (r : Reverse) : Except String Unit := do
  if r.partner && amount.tax == 0 && amount.base > 0 then
    throw s!"{a.path}.dan: daň měl účtovat dodavatel. {r.reason d}. Vyžádejte si opravený doklad"
  if !r.partner && amount.tax != 0 then
    throw s!"{a.path}.dodavatelPlatce: neplátce daň účtovat nemůže, ověřte dodavatele i doklad"
  if given a "ekonomickaCinnost" && !r.supply.acting && use.deductible then
    throw s!"{a.path}.ucel: odpočet vyžaduje použití pro ekonomickou činnost"

def domesticPurchase (r : Regime) (start : Option PlainDate) (atDate : PlainDate) (a : InputObj)
    (transfer : Option Reverse := none) : Except String Purchase := do
  let id ← requiredText a "id"
  let d ← requiredDate a "datum"
  if d.year.toInt < 2020 || d.year.toInt > 2027 then throw s!"{a.path}.datum: podporujeme nároky od roku 2020 do 2027"
  let issued ← optionalDate a "vystaveno"
  let doc ← optionalDate a "doruceno"
  if issued.any (fun i => doc.any (day · < day i)) then throw s!"{a.path}: doklad doručen před vystavením"
  let partner ← czechVatId a
  let number ← documentNumber a
  let paper : Paper := { key := paperKey true partner number id, taxDay := some d, received := doc }
  let n ← rate d a
  -- Chybejici dan u nakupu s podklady pro preneseni vysvetli `supplierTax`.
  let tax ← if transfer.isSome then centAmount a "dan" else requiredMoney a "dan"
  let amount : Amount := ⟨← requiredMoney a "zaklad", tax⟩
  let computed := cents (price n false amount.base 0 0).tax
  let capital ← flag a "majetek"
  let use ← useOf a capital
  transfer.forM (supplierTax a d amount use)
  let car ← flag a "vybranyAutomobil"
  if car && !capital then throw s!"{a.path}.vybranyAutomobil: limit platí jen pro dlouhodobý majetek, doplňte majetek = ano"
  if !car then forbid a ["drivejsiDanAutomobilu"] "pole doplňuje vybranyAutomobil"
  let earlier ← centAmount a "drivejsiDanAutomobilu"
  -- Limit meni dan na vstupu, ze ktere vychazi pomer, kraceni i odpocet pri registraci.
  let ready ← readyDay a d
  let limited (tax : Rat) := if car then Majetek.carTax d (ready.getD d) tax earlier else tax
  let paid ← optionalDate a "zaplaceno"
  let paidBy ← payments a amount.gross
  let parts ← dueParts a amount.gross
  let arisen := later d (start.getD d)
  let notices ← noticesOf a d arisen
  -- Narok noveho platce posuzujeme ke dni registrace.
  if let some o := ← openingOf r start a d doc ready use capital amount.base (limited (entitlement start (start.getD d) use.deductible computed tax)) then
    let year := o.start.year.toInt
    let result : Purchase := {
      id, date := d, rate := n, amount, entitlement := o.tax, used := o.tax, capital, number, partner, paper
      payments := paidBy, details := .null, under := transfer.bind (·.under d), reduced := use.reduced
      arisen := some arisen, inputTax := o.whole, parts, notices
      revised := if year == r.year then o.tax else 0
      entries := if o.tax == 0 then [] else [{
        date := o.start, rate := n, amount := ⟨0, o.tax⟩, source := "registrace", id, input := true, scope := .revision
        reduced := use.reduced, number, partner }]
      asset := ← assetOf r start a d use capital o.whole o.tax (if o.tax == 0 then none else some year) true
      claimed := if o.tax == 0 then none else some year, opened := if o.tax == 0 then none else some year }
    let (held, debt) ← heldOf r a d capital o.left 0 amount.gross n true
    let result := { result with held, debt }
    let status := if o.tax == 0 then "bezNaroku" else "priRegistraci"
    return { result with details := Json.mkObj (purchaseJson result use.purpose status issued doc paid none ++
      [("lhuta", .null), ("posledniMesic", .null), ("posledniCtvrtleti", .null), ("registrace", o.json)] ++ useJson use none ++ reverseJson transfer d) }
  let whole : Amount := ⟨amount.base, limited (entitlement start d use.deductible computed amount.tax)⟩
  let basis := Kraceni.proportional whole use.estimate
  let approved := basis.tax
  let earliest := doc.map (later d)
  let current := d.year.toInt == r.year
  let original ← if current then pure (quarterlyAt r d)
    else if d.year.toInt < 2025 && approved > 0 then requiredFlag a "puvodneCtvrtletne"
    else flag a "puvodneCtvrtletne"
  if current && given a "puvodneCtvrtletne" && (← flag a "puvodneCtvrtletne") != original then
    throw s!"{a.path}.puvodneCtvrtletne: nesouhlasí s režimem evidence"
  let limit := claimLimit d original
  let mut claimed : Rat := 0
  let mut records : List Record := []
  let claims ← claimRows r a d original
  for c in claims do
    if !(permitted c.period limit earliest c.submitted) then
      throw s!"{c.path}: chybí doklad nebo období či podání leží mimo lhůtu"
    earliest.forM (claimYear use c)
    if c.value ≤ 0 || claimed + c.value > approved then throw (overclaimed c)
    let part := share basis claimed c.value
    -- Mesic hlaseni pravnicke osoby urcuje zadany den, nejdrive vsak den, kdy narok i doklad existovaly.
    let paper := { paper with claimed := earliest.map (later c.day), proportional := use.estimate != 100 }
    records := records ++ [{ date := booked r c, rate := n, amount := part, source := "odpocet", id, input := true
                             number, partner, paper, reduced := use.reduced }]
    claimed := claimed + c.value
  let quarter := periodLength r original
  let expired := earliest.any (fun t => day (containing t (quarter t)).finish ≥ day limit) || day limit < day atDate
  let status := if approved == 0 then "bezNaroku" else if earliest.isNone then "chybiDoklad" else
    if claimed == approved then "vycerpano" else if expired then "poLhute" else "kUplatneni"
  let first := if approved == 0 then none else earliest.map fun t =>
    let p := containing t (quarter t)
    { p with start := later p.start (start.getD p.start) }
  let revised ← revision r a use capital claims (claimed == approved) [whole]
  let result : Purchase := {
    id, date := d, rate := n, amount, entitlement := approved, used := claimed, capital
    payments := paidBy, details := .null, number, partner, paper, arisen := some arisen, claimable := some limit, inputTax := whole.tax, parts, notices
    entries := records ++ revised.toList.map (revisionRecord r id n use)
    under := transfer.bind (·.under d), reduced := use.reduced, proportional := use.estimate != 100 || revised.isSome
    asset := ← assetOf r start a d use capital (limited (entitlement start d true computed amount.tax)) claimed
      (claims.map (·.period.finish.year.toInt)).max? (claimed == approved)
    revised := (revised.map (·.tax)).getD 0, claimed := (claims.map (·.period.finish.year.toInt)).max?
    revisedBefore := use.revisedBefore r capital claims (claimed == approved) [whole]
    before := use.coefficient, aligns := use.coefficient.isSome && use.year == some r.year && claimed > 0 }
  let changed ← if capital || given a "hodnotaOpravy" then pure [] else
    levelledOf r a d use whole limit result.claimed (claimed == approved && approved > 0)
  let moved : List Record := (changed.filter fun x => x.date.year.toInt ≤ r.year).flatMap fun x => x.records id n
  let result := { result with levelled := changed, entries := result.entries ++ moved }
  let (held, debt) ← heldOf r a d capital amount.base ((changed.filter (·.reason.isNone)).map (·.base)).sum amount.gross n true
  let result := { result with held, debt }
  let latest (q : Bool) : Period :=
    let p := latestPeriod limit q
    match earliest with
    | some t =>
      let final := containing (Kraceni.settlementDay t.year.toInt (r.ended.filter (·.year == t.year))) q
      if use.partly && day final.finish < day p.finish then final else p
    | none => p
  let last (q : Bool) := if approved > 0 then Json.mkObj (periodFields (latest q)) else .null
  let details := purchaseJson result use.purpose status issued doc paid first ++ [
    ("lhuta", dateJson (if approved > 0 then some limit else none)), ("posledniMesic", last false),
    ("posledniCtvrtleti", last true)] ++ useJson use revised ++ levelledJson (changed.filter (·.date.year.toInt == r.year)) ++ reverseJson transfer d ++
    (if !given a "dodavatel" && transfer.isNone && amount.tax == 0 && amount.base > 0 then
      [("predpoklad", toJson "Nákup bez daně počítáme jako tuzemský od neplátce. Ověřte dodavatele a doplňte pole dodavatel.")]
    else [])
  return { result with details := Json.mkObj details }

/-- Naklad a odpocet po kraceni zname az podle plneni celeho roku. -/
def Purchase.report (p : Purchase) (year : Int) (k : Reduction) : Json :=
  let adjusted (j : Json) := match p.adjusted year k with
    | some x => if x.tax != 0 || p.asset.any (fun a => !a.changes.isEmpty || a.ended.isSome) then
        j.setObjVal! "uprava" x.details else j
    | none => j
  adjusted <| if !p.reduced then p.details else
    let cost := p.cost year k
    let left (j : Json) := if p.assessed.isNone then j else j.setObjVal! "neodpoctenaDan" (money (p.amount.tax - p.deduction year k))
    left <| (p.details.setObjVal! "porizovaciCena" (money (if p.capital then cost else 0))).setObjVal! "vydaj"
        (money (if p.capital then 0 else cost)) |>.setObjVal! "kraceni" (Json.mkObj
      ([("koeficient", toJson (p.coefficient year k)), ("odpocet", money (p.deduction year k))] ++
        (if p.aligns then [("dorovnani", money (cents (p.alignment k.final)))] else [])))

/-- Priznani, do ktereho patri dan priznana prijemcem ke dni `d`. -/
def Identity.filing (who : Identity) (quarter : PlainDate → Bool) (d : PlainDate) : Option Period :=
  if active who.payer d then
    let p := containing d (quarter d)
    some { p with start := later p.start (who.payer.getD p.start) }
  else (identifiedPeriods d.year.toInt who.payer [d]).head?

/-- Dan ke dni kazde uplaty predem, konce roku a uskutecneni. Odpocet se cerpa v poradi, v jakem dan vznikla. -/
def servicePurchase (r : Regime) (who : Identity) (a : InputObj) (x : Incoming) : Except String Purchase := do
  let id ← requiredText a "id"
  forbid a openingKeys "odpočet při registraci počítáme jen z nákupu, u kterého daň účtoval dodavatel"
  if !(← flag a "majetek") then
    forbid a ["vyuziti"] "vyrovnání u zboží počítáme jen z nákupu, u kterého daň účtoval dodavatel"
  forbid a carKeys "limit u automobilu počítáme jen z nákupu, u kterého daň účtoval dodavatel"
  forbid a ["nedobytnost"] "daň z tohoto nákupu přiznáváte sami, oprava daně u dodavatele se ho netýká"
  let supply := x.terms.service.date
  let acquired := x.goods.elim supply (·.day)
  let events ← x.terms.events a (if x.taxed then liable who.payer who.start else fun _ => false) yearEnds
  if (supply :: events.map (·.date)).any (fun d => d.year.toInt < 2020 || d.year.toInt > 2027) then
    throw s!"{a.path}.datum: podporujeme nároky od roku 2020 do 2027"
  let issued ← optionalDate a "vystaveno"
  let doc ← optionalDate a "doruceno"
  if issued.any (fun i => doc.any (day · < day i)) then throw s!"{a.path}: doklad doručen před vystavením"
  let capital ← flag a "majetek"
  let use ← useOf a capital
  let original ← flag a "puvodneCtvrtletne"
  if given a "puvodneCtvrtletne" && events.all (fun e => e.date.year.toInt == r.year && quarterlyAt r e.date != original) then
    throw s!"{a.path}.puvodneCtvrtletne: nesouhlasí s režimem evidence"
  let quarter := periodLength r original
  let lines := x.scope.getD .foreign
  let basis (e : Event) := Kraceni.proportional e.amount use.estimate
  let granted (e : Event) := entitlement who.payer e.date (x.taxed && use.deductible) (basis e).tax (basis e).tax
  let approved := (events.map granted).sum
  let claims ← claimRows r a ((events.head?.map (·.date)).getD supply) original
  if !claims.isEmpty then
    if !x.taxed then throw s!"{a.path}.uplatneni: z nákupu bez české daně není co odečíst"
    if events.all (!active who.payer ·.date) then
      throw s!"{a.path}.uplatneni: daň přiznává identifikovaná osoba, a ta nárok na odpočet nemá"
  let subject := x.reverse.map (Preneseni.code ·.supply)
  let mut pool := events.map fun e => (e, (0 : Rat))
  let mut records : List Record := []
  for c in claims do
    let ready := events.filter fun e => claimable c.period e.date c.submitted
    let some newest := ready.getLast?
      | throw s!"{c.path}: období končí před vznikem daně nebo podání předchází konci období"
    claimYear use c newest.date
    let mut left := c.value
    let mut next : List (Event × Rat) := []
    for (e, used) in pool do
      let open? := claimable c.period e.date c.submitted && (!use.partly || Kraceni.sameYear e.date c.period)
      let part := if open? then min left (granted e - used) else 0
      if part > 0 then
        records := records ++ [{ date := booked r c, rate := e.rate, amount := share (basis e) used part
                                 source := "odpocet", id, input := true, scope := lines, reduced := use.reduced }]
      left := left - part
      next := next ++ [(e, used + part)]
    if c.value ≤ 0 || left > 0 then throw (overclaimed c)
    pool := next
  let claimed := (pool.map (·.2)).sum
  let cost := (x.goods.bind (·.cost)).getD (eventsTotal events)
  let status := if !x.taxed && cost.tax == 0 then "bezDane" else if approved == 0 then "bezNaroku" else
    if claimed == approved then "vycerpano" else "kUplatneni"
  let own : List Record := if !x.taxed then [] else events.zipIdx.map fun (e, i) =>
    { date := e.date, rate := e.rate, amount := e.amount, id, scope := lines, number := e.number, partner := x.partner
      paper := { key := paperKey true x.partner e.number (if e.cause == .completion then id else s!"{id}/{i}"), received := doc
                 unidentified := x.unidentified, subject }
      source := if e.cause == .completion then "samovymereni" else causeCode e.cause }
  let dues := events.filterMap fun e => do
    guard (x.taxed && e.amount.tax > granted e)
    return (← who.filing quarter e.date, e.amount.tax - granted e)
  let paid ← optionalDate a "zaplaceno"
  let revised ← revision r a use capital claims (claimed == approved)
    ((events.filter fun e => x.taxed && active who.payer e.date).map (·.amount))
  let result : Purchase := {
    id, date := acquired, rate := x.terms.service.rate, amount := cost, entitlement := approved, used := claimed
    payments := x.terms.payments, capital, details := .null, dues
    entries := own ++ records ++ revised.toList.map (revisionRecord r id x.terms.service.rate use)
    asset := ← assetOf r who.payer a acquired use capital
      (if x.taxed then ((events.filter (active who.payer ·.date)).map (·.amount.tax)).sum else 0)
      claimed (claims.map (·.period.finish.year.toInt)).max? (claimed == approved)
    assessed := some { scope := x.scope, events, day := supply, imported := x.goods.any (·.origin == .third) }, reduced := use.reduced, proportional := use.estimate != 100 || revised.isSome
    revised := (revised.map (·.tax)).getD 0, claimed := (claims.map (·.period.finish.year.toInt)).max?
    revisedBefore := use.revisedBefore r capital claims (claimed == approved)
      ((events.filter fun e => x.taxed && active who.payer e.date).map (·.amount))
    before := use.coefficient, aligns := use.coefficient.isSome && use.year == some r.year && claimed > 0
    reducible := if !use.reduced then [] else events.filterMap fun e => do
      guard (granted e > 0)
      return (← who.filing quarter e.date, granted e)
    number := x.terms.service.number, partner := x.partner
    paper := { key := paperKey true x.partner x.terms.service.number id, unidentified := x.unidentified, subject } }
  let (held, _) ← heldOf r a acquired capital (eventsTotal events).base 0 0 0 false
  let result := { result with held }
  let first := (events.find? (0 < granted ·)).bind fun e => who.filing quarter e.date
  let taxes := own.map fun e => (recordJson e).setObjVal! "priznava" (toJson (who.role e.date)) |>.setObjVal! "obdobi"
    (toJson ((who.filing quarter e.date).map fun p => Json.mkObj (periodFields p)))
  -- Castecny odpocet z jedine casti ceny ma posledni obdobi roku, ve kterem dan vznikla. Vice let nema spolecny konec.
  let years := (events.filter (0 < granted ·)).map (·.date.year.toInt) |>.eraseDups
  let last (q : Bool) := match years with
    | [y] => if use.partly then Json.mkObj (periodFields (containing (Kraceni.settlementDay y (r.ended.filter (·.year.toInt == y))) q)) else .null
    | _ => .null
  let details := purchaseJson result use.purpose status issued doc paid first ++ [
    ("lhuta", .null), ("posledniMesic", last false), ("posledniCtvrtleti", last true),
    ("neodpoctenaDan", money (result.amount.tax - approved)), ("udalosti", toJson taxes),
    paymentsJson x.terms.payments] ++ useJson use revised ++
    (x.place.elim [] fun site => [("dodavatel", a.field "dodavatel" .null), ("plneni", a.field "plneni" .null),
      ("mistoPlneni", toJson (territoryCode site))]) ++ x.goods.elim [] (·.details) ++ reverseJson x.reverse supply ++ x.terms.currencyFields x.terms.service.value
  return { result with details := Json.mkObj details }

end CzTax.Vat
