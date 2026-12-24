import CzTax.Vat.Input
import CzLaw.Dph.PoskytnuteSluzby.Model

/-! Cteni sluzeb se zahranicni protistranou. Prodej i nakup sdileji pravidlo mista plneni, menu, uplaty predem
a rocni casti. Zbozi z nich pouziva menu a platby. Kdo a kdy je priznava, rozhoduji pravidla v CzLaw. -/

namespace CzTax.Vat

open Lean (Json toJson)
open Std.Time CzLaw.Dph CzLaw.Dph.Tuzemsko CzLaw.Dph.MistoPlneni CzLaw.Dph.PrijateSluzby CzLaw.DanovyRad.Deadlines

/-- Pole, ktera v dane situaci nic neznamenaji, vypocet odmitne, aby je tise neprehledl. -/
def forbid (a : InputObj) (keys : List String) (reason : String) : Except String Unit := do
  for k in keys do
    if given a k then throw s!"{a.path}.{k}: {reason}"

def quoteKeys := ["kurz", "denKurzu", "kurzPodlePredpisu"]
def crossKeys := ["plneni", "misto", "zahajeni", "rocniCasti", "mena", "jednotek"] ++ quoteKeys

inductive Subject where
  | service (rule : Rule) | exempt | goods
  deriving BEq

def subject (a : InputObj) : Except String Subject := do
  match ← code a "plneni" ["sluzbaPodleOdberatele", "nemovitost", "prepravaOsob", "vstupNaAkci", "stravovani",
      "najemVozidla", "zprostredkovani", "prepravaZbozi", "praceNaMoviteVeci", "poradenstvi", "digitalniSluzba",
      "osvobozenaSluzba", "zbozi"] with
  | "sluzbaPodleOdberatele" => return .service .recipient
  | "nemovitost" => return .service .property
  | "prepravaOsob" => return .service .passengers
  | "vstupNaAkci" => return .service .admission
  | "stravovani" => return .service .catering
  | "najemVozidla" => return .service .rental
  | "zprostredkovani" => return .service .intermediary
  | "prepravaZbozi" => return .service .cargo
  | "praceNaMoviteVeci" => return .service .handling
  | "poradenstvi" => return .service .intangible
  | "digitalniSluzba" => return .service .digital
  | "osvobozenaSluzba" => return .exempt
  | _ => return .goods

/-- § 10e az 10i: pro jineho odberatele nez spotrebitele plati u techto sluzeb obecne pravidlo. -/
def Subject.toward (s : Subject) (customer : Customer) : Subject :=
  match s with
  | .service rule => .service (if rule.consumerOnly && customer != .consumer then .recipient else rule)
  | _ => s

/-- Misto se zadava jen u vyjimek § 10 az 10i. U obecneho pravidla plyne z protistrany. -/
def territory (a : InputObj) (s : Subject) (customer : Customer) : Except String Territory := do
  match s with
  | .goods => throw s!"{a.path}.plneni: zboží nemá místo podle sídla zákazníka ani podle výjimek pro služby"
  | .exempt | .service .recipient =>
    forbid a ["misto"] "místo plnění zde plyne ze sídla zákazníka, u spotřebitele ze sídla dodavatele. Pole vynechte"
    return general customer
  | .service rule =>
    let site ← match ← code a "misto" ["tuzemsko", "jinyStatEU", "tretiZeme"] with
      | "tuzemsko" => pure Territory.domestic
      | "jinyStatEU" => pure .member
      | _ => pure .third
    return place rule customer site

def territoryCode : Territory → String
  | .domestic => "tuzemsko"
  | .member => "jinyStatEU"
  | .third => "tretiZeme"

def supplier (a : InputObj) : Except String Supplier := do
  if !given a "dodavatel" then return .domestic
  match ← code a "dodavatel" ["tuzemsky", "registrovanyVEu", "ostatniNeusazeny"] with
  | "registrovanyVEu" => return .registered
  | "ostatniNeusazeny" => return .unestablished
  | _ => return .domestic

def customer (a : InputObj) : Except String Customer := do
  if !given a "odberatel" then return .domestic
  match ← code a "odberatel" ["tuzemsky", "registrovanyVEu", "neregistrovanyVEu", "mimoEu", "spotrebitel"] with
  | "registrovanyVEu" => return .registered
  | "neregistrovanyVEu" => return .unregistered
  | "mimoEu" => return .third
  | "spotrebitel" => return .consumer
  | _ => return .domestic

/-- Kody statu a delky DIC podle pokynu k souhrnnemu hlaseni 25 5525, vzor 7. Tuzemske DIC do hlaseni nepatri. -/
def vatIdLengths : List (String × List Nat) := [("AT", [9]), ("BE", [10]), ("BG", [9, 10]), ("CY", [9]), ("DE", [9]),
  ("DK", [8]), ("EE", [9]), ("EL", [9]), ("ES", [9]), ("FI", [8]), ("FR", [11]), ("HR", [11]), ("HU", [8]), ("IE", [8, 9]),
  ("IT", [11]), ("LT", [9, 12]), ("LU", [8]), ("LV", [11]), ("MT", [8]), ("NL", [12]), ("PL", [10]), ("PT", [9]),
  ("RO", [2, 3, 4, 5, 6, 7, 8, 9, 10]), ("SE", [12]), ("SI", [8]), ("SK", [10])]

/-- Severni Irsko patri k jinym clenskym statum jen u zbozi. -/
def vatId (a : InputObj) (goods := false) : Except String String := do
  let v ← requiredText a "dic"
  let (state, number) := ((v.take 2).toString, (v.drop 2).toString)
  if state == "XI" && !goods then throw s!"{a.path}.dic: DIČ Severního Irska (XI) patří jen ke zboží, u služeb je to třetí země"
  let some lengths := (("XI", [5, 9, 12]) :: vatIdLengths).lookup state
    | throw s!"{a.path}.dic: začněte kódem jiného členského státu, například DE nebo EL pro Řecko"
  if !lengths.contains number.length ||
      !number.toList.all (fun c => c.isDigit || c.isUpper || (state == "NL" && (c == '+' || c == '*'))) then
    let expected := String.intercalate " nebo " (lengths.map toString)
    throw s!"{a.path}.dic: číslo DIČ pro {state} má {expected} znaků bez mezer"
  return v

/-- Cast ceny s kurzem a cestou k poli, na ktere ukaze chyba. -/
structure Quote where
  path : String
  exchange : Rat
  quoted : Option PlainDate
  internal : Bool

/-- Kurz je povinny az pro castku, kterou je treba prepocitat. Bez meny je doklad v korunach. -/
def quote (a : InputObj) (units : Option Int) : Except String (Option Quote) := do
  match units with
  | none =>
    forbid a quoteKeys "pole patří jen k dokladu s polem mena"
    return some ⟨a.path, 1, none, true⟩
  | some n =>
    if !given a "kurz" then
      forbid a ["denKurzu", "kurzPodlePredpisu"] "doplňte i kurz"
      return none
    return some ⟨a.path, ← exchangeRate a "" n, some (← requiredDate a "denKurzu"), ← flag a "kurzPodlePredpisu"⟩

/-- Sluzba prevedena na casti a skutecne platby v korunach. Kurz a sazbu kazde casti overime, az kdyz vime,
kdo a ke kteremu dni ji priznava. -/
structure Terms where
  service : Service
  payments : List (PlainDate × Rat)
  /-- Zaplacena cast ceny v mene dokladu. -/
  settled : Rat
  currency : Option String
  started : Option PlainDate
  quotes : List (Cause × PlainDate × Option Quote)

/-- Kolik jednotek cizi meny kurz oceni. Doklad v korunach menu neuvadi. -/
def currencyUnits (a : InputObj) : Except String (Option Int) := do
  if !given a "mena" then
    forbid a ["jednotek"] "pole patří jen k dokladu s polem mena"
    return none
  let c ← requiredText a "mena"
  if c.length != 3 || !c.toList.all Char.isUpper || c == "CZK" then
    throw s!"{a.path}.mena: uveďte třípísmenný kód cizí měny, například EUR. Doklad v Kč pole vynechá"
  if given a "jednotek" then some <$> requiredAmount a "jednotek" else pure (some 1)

def paymentKeys := ["datum", "castka", "urcite", "sazba", "castkaKc", "cisloDokladu"] ++ quoteKeys
/-- Uplata bez povinnosti priznat dan danovy doklad nema. -/
def advanceOnly := "číslo dokladu patří jen k určité záloze, ze které vzniká povinnost přiznat daň nebo plnění"

def longKeys := ["zahajeni", "rocniCasti"]
/-- § 21 odst. 8: i tuzemske plneni ma u dlouhe doby konce roku, vypocet je ale sam nerozdeli. -/
def longDomestic := "plnění s českou daní delší než 12 měsíců rozepište na samostatné doklady ke konci každého roku (§ 21 odst. 8)"

private def stepRate (a : InputObj) (taxed : Bool) (fallback : Int) : Except String Int := do
  if !taxed then
    forbid a ["sazba"] "plnění bez české daně sazbu nemá"
    return 0
  if given a "sazba" then requiredAmount a "sazba" else pure fallback

/-- `whole` je den jedine uhrady cele ceny, kterou nakup zapisuje bez seznamu plateb. U sluzby, kterou nikdo
nepriznava, na urcitosti uplaty predem nezalezi. -/
def terms (a : InputObj) (supply : PlainDate) (value : Rat) (taxed declared longAllowed : Bool)
    (whole : Option (PlainDate × Bool) := none) : Except String Terms := do
  let units ← currencyUnits a
  let currency : Option String ← if units.isSome then some <$> requiredText a "mena" else pure none
  let n ← stepRate a taxed 0
  if taxed && !given a "sazba" then throw s!"{a.path}.sazba je povinné"
  let own ← quote a units
  let exchange := (own.map (·.exchange)).getD 1
  let step (date : PlainDate) (value : Rat) (rate : Int) (q : Option Quote) (number : Option String := none) : Step :=
    ⟨date, value, rate, (q.map (·.exchange)).getD 1, number⟩
  let number ← documentNumber a
  let mut advances : List Step := []
  let mut quotes := [(Cause.completion, supply, own)]
  let mut paid : List (PlainDate × Rat) := []
  let mut settled : Rat := 0
  if let some (date, certain) := whole then
    if own.isNone && value != 0 then throw s!"{a.path}.kurz: doplňte kurz ke dni povinnosti přiznat daň"
    if prepaid supply date certain then
      advances := [step date value n own number]
      quotes := (.advance, date, own) :: quotes
    paid := [(date, cents (value * exchange))]
    settled := value
  for p in ← a.entries "platby" paymentKeys do
    let date ← requiredDate p "datum"
    let amount ← requiredMoney p "castka"
    if amount == 0 then throw s!"{p.path}.castka: uveďte kladnou částku"
    let certain ← if declared && day date < day supply then requiredFlag p "urcite" else pure false
    let q ← quote p units
    if units.isNone then forbid p ["castkaKc"] "u dokladu v Kč stačí castka"
    if prepaid supply date certain then
      if q.isNone then throw s!"{p.path}.kurz: doplňte kurz ke dni úplaty předem"
      advances := advances ++ [step date amount (← stepRate p taxed n) q (← documentNumber p)]
      quotes := (.advance, date, q) :: quotes
    else
      forbid p ["sazba"] "sazba je jen pro určitou zálohu"
      forbid p ["cisloDokladu"] advanceOnly
    let crowns ← if given p "castkaKc" then requiredMoney p "castkaKc" else match q with
      | some x => pure (cents (amount * x.exchange))
      | none => throw s!"{p.path}.castkaKc: uveďte platbu v Kč nebo její kurz"
    paid := paid ++ [(date, crowns)]
    settled := settled + amount
  if settled > value then
    throw s!"{a.path}: platby převyšují cenu. Uveďte původně sjednanou cenu a její snížení zapište do oprav"
  let started ← optionalDate a "zahajeni"
  if !longAllowed then forbid a longKeys longDomestic
  if started.any (day supply < day ·) then throw s!"{a.path}.zahajeni: služba začíná až po dokončení"
  let mut yearly : List Step := []
  for p in ← a.entries "rocniCasti" (["rok", "zaklad", "sazba"] ++ quoteKeys) do
    let finish := dayOf (← requiredAmount p "rok") 12 31
    if yearly.any (·.date == finish) then throw s!"{p.path}.rok: rok uveďte jen jednou"
    let q ← quote p units
    if q.isNone then throw s!"{p.path}.kurz: doplňte kurz ke konci roku"
    yearly := yearly ++ [step finish (← requiredMoney p "zaklad") (← stepRate p taxed n) q]
    quotes := (.yearEnd, finish, q) :: quotes
  if !yearly.isEmpty && started.isNone then throw s!"{a.path}.zahajeni: u ročních částí doplňte den zahájení služby"
  let service : Service := { step supply value n own number with advances, yearly }
  return ⟨service, paid, settled, currency, started, quotes⟩

/-- Casti s nenulovou hodnotou podle data. Overi rocni casti dlouhe sluzby, sazbu a den kurzu. -/
def Terms.events (t : Terms) (a : InputObj) (declares : PlainDate → Bool)
    (ends : PlainDate → PlainDate → List PlainDate → List PlainDate) : Except String (List Event) := do
  let all := PrijateSluzby.events declares t.service
  let taxedPayments := (all.filter fun e => e.cause == .advance && e.value != 0).map (·.date)
  let expected := t.started.elim [] fun s => ends s t.service.date taxedPayments
  for d in expected do
    unless t.service.yearly.any (·.date == d) do
      throw s!"{a.path}.rocniCasti: služba delší než 12 měsíců potřebuje část základu k {d}"
  for s in t.service.yearly do
    unless expected.contains s.date do
      throw s!"{a.path}.rocniCasti: k {s.date} se služba za částečně uskutečněnou nepovažuje"
  if all.any (·.value < 0) then
    throw s!"{a.path}: zálohy a roční části převyšují cenu. Uveďte sjednanou cenu a její snížení zapište do oprav"
  let found := (all.filter (·.value != 0)).mergeSort fun x y => day x.date ≤ day y.date
  for e in found do
    -- Ve stejny den muze prijit vic uplat, proto overime kurz kazde z nich.
    let sources := (t.quotes.filter fun (cause, date, _) => cause == e.cause && date == e.date).filterMap (·.2.2)
    if e.rate != 0 && !(rates e.date).contains e.rate then
      let expected := String.intercalate " nebo " ((rates e.date).map toString)
      throw s!"{(sources.head?.map (·.path)).getD a.path}.sazba: očekávám {expected} podle data {e.date}"
    if t.currency.isSome then
      if sources.isEmpty then throw s!"{a.path}.kurz: doplňte kurz ke dni {e.date}"
      for q in sources do
        if q.quoted.any (!validQuote e.date · q.internal) then
          throw (s!"{q.path}.denKurzu: pro {e.date} použijte poslední kurz vyhlášený do tohoto dne. Kurz jiného dne, " ++
            "tedy pevný podle vnitřního předpisu nebo měsíční u měny bez denního kurzu, potvrďte polem kurzPodlePredpisu")
  return found

/-- Cela cena v korunach podle kurzu jednotlivych casti. -/
def eventsTotal (es : List Event) : Amount := sum (es.map (·.amount))

/-- Kdo v jednotlivych dnech priznava dan. Platcovstvi ma pred identifikovanou osobou prednost. -/
structure Identity where
  payer : Option PlainDate
  start : Option PlainDate
  /-- Predchozi nebo dobrovolna registrace ze vstupu, prihlaska uz byla podana. -/
  registered : Bool
  /-- Posledni den platcovstvi pri zruseni registrace. -/
  ended : Option PlainDate := none

/-- Zacatek platcovstvi, ktere v den `d` trva. -/
def Identity.on (i : Identity) (d : PlainDate) : Option PlainDate := standing i.payer i.ended d

def identification (a : InputObj) (payer ended : Option PlainDate) (days : List PlainDate) : Except String Identity := do
  let registered ← optionalDate a "identifikovanaOd"
  if registered.any (active payer ·) then
    throw s!"{a.path}.identifikovanaOd: v tento den už jde o plátce"
  if let some d := identifiedFrom payer none days then
    if registered.any (day d < day ·) then
      throw s!"{a.path}.identifikovanaOd: podle přeshraničních plnění jde o identifikovanou osobu už od {d}"
  return ⟨payer, identifiedFrom payer registered days, registered.isSome, ended⟩

def Identity.json (i : Identity) : List (String × Json) :=
  match i.start with
  | none => []
  | some d =>
    let due := if i.registered then none else some (registrationDeadline d).last
    [("identifikovanaOsoba", Json.mkObj [("od", toJson (toString d)), ("do", dateJson (i.payer.map (·.addDays (-1)))),
      ("prihlaskaDo", dateJson due)])]

def Identity.role (i : Identity) (d : PlainDate) : String :=
  if active i.payer d then "platce" else "identifikovanaOsoba"

def causeCode : Cause → String
  | .advance => "zaloha"
  | .yearEnd => "konecRoku"
  | .completion => "vyuctovani"

def Terms.currencyFields (t : Terms) (value : Rat) : List (String × Json) :=
  t.currency.elim [] fun c => [("mena", toJson c), ("cenaVMene", money value)]

end CzTax.Vat
