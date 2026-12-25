import CzTax.Vat.Goods

/-! Zbozi na dalku a digitalni sluzby spotrebitelum v Evropske unii. O tom, zda patri dan do Ceska nebo do statu
zakaznika, rozhoduje soucet vsech techto prodeju. Prodeje proto projdeme spolecne jeste pred ctenim jednotlivych dokladu. -/

namespace CzTax.Vat

open Lean (Json toJson)
open Std.Time CzLaw.Dph CzLaw.Dph.Tuzemsko CzLaw.Dph.MistoPlneni CzLaw.Dph.PrijateSluzby

def remoteKeys := ["stat", "zahranicniSazba"]

/-- Prodej, pro ktery plati spolecny limit. Chybejici pole ohlasi az cteni dokladu.
-- MODEL: [vat.distance-goods] prodavajici sidli jen v Cesku a zbozi odesila odtud. Novy dopravni prostredek, zbozi s montazi a
-- pouzite zbozi, umelecka dila a starozitnosti ve zvlastnim rezimu sem nepatri (§ 8 odst. 6), evidence je nerozezna. -/
def limited (a : InputObj) : Bool :=
  let text (k : String) := match a.fields.get? k with
    | some (.str s) => s.trimAscii.toString
    | _ => ""
  match text "druh", text "odberatel" with
  | "zbozi", "spotrebitel" | "zbozi", "neregistrovanyVEu" => text "kam" == "jinyStatEU"
  | "sluzba", "spotrebitel" => text "plneni" == "digitalniSluzba" && text "misto" == "jinyStatEU"
  | _, _ => false

/-- Podklad prodeje pro limit. -/
structure Remote where
  id : String
  date : PlainDate
  /-- Cela cena v eurech podle kurzu pro limit. -/
  value : Rat
  /-- Sazba dane obsazene v cene. U ceny bez dane nula. -/
  included : Rat

/-- § 8 odst. 2 pism. c): hodnota bez dane.
-- MODEL: [vat.distance-net] z ceny platce s dani vyjmeme sazbu z pole sazba, bez ni zahranicni sazbu. U neplatce je hodnotou cela
-- cena, protoze pod limitem zadnou dan neprizna. -/
def Remote.net (r : Remote) (payer : Bool) : Rat := if payer then r.value * 100 / (100 + r.included) else r.value

def remote (a : InputObj) : Except String Remote := do
  let date ← requiredDate a "datum"
  let total := (← requiredMoney a "cena") + (← centAmount a "vedlejsi") - (← centAmount a "sleva")
  let euro ← if given a "mena" then (· == "EUR") <$> requiredText a "mena" else pure false
  let some q ← quote a (← currencyUnits a) | throw s!"{a.path}.kurz: doplňte kurz ke dni plnění"
  let included ← if !(← requiredFlag a "sDani") then pure 0
    else if given a "sazba" then (fun (n : Int) => (n : Rat)) <$> requiredAmount a "sazba"
    else if given a "zahranicniSazba" then percentage a "zahranicniSazba"
    else throw s!"{a.path}.sazba: u ceny s daní doplňte sazbu, která je v ní obsažená"
  return { id := ← requiredText a "id", date, value := JednoSpravniMisto.limitValue euro (if euro then total else total * q.exchange), included }

/-- Prodeje pro limit podle dne a den, od ktereho plati drivejsi prekroceni nebo vlastni volba.
-- MODEL: [vat.distance-order] prodeje z tehoz dne bereme v poradi, v jakem jsou zapsane. Cas plneni evidence nezna. -/
structure Limit where
  chosen : Option PlainDate := none
  sales : List Remote := []

def limit (a : InputObj) (year : Int) (entries : List InputObj) : Except String Limit := do
  let chosen ← optionalDate a "zdaneniVEuOd"
  if chosen.any fun d => day d < day JednoSpravniMisto.since || year < d.year.toInt then
    throw s!"{a.path}.zdaneniVEuOd: zadejte den od {JednoSpravniMisto.since} do konce roku {year}"
  let sales ← (entries.filter limited).mapM remote
  return { chosen, sales := sales.mergeSort fun x y => day x.date ≤ day y.date }

/-- Kazdy prodej s hodnotou bez dane a s tim, zda patri do statu zakaznika. `payer` rika, kdy uz jde o platce. -/
def Limit.placed (l : Limit) (payer : PlainDate → Bool) : List (Remote × Rat × Bool) :=
  let valued := l.sales.map fun r => (r, r.net (payer r.date))
  let year := (l.sales.head?.map (·.date.year.toInt)).getD 0
  (valued.zip (JednoSpravniMisto.destinations l.chosen { year } (valued.map fun (r, v) => (r.date, v)))).map
    fun ((r, v), foreign) => (r, v, foreign)

/-- Doklad v cizi mene, ze ktereho se priznava ceska dan. -/
structure Quoted where
  currency : String
  /-- Cena a uhrady v mene dokladu, uhrady prepoctene kurzem dokladu. -/
  value : Rat
  paid : Rat
  quote : Quote

/-- Prodej tak, jak vstoupi do vypoctu. -/
structure Entry where
  source : InputObj
  /-- Zbozi nebo digitalni sluzba, jejiz misto je ve statu zakaznika. -/
  foreign : Bool := false
  quoted : Option Quoted := none

private def payments (a : InputObj) (f : InputObj → Except String InputObj) : Except String InputObj := do
  if !given a "platby" then return a
  let rows ← (← a.entries "platby" paymentKeys).mapM fun p => do return Json.mkObj (← f p).fields.toList
  return { a with fields := a.fields.insert "platby" (toJson rows) }

private def without (a : InputObj) (keys : List String) : InputObj := { a with fields := keys.foldl (·.erase ·) a.fields }

/-- § 4 odst. 8: ceskou dan z dokladu v cizi mene pocitame z castek prepoctenych na koruny. -/
private def inCrowns (a : InputObj) : Except String Entry := do
  let units ← currencyUnits a
  let some q ← quote a units | throw s!"{a.path}.kurz: doplňte kurz ke dni povinnosti přiznat daň"
  let mut fields := a.fields
  let mut value : Rat := 0
  for (k, sign) in [("cena", (1 : Rat)), ("vedlejsi", 1), ("sleva", -1)] do
    if given a k then
      let x ← centAmount a k
      value := value + sign * x
      fields := fields.insert k (money (cents (x * q.exchange)))
  let paid := (← (← a.entries "platby" paymentKeys).mapM (requiredMoney · "castka")).sum
  let source ← payments { a with fields } fun p => do
    let amount ← requiredMoney p "castka"
    let own ← quote p units
    let certain := (← flag p "urcite") && own.isSome
    if (← flag p "urcite") && own.isNone then throw s!"{p.path}.kurz: doplňte kurz ke dni úplaty předem"
    if certain then
      forbid p ["castkaKc"] "u určité zálohy rozhoduje kurz, pole vynechte"
      let date ← requiredDate p "datum"
      if own.any fun x => x.quoted.any (!validQuote date · x.internal) then
        throw s!"{p.path}.denKurzu: pro {date} použijte poslední kurz vyhlášený do tohoto dne"
    let crowns ← if given p "castkaKc" then requiredMoney p "castkaKc" else match own with
      | some x => pure (cents (amount * x.exchange))
      | none => throw s!"{p.path}.castkaKc: uveďte platbu v Kč nebo její kurz"
    return { without p ("castkaKc" :: quoteKeys) with fields := (without p ("castkaKc" :: quoteKeys)).fields.insert "castka" (money crowns) }
  return { source := without source (["mena", "jednotek"] ++ quoteKeys)
           quoted := some { currency := ← requiredText a "mena", value, paid := cents (paid * q.exchange), quote := q } }

/-- Pole pro druhou moznost, tedy ceskou sazbu nad limitem nebo cizi sazbu pod nim, vypocet jen vynecha. Prodavajici totiz
predem nemusi vedet, ktera z nich plati. -/
def entry (a : InputObj) (foreign : Bool) : Except String Entry := do
  if !limited a then return { source := a }
  if foreign then
    let goods := (← requiredText a "druh") == "zbozi"
    let source ← payments (without a ("sazba" :: if goods then ["urcite"] else [])) fun p =>
      pure (without p ("sazba" :: if goods then ["urcite", "cisloDokladu"] else []))
    return { source, foreign }
  if (← requiredText a "druh") == "sluzba" && day (← requiredDate a "datum") < day JednoSpravniMisto.since then
    throw s!"{a.path}.datum: digitální služby do jiného státu EU evidence počítá až od {JednoSpravniMisto.since}"
  if given a "mena" then inCrowns a else return { source := a }

/-- Stat zakaznika a sazba dane, kterou v nem prodavajici prizna.
-- MODEL: [vat.foreign-rate] sazbu cizi dane doklada vstup. Pravidla ciziho statu, osvobozeni ani jeho zaokrouhleni evidence nezna. -/
structure Destination where
  state : String
  rate : Rat
  goods : Bool
  deriving BEq

/-- Zaklad z ceny s dani v mene dokladu. -/
def Destination.net (d : Destination) (gross : Rat) : Rat := cents (gross * 100 / (100 + d.rate))
def Destination.gross (d : Destination) (net : Rat) : Rat := cents (net * (100 + d.rate) / 100)

/-- Bez dane u prodeje zbozi ani digitalni sluzby zustat nemuze, u ostatnich sluzeb spotrebiteli jen upozornime. -/
def destination (a : InputObj) (rule : Rule) (selected : Bool) : Except String (Option Destination) := do
  if !selected then
    forbid a remoteKeys "pole patří jen k prodeji spotřebiteli do jiného státu EU"
    return none
  let goods := rule == .distance
  let required := goods || rule == .digital
  if !required && !remoteKeys.any (given a) then return none
  for k in remoteKeys do
    if !given a k then
      throw (s!"{a.path}.{k}: doplňte. " ++ if required then "Prodeje do EU přesáhly 10 000 EUR za rok nebo platí vlastní volba, " ++
        "daň proto patří do státu zákazníka" else "Pole stat a zahranicniSazba patří k sobě")
  let state ← requiredText a "stat"
  if !(vatIdLengths.any (·.1 == state) || (goods && state == "XI")) then
    throw s!"{a.path}.stat: uveďte kód jiného členského státu, například DE nebo EL pro Řecko"
  return some { state, rate := ← percentage a "zahranicniSazba", goods }

/-- Cast ceny v mene dokladu, ze ktere vznikla dan ve state zakaznika. -/
structure Share where
  date : PlainDate
  base : Rat
  tax : Rat

/-- Uplaty z tehoz dne patri do stejneho obdobi, proto je secteme. -/
def shares (parts : List Share) : List Share :=
  (parts.map (·.date)).eraseDups.map fun d =>
    let own := parts.filter (·.date == d)
    ⟨d, (own.map (·.base)).sum, (own.map (·.tax)).sum⟩

/-- Snizeni zakladu odecteme od posledni casti ceny, zvyseni k ni pricteme. `parts` jsou zbyvajici casti od posledni.
-- MODEL: [vat.oss-share] u sluzby se zalohou v jinem ctvrtleti zakon poradi neurcuje. -/
def change (d : Destination) (value : Rat) (decrease : Bool) : List Share → List Share
  | [] => []
  | s :: rest =>
    if !decrease then [⟨s.date, value, cents (value * d.rate / 100)⟩]
    else if value ≤ 0 then []
    else if s.base ≤ value then ⟨s.date, -s.base, -s.tax⟩ :: change d (value - s.base) true rest
    else [⟨s.date, -value, -cents (value * d.rate / 100)⟩]

end CzTax.Vat
