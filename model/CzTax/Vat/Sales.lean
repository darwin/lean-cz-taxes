import CzTax.Vat.Reverse
import CzTax.Vat.Distance

namespace CzTax.Vat

open Lean (Json toJson)
open Std.Time CzLaw.Dph CzLaw.Dph.Tuzemsko CzLaw.Dph.MistoPlneni CzLaw.Dph.PrijateSluzby CzLaw.Dph.PoskytnuteSluzby

/-- Vlastni sluzba nebo zbozi na dalku s mistem plneni mimo tuzemsko nebo zbozi osvobozene pri vyvozu a dodani do jineho
clenskeho statu. -/
structure Abroad where
  rule : Rule
  customer : Customer
  place : Territory
  exempt : Bool
  /-- Zda osvobozena sluzba zaklada narok na odpocet. Neplatce to uvest nemusi. -/
  credit : Option Bool := none
  /-- DIC odberatele, jen u plneni do souhrnneho hlaseni. -/
  vatId : Option String
  terms : Terms
  /-- Radek osvobozeneho dodani zbozi, u sluzby a zbozi na dalku zadny. -/
  goods : Option Scope := none
  /-- Stat zakaznika a jeho sazba u plneni, ze ktereho se dan priznava tam. Ceny v `terms` pak tuto dan obsahuji. -/
  destination : Option Destination := none

def Abroad.inReport (x : Abroad) : Bool :=
  x.goods.elim (reported x.rule x.customer && !x.exempt) (· == .shipped)

/-- Prodej, ze ktereho se dan priznava ve state zakaznika. -/
def Abroad.selected (x : Abroad) : Bool :=
  x.goods.isNone && !x.exempt && JednoSpravniMisto.selected x.rule x.customer x.place

def Abroad.net (x : Abroad) (value : Rat) : Rat := x.destination.elim value (·.net value)

structure Sale where
  id : String
  item : Item
  kind : Kind
  category : String
  unusualAsset : Bool
  point : PlainDate
  delivery : PlainDate
  invoice : Option PlainDate
  payments : List Payment
  abroad : Option Abroad
  number : Option String
  /-- Tuzemske DIC odberatele, u sluzby do souhrnneho hlaseni DIC jineho clenskeho statu. -/
  partner : Option String
  /-- Odberatel tuzemske DIC nema nebo ho nesdelil. -/
  unidentified : Bool
  /-- Udaje o odberateli a miste plneni pro rozpis. -/
  location : List (String × Json)
  reverse : Option Reverse := none
  /-- Tuzemsky doklad v cizi mene. Castky prodeje uz jsou v korunach. -/
  quoted : Option Quoted := none

/-- § 6i: den, ke kteremu sluzba za uplatu z neplatce udela identifikovanou osobu. Vystaveni dokladu pred poskytnutim
sluzby nerozhoduje. Uplata po nem uz ma sluzbu urcenou, proto na ni pred poskytnutim zalezi stejne jako na zaloze. -/
def Sale.status (s : Sale) : Option PlainDate := do
  let x ← s.abroad
  guard (x.goods.isNone && identifies x.rule x.customer && !x.exempt && s.item.total != 0)
  let service := x.terms.service
  let paid := (x.terms.payments.filter (day s.point ≤ day ·.1)).map fun (d, v) => ({ date := d, value := v } : Step)
  return statusDay { service with date := s.delivery, advances := service.advances ++ paid }

/-- § 6 a § 72 odst. 1: den plneni s narokem na odpocet, ktere do obratu nepatri. -/
def Sale.outside (s : Sale) : Option PlainDate :=
  let unusual := s.unusualAsset && (s.kind == .taxable || s.kind == .exemptCredit)
  let credit := s.abroad.elim unusual fun x => if x.goods.isSome then unusual else !x.exempt || x.credit == some true
  if credit && s.item.total != 0 then some s.point else none

/-- Splatnost ceny a oprava dane z prodeje, ktery odberatel nezaplatil. -/
def badDebtKeys := ["splatnost", "nedobytnost", "nahrady", "rizeni", "dluznik", "puvodneCtvrtletne"]

def saleKeys := ["id", "druh", "datum", "vystaveno", "smluvniDen", "rezim", "mimoradnyProdejMajetku",
  "platby", "odberatel", "dic", "bezDic", "cisloDokladu", "odberatelPlatce"] ++ itemKeys ++ crossKeys ++ reverseKeys ++ dispatchKeys ++ badDebtKeys ++ remoteKeys

/-- § 76 odst. 4: plneni, ktere do koeficientu nevstupuje. -/
def Sale.uncounted (s : Sale) : Bool := s.unusualAsset || s.kind == .occasional

private def kindOf (a : InputObj) (category : String) : Except String Kind :=
  match category with
  | "zdanitelne" => pure .taxable
  | "osvobozenoSNarokem" => pure .exemptCredit
  | "osvobozenoObrat" => pure .exemptIncluded
  | "osvobozenoOstatni" => pure .exemptOther
  | "prilezitostneDoplnkove" => pure .occasional
  | _ => throw s!"{a.path}.rezim: neznámé zařazení do obratu"

/-- Cena, vedlejsi vydaje a sleva plneni bez ceske dane. -/
private def untaxedItem (a : InputObj) : Except String Item := do
  let value ← requiredMoney a "cena"
  let costs ← centAmount a "vedlejsi"
  let discount ← centAmount a "sleva"
  if discount > value + costs then throw s!"{a.path}.sleva převyšuje cenu včetně vedlejších výdajů"
  let text (k : String) := if given a k then requiredText a k else pure ""
  return ⟨0, ← text "zarazeni", ← text "puvod", value, costs, discount, false⟩

private def paidIn (terms : Terms) : List Payment := terms.payments.map fun (d, x) => ⟨d, x, false, 0, none⟩

private def saleAbroad (a : InputObj) (id : String) (delivery : PlainDate) (issued : Option PlainDate)
    (who : Customer) (what : Subject) (site : Territory) (location : List (String × Json)) : Except String Sale := do
  if (← requiredText a "druh") != "sluzba" && what != .service .distance then
    throw s!"{a.path}.druh: mimo tuzemsko výpočet posuzuje jen služby, zadejte sluzba"
  forbid a ("bezDic" :: badDebtKeys) "pole patří jen k prodeji s českou daní"
  forbid a ("odberatelPlatce" :: reverseKeys) "přenesení daňové povinnosti se týká jen plnění v tuzemsku"
  let (rule, exempt) := match what with
    | .service r => (r, false)
    | _ => (Rule.recipient, true)
  let target ← destination a rule (!exempt && JednoSpravniMisto.selected rule who site)
  forbid a ((if exempt then [] else ["rezim"]) ++ (if target.isSome then [] else ["sDani"]) ++ ["sazba", "smluvniDen", "mimoradnyProdejMajetku"])
    "u plnění s místem mimo tuzemsko se česká daň neurčuje, pole vynechte"
  let kind ← if given a "rezim" then kindOf a (← requiredText a "rezim") else pure .taxable
  if given a "rezim" && kind == .taxable then
    throw s!"{a.path}.rezim: služba je podle pole plneni osvobozená, zadejte osvobozenoSNarokem nebo osvobozenoOstatni"
  let inReport := reported rule who && !exempt
  if !inReport then forbid a ["dic"] "DIČ patří jen ke službě v souhrnném hlášení"
  let vatId ← if inReport then some <$> vatId a else pure none
  let item ← untaxedItem a
  let point := if rule == .distance then delivery else completionDay inReport delivery issued
  let gross ← if target.isSome then requiredFlag a "sDani" else pure false
  let item := { item with gross }
  let total := if gross then item.total else target.elim item.total (·.gross item.total)
  let terms ← if rule == .distance then goodsTerms a point total false else terms a point total false true true
  return { id, item, kind, category := "mimoTuzemsko", unusualAsset := false, point, delivery, invoice := issued
           payments := paidIn terms
           abroad := some { rule, customer := who, place := site, exempt, vatId, terms
                            credit := if given a "rezim" then some (kind == .exemptCredit) else none, destination := target }, location
           number := terms.service.number, partner := vatId, unidentified := false }

/-- § 64 a § 66: osvobozene dodani zbozi. Obrat ma den, ke kteremu se uskutecnilo, i kdyz ho platce prizna pozdeji. -/
private def saleExempt (a : InputObj) (id : String) (delivery : PlainDate) (issued : Option PlainDate)
    (who : Customer) (scope : Scope) (target : Territory) (location : List (String × Json)) : Except String Sale := do
  forbid a ["rezim", "sazba", "sDani", "smluvniDen", "bezDic"]
    "vývoz a dodání zboží do jiného státu EU jsou bez české daně, pole vynechte"
  forbid a badDebtKeys "pole patří jen k prodeji s českou daní"
  forbid a ("odberatelPlatce" :: reverseKeys) "přenesení daňové povinnosti se týká jen plnění v tuzemsku"
  if scope != .shipped then forbid a ["dic"] "u vývozu DIČ odběratele nepotřebujeme, pole vynechte"
  let vatId ← if given a "dic" then some <$> vatId a (goods := true) else pure none
  let item ← untaxedItem a
  let point := Zbozi.suppliedOn scope delivery (← optionalDate a "vyvezeno")
  if point.year.toInt < 2020 || point.year.toInt > 2027 then throw s!"{a.path}: nepodporované období plnění"
  let declared := if scope == .shipped then Zbozi.declaredOn delivery issued else point
  let terms ← goodsTerms a declared item.total false
  return { id, item, kind := .exemptCredit, category := if scope == .shipped then "dodaniDoEu" else "vyvoz"
           unusualAsset := ← flag a "mimoradnyProdejMajetku", point, delivery, invoice := issued, payments := paidIn terms
           abroad := some { rule := .recipient, customer := who, place := target, exempt := false, vatId, terms, goods := some scope }
           location, number := terms.service.number, partner := vatId, unidentified := false }

def sale (x : Entry) : Except String Sale := do
  let a := x.source
  let foreign := x.foreign
  let quoted := x.quoted
  let id ← requiredText a "id"
  let who ← customer a
  let delivery ← requiredDate a "datum"
  let issued ← optionalDate a "vystaveno"
  let shipment ← if (← requiredText a "druh") == "zbozi" && (who != .domestic || given a "plneni" || given a "kam") then
      some <$> dispatch a who delivery issued foreign
    else do forbid a dispatchKeys "pole patří jen ke zboží, které putuje přes hranice"; pure none
  if let some x := shipment then
    if let some scope := x.exempt then
      forbid a remoteKeys "pole patří jen k prodeji spotřebiteli do jiného státu EU"
      return ← saleExempt a id delivery issued who scope x.target x.location
    if foreign then return ← saleAbroad a id delivery issued who (.service .distance) x.target x.location
  let known := shipment.isNone && (given a "odberatel" || given a "plneni")
  let what ← if shipment.isNone && (given a "plneni" || general who != .domestic) then (·.toward who) <$> subject a
    else pure (.service .recipient)
  if let .goods := what then throw s!"{a.path}.plneni: prodej zboží zapište jako druh = zbozi a pole plneni vynechte"
  -- § 10i odst. 3: do limitu ma digitalni sluzba misto v sidle poskytovatele.
  let site ← if shipment.isSome then pure .domestic else if limited a && !foreign then pure .domestic else territory a what who
  let location := if let some x := shipment then x.location else if known then [("odberatel", a.field "odberatel" "tuzemsky"),
    ("plneni", a.field "plneni" "sluzbaPodleOdberatele"), ("mistoPlneni", toJson (territoryCode site))] ++
    (match who, what with
      | .consumer, .service .recipient => supposed "plneni" ("Místo plnění počítáme v Česku (§ 9 odst. 2). " ++
          "Digitální službu, poradenství pro zákazníka mimo EU a další výjimky (§ 10e až 10i) zapište do plneni.")
      | .consumer, .service .digital => if !limited a || foreign then [] else
          supposed "misto" (underLimit "§ 10i")
      | _, _ => []) else []
  if site != .domestic then return ← saleAbroad a id delivery issued who what site location
  if let .exempt := what then
    throw s!"{a.path}.plneni: osvobození v tuzemsku zapište do pole rezim"
  forbid a longKeys longDomestic
  if !limited a then forbid a remoteKeys "pole patří jen k prodeji spotřebiteli do jiného státu EU"
  if quoted.isSome then forbid a badDebtKeys "nezaplacený doklad v cizí měně evidence nepočítá"
  forbid a (["mena", "jednotek"] ++ quoteKeys)
    "pole patří jen k plnění bez české daně. Doklad s českou daní zadejte v Kč"
  -- DIC jineho statu u zdaneneho zbozi do tuzemskeho hlaseni nepatri.
  let partner ← if shipment.isSome && who == .registered then do
      if given a "dic" then discard <| vatId a (goods := true)
      pure none
    else czechVatId a
  let undisclosed ← flag a "bezDic"
  if undisclosed && (partner.isSome || who != .domestic) then
    throw s!"{a.path}.bezDic: pole patří jen k tuzemskému odběrateli, u kterého dic neznáte. Jinak ho vynechte"
  let category ← match a.fields.get? "rezim" with
    | none => pure "zdanitelne"
    | some _ => requiredText a "rezim"
  let kind ← kindOf a category
  let contract ← optionalDate a "smluvniDen"
  let what ← match ← requiredText a "druh" with
    | "sluzba" => pure Delivery.service
    | "zbozi" => pure .goods
    | "dilci" => pure .part
    | "dilo" => pure .work
    | _ => throw s!"{a.path}.druh: čekám sluzba, zbozi, dilci nebo dilo"
  if what != .work && contract.isSome then throw s!"{a.path}.smluvniDen je pro dílčí část díla"
  let point := taxPoint what delivery issued contract
  if point.year.toInt < 2020 || point.year.toInt > 2027 then throw s!"{a.path}: nepodporované období plnění"
  if quoted.any fun q => q.quote.quoted.any (!validQuote point · q.quote.internal) then
    throw s!"{a.path}.denKurzu: pro {point} použijte poslední kurz vyhlášený do tohoto dne"
  let x ← item point a (kind == .taxable)
  let transfer ← reverse a "odberatelPlatce"
  if transfer.isSome && kind != .taxable then
    throw s!"{a.path}.preneseni: přenesení se týká jen zdanitelného plnění, u jiného režimu pole vynechte"
  return ⟨id, x, kind, category, ← flag a "mimoradnyProdejMajetku", point, delivery, issued, [], none,
    ← documentNumber a, partner, undisclosed || (who != .domestic && partner.isNone), location, transfer, quoted⟩

/-- Doklad na celou cenu nebo na jeji zbytek po zalohach. -/
def Sale.paper (s : Sale) : Paper :=
  { key := paperKey false s.partner s.number s.id, unidentified := s.unidentified }

def Sale.offered (s : Sale) : Option Offered := do
  let r ← s.reverse
  let x := s.item
  return ⟨s.paper.key, r, (invoiced x.gross (price x.rate x.gross x.value x.costs x.discount)).base⟩

/-- Dan z prodeje priznava odberatel. Plati az po doplneni celeho dokladu a vlastniho platcovstvi. -/
def Sale.reversed (s : Sale) : Bool := s.reverse.any (·.applies s.point)

/-- Uhrady tuzemskeho prodeje. U plneni bez naroku na odpocet rozhoduje urcitost uplaty jen u platce. V den zalohy se dan nepriznava, kdyz strany cekaly preneseni.
-- MODEL: [vat.reverse-advance] ocekavani stran rika vstup, jinak plati vysledny rezim. -/
def domesticPayments (a : InputObj) (payer : Option PlainDate) (s : Sale) : Except String (List Payment) := do
  (← a.entries "platby" ["datum", "castka", "urcite", "sazba", "cisloDokladu", "ocekavanoPreneseni"]).mapM fun p => do
    if s.reverse.isNone then forbid p ["ocekavanoPreneseni"] "pole patří jen k prodeji s polem preneseni"
    let date ← requiredDate p "datum"
    let expected ← if given p "ocekavanoPreneseni" then flag p "ocekavanoPreneseni" else pure s.reversed
    let advance := day date < day s.point && s.kind != .exemptCredit && !expected &&
      (s.kind == .taxable || active payer date)
    let certain ← if advance then requiredFlag p "urcite" else pure false
    if s.kind != .taxable then forbid p ["sazba"] "osvobozené plnění je bez sazby"
    if !certain && given p "sazba" then throw s!"{p.path}: sazba je jen pro určitou zálohu"
    let n ← if certain && given p "sazba" then rate date p else pure s.item.rate
    if certain && s.kind == .taxable && (date.year.toInt < 2020 || !(rates date).contains n) then
      throw s!"{p.path}.sazba: doložte sazbu platnou ke dni zálohy od roku 2020"
    -- Uhrada po oprave dane z nezaplaceneho prodeje ma vlastni opravny doklad.
    if !certain && !(given a "nedobytnost" && day s.point ≤ day date) then forbid p ["cisloDokladu"] advanceOnly
    return (⟨date, ← requiredMoney p "castka", certain, n, ← documentNumber p⟩ : Payment)

structure Bill where
  sale : Sale
  entries : List Record
  amount : Amount
  /-- Uplata do obratu, u mista plneni mimo tuzemsko zadna. -/
  turn : Option Turn
  taxable : Bool
  /-- Casti ceny sluzby mimo tuzemsko bez dane, i kdyz je nikdo nepriznava. -/
  events : List Event := []
  /-- Tytez casti v mene dokladu s dani statu zakaznika. -/
  shares : List Share := []
  /-- Dan statu zakaznika v korunach. Do ceske dane ani do `amount` nepatri. -/
  foreignTax : Rat := 0

def Sale.domestic (s : Sale) (start : Option PlainDate) : Bill :=
  let taxable := active start s.point && s.kind == .taxable
  let paid := advances start s.point s.payments
  let credit := s.kind == .exemptCredit
  let posts := if taxable then paid ++ if s.reversed then Preneseni.settlement s.point s.item.total paid
      else settle s.point s.item.rate s.item.gross s.item.total paid
    else if active start s.point then Kraceni.exemptPostings start credit s.point s.item.total s.payments
    -- Plneni pred zacatkem platcovstvi uvede novy platce v prvnim priznani. Koeficient tvori jen plneni platce.
    else ((start.filter fun d => !credit && Kraceni.earlier d s.point).map fun d =>
      (⟨d, 0, ⟨s.item.total, 0⟩, "predRegistraci", none⟩ : Posting)).toList
  let amount := if taxable then sum (posts.map (·.amount)) else ⟨s.item.total, 0⟩
  let turn : Turn := ⟨s.point, amount.base, s.kind, s.unusualAsset⟩
  -- Zaloha ma vlastni danovy doklad, proto jeji chybejici cislo nenahradi cislo vyuctovani.
  let entries := posts.zipIdx.map fun (p, i) =>
    let own := p.source == "zaloha"
    let paper := if own then { s.paper with key := paperKey false s.partner p.number s!"{s.id}/{i}" } else s.paper
    let transferred := p.source == "preneseni"
    { p with id := s.id, number := if own then p.number else s.number, partner := s.partner
             scope := if transferred then .transferred else if taxable then .domestic else if credit then .credited else .exempt
             uncounted := s.uncounted || p.source == "predRegistraci"
             paper := if transferred then { paper with subject := s.reverse.map (Preneseni.code ·.supply) } else paper }
  { sale := s, entries, amount, turn := some turn, taxable }

/-- § 4a odst. 1 pism. b): osvobozene zbozi ma misto plneni v tuzemsku, kde jeho preprava zacala. -/
def Sale.shippedTurn (s : Sale) : Option Turn := do
  let x ← s.abroad
  guard x.goods.isSome
  return ⟨s.point, cents (x.terms.service.value * x.terms.service.exchange), s.kind, s.unusualAsset⟩

/-- Az do dne prekroceni vcetne neni rozdil mezi uplatou neplatce a obratem. -/
def Sale.untaxed (s : Sale) : Option Turn := if s.abroad.isSome then s.shippedTurn else (s.domestic none).turn

/-- § 22, § 24a odst. 1 a § 66: osvobozene dodani vykaze jen ten, kdo byl platcem uz v den, kdy se uskutecnilo. -/
private def Sale.shipped (a : InputObj) (who : Identity) (s : Sale) (x : Abroad) (scope : Scope) : Except String Bill := do
  let events ← x.terms.events a (fun _ => false) (fun _ _ _ => [])
  if (s.point :: events.map (·.date)).any fun d => d.year.toInt < 2020 || d.year.toInt > 2027 then
    throw s!"{a.path}: nepodporované období plnění"
  let payer := active (who.on s.point) s.point
  if payer && scope == .shipped && x.vatId.isNone then
    throw s!"{a.path}.dic: osvobození vyžaduje DIČ odběratele z jiného státu EU (§ 64 odst. 1). Bez něj zadejte prepravaDolozena = ne a sazbu"
  let entries := if !payer then [] else events.map fun e => ({
    date := e.date, rate := 0, amount := e.amount, source := causeCode e.cause, id := s.id, number := e.number, scope
    uncounted := s.uncounted, partner := x.vatId } : Record)
  return { sale := s, entries, amount := eventsTotal events, turn := s.shippedTurn, taxable := false, events }

/-- § 24a a § 102: hodnotu vykaze platce. Neplatce jen u sluzby do souhrnneho hlaseni jako identifikovana osoba. -/
def Sale.bill (a : InputObj) (who : Identity) (s : Sale) : Except String Bill := do
  let some x := s.abroad | do
    let start := who.on s.point
    let s := { s with payments := ← domesticPayments a start s }
    -- MODEL: [vat.closing-advance] zalohu zdanenou pred zrusenim registrace s plnenim az po nem nevyuctujeme.
    if start.isNone && s.payments.any fun p => active (who.on p.date) p.date && (p.certain || s.kind != .taxable) then
      throw s!"{a.path}: zálohu přijatou před zrušením registrace a plnění po něm evidence neumí vyúčtovat"
    if s.reversed then
      if s.item.gross then throw s!"{a.path}.sDani: dodavatel daň neúčtuje, zadejte cenu bez daně a hodnotu ne"
      if ← flag a "bezDic" then throw s!"{a.path}.bezDic: odběratel, který přiznává daň, je plátce. Doplňte jeho dic"
      return { s with unidentified := false }.domestic start
    return s.domestic start
  if let some scope := x.goods then return ← s.shipped a who x scope
  let gross ← x.terms.events a (declares who.payer who.start (x.inReport || x.selected)) (ownYearEnds x.inReport)
  let events := gross.map fun e => { e with value := x.net e.value }
  if events.any fun e => e.date.year.toInt < 2020 || e.date.year.toInt > 2027 then
    throw s!"{a.path}: nepodporované období plnění"
  let early := who.payer.filter fun d => x.exempt && Kraceni.earlier d s.point
  if x.exempt && x.credit.isNone && (early.isSome || events.any (active who.payer ·.date)) then
    throw (s!"{a.path}.rezim: u osvobozené služby plátce zadejte osvobozenoSNarokem, nebo osvobozenoOstatni. Nárok na " ++
      "odpočet zakládají třeba finanční a pojišťovací služby s místem plnění mimo EU (§ 72 odst. 1 písm. d)")
  let shown := events.filter fun e => active who.payer e.date || x.inReport
  let entries := shown.map fun e => ({
    date := e.date, rate := 0, amount := e.amount, source := causeCode e.cause, id := s.id, number := e.number
    scope := if x.credit == some false then .exempt else if x.selected then JednoSpravniMisto.scope e.date else ownScope x.inReport
    uncounted := s.uncounted
    partner := x.vatId } : Record)
  let former := (early.filter fun _ => x.credit == some false).toList.map fun d => ({
    date := d, rate := 0, amount := eventsTotal events, source := "predRegistraci", id := s.id, scope := .exempt, uncounted := true } : Record)
  let parts := if x.destination.isNone then [] else gross.map fun e => (⟨e.date, x.net e.value, e.value - x.net e.value⟩ : Share)
  return { sale := s, entries := entries ++ former, amount := eventsTotal events, turn := none, taxable := false, events, shares := shares parts
           foreignTax := (eventsTotal gross).base - (eventsTotal events).base }

private def reason (b : Bill) : String :=
  if b.sale.abroad.any (·.goods.isNone) then "Místo plnění mimo tuzemsko (§ 4a odst. 1)"
  else if b.sale.unusualAsset then "Dlouhodobý majetek mimo obvyklou činnost (§ 4a odst. 3)"
  else match b.sale.kind with
    | .taxable => "Zdanitelné plnění (§ 4a odst. 1 písm. a)"
    | .exemptCredit => "Osvobozené s nárokem (§ 4a odst. 1 písm. b)"
    | .exemptIncluded => "Vybrané osvobozené plnění (§ 4a odst. 1 písm. c)"
    | .occasional => "Příležitostná doplňková činnost mimo obrat"
    | .exemptOther => "Ostatní osvobozené plnění bez nároku mimo obrat"

def Bill.json (b : Bill) : Json :=
  let s := b.sale
  let paid := (s.payments.map (·.paid)).sum
  let advances := sum ((b.entries.filter (·.source == "zaloha")).map (·.amount))
  let movements := s.payments.map fun p => Json.mkObj [
    ("datum", toJson (toString p.date)), ("castka", money p.paid),
    ("danZeZalohy", toJson (decide (day p.date < day s.point) && p.certain && b.taxable &&
      b.entries.any (fun x => x.date == p.date && x.source == "zaloha")))]
  -- Nedoplatek v cizi mene prepocteme kurzem dokladu, prijate koruny se od nej lisi o kurzovy rozdil.
  let due := s.abroad.elim (b.amount.gross - (s.quoted.elim paid (·.paid))) fun x =>
    cents ((x.terms.service.value - x.terms.settled) * x.terms.service.exchange)
  let abroad := s.abroad.elim [] fun x =>
    [("souhrnneHlaseni", toJson (x.inReport && (x.goods.isNone || !b.entries.isEmpty))), ("dic", toJson x.vatId)] ++ x.terms.currencyFields x.terms.service.value ++
    (if x.goods.isSome then [("priznano", dateJson (b.entries.head?.map (·.date)))] else []) ++
    (x.destination.elim [] fun d => [("stat", toJson d.state), ("zahranicniSazba", money d.rate), ("sDani", toJson s.item.gross),
      ("zahranicniDan", money b.foreignTax)]) ++
    (if x.destination.isSome || x.rule == .recipient then [] else if x.selected then
      supposed "stat" "Daň patří do státu zákazníka. Doplňte stat a zahranicniSazba, jinak ji evidence nepočítá."
    else [("predpoklad", toJson "Místo plnění je v jiném státě. Ověřte tamní registraci a daň, evidence je nepočítá.")])
  let quoted := s.quoted.elim [] fun q => [("mena", toJson q.currency), ("cenaVMene", money q.value)]
  let label := if s.abroad.isNone then s.item.label else s.item.label.filter fun (k, v) =>
    !["sazba", "sDani"].contains k && v != toJson ""
  Json.mkObj (label ++ amounts b.amount ++ [("id", toJson s.id), ("datum", toJson (toString s.delivery)),
    ("vystaveno", dateJson s.invoice), ("uskutecneni", toJson (toString s.point)), ("zdaneno", toJson (b.taxable && !s.reversed)),
    ("rezim", toJson s.category), ("doObratu", money (if b.turn.any included then b.amount.base else 0)),
    ("duvod", toJson (reason b)), ("prijato", money paid), ("zbyvaUhradit", money due),
    ("platby", toJson movements), ("jizPriznano", Json.mkObj (amounts advances)),
    ("vyuctovani", Json.mkObj (amounts (b.amount.minus advances))), ("udalosti", toJson (b.entries.map recordJson))] ++
    reverseJson s.reverse s.point ++ s.location ++ quoted ++ abroad ++ identityJson s.number (if s.abroad.isNone then s.partner else none))

end CzTax.Vat
