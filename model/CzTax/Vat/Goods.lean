import CzTax.Vat.CrossBorder
import CzLaw.Dph.Zbozi.Model
import CzLaw.Dph.JednoSpravniMisto.Model

/-! Cteni zbozi, jehoz preprava zacala nebo skoncila v cizine. Prodej potrebuje misto urceni a dolozenou prepravu, nakup
misto, odkud zbozi putovalo, a u dovozu podklady pro zaklad dane. O dani rozhoduji pravidla v CzLaw. -/

namespace CzTax.Vat

open Lean (Json toJson)
open Std.Time CzLaw.Dph CzLaw.Dph.Tuzemsko CzLaw.Dph.MistoPlneni CzLaw.Dph.PrijateSluzby CzLaw.DanovyRad.Deadlines

def importKeys := ["celniHodnota", "clo", "vedlejsi", "spotrebniDan"]
def arrivalKeys := ["odkud"] ++ importKeys
def dispatchKeys := ["kam", "prepravaDolozena", "vyvezeno"]

def placeOf (a : InputObj) (k : String) : Except String Territory := do
  match ← code a k ["tuzemsko", "jinyStatEU", "tretiZeme"] with
  | "tuzemsko" => return .domestic
  | "jinyStatEU" => return .member
  | _ => return .third

/-- Podminka, kterou evidence jen predpoklada, a pole, kterym ji uzivatel dolozi. -/
def supposed (field text : String) : List (String × Json) := [("predpoklad", toJson text), ("predpokladPole", toJson field)]

/-- Zbozi ma jedinou cast ceny. Dan z uplaty predem vznika jen u zbozi, ktere uz bylo v tuzemsku. -/
def goodsTerms (a : InputObj) (day_ : PlainDate) (value : Rat) (taxed : Bool) (advances := false)
    (whole : Option (PlainDate × Bool) := none) : Except String Terms := do
  forbid a ("misto" :: longKeys) "pole patří jen ke službě"
  if !advances then
    let reason := "ze zálohy na toto zboží se daň ani plnění nepřiznává, pole vynechte"
    forbid a ["urcite"] reason
    for p in ← a.entries "platby" paymentKeys do forbid p ["urcite"] reason
  let result ← terms a day_ value taxed advances false whole
  if value != 0 && result.quotes.any (·.2.2.isNone) then throw s!"{a.path}.kurz: doplňte kurz ke dni {day_}"
  return result

/-- Hodnotu pro limit zname jen z dokladu v evidenci. -/
def underLimit (law : String) : String :=
  s!"Místo plnění počítáme v Česku, protože prodeje na dálku a digitální služby v evidenci nepřesáhly letos ani loni 10 000 EUR ({law}). " ++
    "Zapište všechny za oba roky, nebo dřívější překročení do zdaneniVEuOd."

structure Dispatch where
  exempt : Option Scope
  target : Territory
  location : List (String × Json)

/-- `delivery` je den dodani, podle ktereho se meni limit prodeje na dalku. `foreign` rika, ze je limit prekroceny. -/
def dispatch (a : InputObj) (who : Customer) (delivery : PlainDate) (issued : Option PlainDate) (foreign : Bool) : Except String Dispatch := do
  forbid a ["plneni", "misto"] "u zboží rozhoduje, kam putovalo, zadejte kam"
  if !given a "kam" then throw s!"{a.path}.kam: uveďte, kam zboží putovalo. Předáte-li ho odběrateli v Česku, zadejte tuzemsko"
  let target ← placeOf a "kam"
  if target != .member || who != .registered then
    forbid a ["prepravaDolozena"] "pole patří jen k dodání odběrateli registrovanému v jiném státě EU"
  if target != .third then forbid a ["vyvezeno"] "den výstupu z EU patří jen ke zboží do třetí země"
  let exit ← optionalDate a "vyvezeno"
  let proven ← if target == .member && who == .registered then requiredFlag a "prepravaDolozena" else pure exit.isSome
  let exempt := Zbozi.exemption who target proven
  let assumption := match exempt, target with
    | some .shipped, _ => if issued.isSome then [] else
        supposed "vystaveno" "Dodání přiznáváme k 15. dni následujícího měsíce. Je-li doklad vystavený dřív, doplňte vystaveno."
    | none, .third => supposed "vyvezeno" "Bez dne výstupu zboží z EU počítáme českou daň (§ 66). Po vývozu doplňte vyvezeno."
    | none, .member => if !foreign && (who == .unregistered || who == .consumer) then
        supposed "kam" (if day delivery < day JednoSpravniMisto.since then
          "Místo plnění počítáme v Česku, protože prodeje na dálku nepřesáhly letos ani loni limit státu zákazníka (§ 8). " ++
            "Nad limitem patří daň do státu zákazníka."
          else underLimit "§ 8") else []
    | _, _ => []
  return { exempt, target, location := [("odberatel", a.field "odberatel" "tuzemsky"), ("kam", toJson (territoryCode target))] ++ assumption }

/-- Zbozi od dodavatele neusazeneho v tuzemsku. -/
structure Arrival where
  scope : Option Scope
  origin : Territory
  place : Territory
  /-- Den porizeni nebo propusteni do volneho obehu. -/
  day : PlainDate
  terms : Terms
  /-- § 6g: den, ke kteremu porizeni udela z neplatce identifikovanou osobu. -/
  status : Option PlainDate := none
  /-- Porizovaci cena dovozu a dan z nej. Zaklad dane se od ceny lisi. -/
  cost : Option Amount := none
  details : List (String × Json)

/-- Den a hodnota porizeni bez dane pro limit neplatce. -/
private def acquisition (a : InputObj) : Except String (Option (PlainDate × Rat)) := do
  if (← supplier a) != .registered then return none
  -- Chybejici pole ohlasi az cteni nakupu.
  if !given a "plneni" || !given a "odkud" then return none
  let .goods ← subject a | return none
  if (← placeOf a "odkud") != .member then return none
  let value ← requiredMoney a "zaklad"
  let some q ← quote a (← currencyUnits a)
    | throw s!"{a.path}.kurz: doplňte kurz ke dni pořízení"
  return some (← requiredDate a "datum", cents (value * q.exchange))

/-- § 2a a § 2b: od ktereho dne dani podleha kazde porizeni neplatce. -/
def acquisitionsFrom (a : InputObj) (year : Int) (purchases : List InputObj) : Except String (Option PlainDate) := do
  let known ← optionalDate a "porizeniZboziOd"
  if known.any fun d => d.year.toInt < year - 1 || year < d.year.toInt then
    throw s!"{a.path}.porizeniZboziOd: překročený limit i vlastní volba platí do konce dalšího roku, zadejte den z let {year - 1} a {year}"
  return Zbozi.taxableFrom year known ((← purchases.mapM acquisition).filterMap id)

private def withoutRate (a : InputObj) : InputObj := { a with fields := a.fields.erase "sazba" }

/-- Uhrada cele ceny jednou castkou. -/
private def wholeDay (a : InputObj) (certain : PlainDate → Except String Bool) : Except String (Option (PlainDate × Bool)) := do
  let some paid ← optionalDate a "zaplaceno" | return none
  if given a "platby" then throw s!"{a.path}.platby: zadejte jen zaplaceno, nebo seznam plateb"
  return some (paid, ← certain paid)

/-- § 23 a § 38: platce prizna dan z dovozu sam, ostatnim ji vymeri celni urad.
-- MODEL: [vat.import] den propusteni povazujeme i za den zaplaceni cla, spotrebni dane a dane neplatce. Rozhodnuti o propusteni
-- je danovym dokladem ode dne propusteni. Rezim zbozi nizke hodnoty a osvobozeni dovozu podle § 71 az 71g evidence nezna. -/
private def imported (payer : Option PlainDate) (a : InputObj) (released : PlainDate) (value : Rat) : Except String Arrival := do
  let rate ← rate released a
  let price ← goodsTerms (withoutRate a) released value false (whole := ← wholeDay a fun _ => pure false)
  let paid := eventsTotal (← price.events a (fun _ => false) (fun _ _ _ => []))
  let customs : Zbozi.Import := { customs := ← requiredMoney a "celniHodnota", duty := ← centAmount a "clo"
                                  costs := ← centAmount a "vedlejsi", excise := ← centAmount a "spotrebniDan" }
  let own := active payer released
  if own && given a "dan" && (← centAmount a "dan") != 0 then
    throw s!"{a.path}.dan: plátce přiznává daň z dovozu sám a spočítáme ji z celní hodnoty. Pole vynechte"
  let step : Step := { date := released, value := customs.base, rate, number := price.service.number }
  let tax ← if own || !given a "dan" then pure step.amount.tax else requiredMoney a "dan"
  let office := customs.duty + customs.excise + if own then 0 else tax
  let terms : Terms := { service := { step with }, currency := none, started := none, settled := price.settled
                         payments := price.payments ++ if office == 0 then [] else [(released, office)]
                         quotes := [(.completion, released, some ⟨a.path, 1, none, true⟩)] }
  let details := [("dovoz", Json.mkObj ([("cena", money paid.base), ("celniHodnota", money customs.customs), ("clo", money customs.duty),
    ("vedlejsi", money customs.costs), ("spotrebniDan", money customs.excise), ("zaklad", money customs.base),
    ("vymeruje", toJson (if own then "platce" else "celniUrad"))] ++ price.currencyFields price.service.value))]
  return { scope := if own then some .imported else none, origin := .third, place := .domestic, day := released, terms
           cost := some ⟨paid.base + customs.duty + customs.excise, tax⟩, details }

/-- Porizeni z jineho clenskeho statu, dovoz nebo dodani zbozi, ktere uz v tuzemsku bylo. `since` je den, od ktereho
porizeni neplatce podleha dani, `identified` den, od ktereho je identifikovanou osobou. -/
def arrival (payer identified since : Option PlainDate) (from_ : Supplier) (a : InputObj) : Except String Arrival := do
  if !given a "odkud" then throw s!"{a.path}.odkud: uveďte, kde zboží bylo, když jeho přeprava začala"
  let origin ← placeOf a "odkud"
  let supply ← requiredDate a "datum"
  let value ← requiredMoney a "zaklad"
  let base : List (String × Json) := [("odkud", toJson (territoryCode origin))]
  if origin == .third then
    let x ← imported payer a supply value
    return { x with details := base ++ x.details }
  forbid a importKeys "pole patří jen k dovozu ze třetí země"
  let foreign ← centAmount a "dan"
  let scope := (Zbozi.scope from_ origin).filter fun s => s != .acquired || Zbozi.taxedAcquisition payer since supply
  if scope.isSome && foreign != 0 then
    throw s!"{a.path}.dan: daň z tohoto zboží přiznává příjemce. Pokud ji účtoval dodavatel, vyžádejte si opravený doklad"
  match scope with
  | some .acquired =>
    let issued ← optionalDate a "vystaveno"
    let terms ← goodsTerms a (Zbozi.acquiredOn payer identified supply issued) value true (whole := ← wholeDay a fun _ => pure false)
    let assumption := if issued.isSome then [] else
      supposed "vystaveno" "Daň přiznáváme k 15. dni následujícího měsíce. Je-li doklad vystavený dřív, doplňte vystaveno."
    return { scope, origin, place := .domestic, day := supply, terms, status := if value == 0 then none else some supply, details := base ++ assumption }
  | some s =>
    if !active payer supply then
      throw (s!"{a.path}.odkud: ze zboží, které už v Česku bylo, přiznává daň jen plátce. Neplátci ji účtuje dodavatel " ++
        "registrovaný v Česku, toho zadejte jako tuzemského")
    let terms ← goodsTerms a supply value true (advances := true)
      (whole := ← wholeDay a fun paid => if day paid < day supply then requiredFlag a "urcite" else flag a "urcite")
    return { scope := some s, origin, place := .domestic, day := supply, terms, details := base }
  | none =>
    -- Zda neplatce sazbu potrebuje, urci az limit, proto ji u zbozi od registrovaneho dodavatele neodmitame.
    let bare := if from_ == .registered then withoutRate a else a
    let terms ← goodsTerms bare supply (value + foreign) false (whole := ← wholeDay a fun _ => pure false)
    let assumption := if from_ != .registered then [] else
      supposed "odkud" ("Pořízení z EU do 326 000 Kč za rok neplátce nedaní (§ 2a). Zapište do nákupů všechno zboží z EU za " ++
        "letošek i loňsko, dřívější překročení do porizeniZboziOd.")
    return { scope := none, origin, place := if from_ == .registered then .domestic else .member, day := supply, terms, details := base ++ assumption }

end CzTax.Vat
