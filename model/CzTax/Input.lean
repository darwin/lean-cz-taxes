import Lean.Data.Json
import Lean.Data.EditDistance
import Std.Time.Format
import CzLaw
import CzFixes
import CzTax.Format

/-! Cteni typu, castek, prijmu a osobnich udaju z JSON. -/

namespace CzTax

open Lean CzLaw.Zdp.Dpfo

/-- Objekt varianty spolu s cestou pro diagnostiku. -/
structure InputObj where
  path : String
  fields : Std.TreeMap.Raw String Json compare

/-- Navrh vybirame jen mezi klici konkretniho objektu. Pri shode vzdalenosti nehadame. -/
def keyHint (key : String) (keys : List String) (aliases : List (String × String)) : String := Id.run do
  let cutoff := if key.length < 5 then 1 else 2
  let mut best := cutoff + 1
  let mut found : Option String := none
  let candidates := if aliases.isEmpty then keys else
    (keys ++ aliases.flatMap fun (old, name) => [old, name]).eraseDups
  for candidate in candidates do
    let some distance := EditDistance.levenshtein key candidate cutoff | continue
    let name := (aliases.lookup candidate).getD candidate
    if distance < best then
      best := distance
      found := some name
    else if distance == best && found != some name then
      found := none
  return (found.map fun k => s!". Možná jste mysleli `{k}`.").getD ""

def inputObj (path : String) (value : Json) (keys : List String) (aliases : List (String × String) := []) :
    Except String InputObj := do
  let .ok fields := value.getObj? | throw s!"{path} musí být objekt"
  let errors := fields.toList.filterMap fun (key, _) =>
    if keys.contains key then none else some s!"{path}.{key}: neznámý klíč{keyHint key keys aliases}"
  unless errors.isEmpty do throw (String.intercalate "\n" errors)
  return ⟨path, fields⟩

def InputObj.field (o : InputObj) (key : String) (fallback : Json) : Json :=
  (o.fields.get? key).getD fallback

def InputObj.object (o : InputObj) (key : String) (keys : List String) (aliases : List (String × String) := []) :
    Except String InputObj :=
  inputObj (o.path ++ "." ++ key) (o.field key (Json.mkObj [])) keys aliases

/-- Hodnota cisla `m · 10^(-e)`, je-li cela. Postupuje po cislicich: JSON zaporny exponent
neomezuje, takze mocninu `10^e` nelze pocitat. -/
def wholeValue (m : Int) : Nat → Option Int
  | 0 => some m
  | e + 1 => if m == 0 then some 0 else if m % 10 == 0 then wholeValue (m / 10) e else none

/-- Nezaporne cele cislo v libovolnem zapisu JSON se stejnou hodnotou (`1000`, `1000.0`, `1e3`). -/
def natValue : Json → Option Nat
  | .num n => do
    let i ← wholeValue n.mantissa n.exponent
    if 0 ≤ i then some i.toNat else none
  | _ => none

def num (o : InputObj) (key : String) : Except String Int := do
  let some i := natValue (o.field key (toJson (0 : Nat)))
    | throw s!"{o.path}.{key} musí být nezáporné celé číslo (částky v celých Kč)"
  return i

def flag (o : InputObj) (key : String) : Except String Bool := do
  let .bool b := o.field key (.bool false) | throw s!"{o.path}.{key} musí být true/false"
  return b

def expMode (o : InputObj) (key : String) : Except String ExpenseMode :=
  match o.field key (.str "pausal") with
  | .str "pausal" => pure .flat
  | .str "skutecne" => pure .actual
  | _ => throw s!"{o.path}.{key} musí být pausal nebo skutecne"

def optionalAmount (o : InputObj) (key : String) : Except String (Option Int) :=
  if (o.fields.get? key).isSome then some <$> num o key else pure none

def requiredAmount (o : InputObj) (key : String) : Except String Int := do
  let some amount ← optionalAmount o key | throw s!"{o.path}.{key} je povinné"
  return amount

/-- § 8 odst. 2, 5 a 6: souvisejici uhrady se prirazuji k jednotlivym prijmum. -/
def parseCapital (j : InputObj) : Except String Capital := do
  let c ← j.object "kapital" ["ostatni", "urokyPodnikatelskehoUctu", "zapujcky", "splaceni", "zahranicniPlneni"]
  let payments (key received cost : String) : Except String (List CapitalPayment) := do
    let .arr a := c.field key (.arr #[]) | throw s!"{c.path}.{key} musí být seznam"
    a.toList.zipIdx.mapM fun (v, i) => do
      let item ← inputObj s!"{c.path}.{key}[{i}]" v [received, cost]
      return { received := ← requiredAmount item received, deduction := ← requiredAmount item cost }
  return {
    other := ← num c "ostatni", businessInterest := ← num c "urokyPodnikatelskehoUctu"
    loans := ← payments "zapujcky" "uroky" "zaplaceneUroky"
    redemptions := ← payments "splaceni" "vyplaceno" "nabyvaciCena"
    benefits := ← payments "zahranicniPlneni" "vyplaceno" "snizeni" }

/-- Zpusob vydaju a jejich skutecna vyse. Pri volbe `skutecne` je castka povinna, aby jeji
opomenuti neznamenalo nulove vydaje. -/
def expenses (o : InputObj) : Except String (ExpenseMode × Int) := do
  let mode ← expMode o "vydaje"
  if mode == .actual && (o.fields.get? "skutecneVydaje").isNone then
    throw s!"{o.path}.skutecneVydaje je povinné při volbě skutecne"
  return (mode, ← num o "skutecneVydaje")

/-- Nezaporne cislo s nejvyse dvema nenulovymi desetinnymi misty. -/
private def hundredths (o : InputObj) (key unit finest : String) : Except String Rat := do
  let .num n := o.field key (toJson (0 : Nat)) | throw s!"{o.path}.{key} musí být {unit}"
  let some units := wholeValue (n.mantissa * 100) n.exponent
    | throw s!"{o.path}.{key} vyžaduje přesnost nejvýše na {finest}"
  if units < 0 then throw s!"{o.path}.{key} musí být nezáporné"
  return (units : Rat) / 100

/-- Presna castka v Kc na halere. -/
def centAmount (o : InputObj) (key : String) : Except String Rat :=
  hundredths o key "částka v Kč" "haléře"

/-- Doba v hodinach na setiny. -/
def requiredHours (o : InputObj) (key : String) : Except String Rat := do
  if (o.fields.get? key).isNone then throw s!"{o.path}.{key}: chybí počet hodin"
  hundredths o key "počet hodin" "setiny hodiny"

/-- Podil nebo sazba v procentech na setiny, nejvyse 100 %. -/
def percentage (o : InputObj) (key : String) : Except String Rat := do
  let value ← hundredths o key "číslo v procentech" "setiny procenta"
  if value > 100 then throw s!"{o.path}.{key}: očekávám 0 až 100 %"
  return value

/-- Castka v Kc jako cislo JSON, halere na dve desetinna mista. -/
def amountJson (x : Rat) : Json :=
  if x.den == 1 then toJson x.num else .num ⟨(x * 100).floor, 2⟩

/-- Za limitem smi byt jen nuly. Mocninu deseti omezime i pro velky exponent na vstupu. -/
def preciseAmount (a : InputObj) (key : String) (places : Nat) (signed := false) : Except String Rat := do
  let .num n := a.field key .null | throw s!"{a.path}.{key}: chybí číslo"
  let some units := wholeValue n.mantissa (n.exponent - places)
    | throw s!"{a.path}.{key}: počet desetinných míst nesmí překročit {places}"
  if !signed && units < 0 then throw s!"{a.path}.{key}: očekávám nezápornou částku"
  return (units : Rat) / (10 ^ min n.exponent places : Nat)

/-- Kurz za jednotku meny, popripade s kotaci za vice jednotek. -/
def exchangeRate (a : InputObj) (currency : String) (units : Int := 1) : Except String Rat := do
  if units ≤ 0 then throw s!"{a.path}.jednotek: očekávám kladný počet jednotek"
  let rate ← preciseAmount a "kurz" 6
  if rate ≤ 0 || (currency == "CZK" && (rate != 1 || units != 1)) then
    throw s!"{a.path}.kurz: neplatný kurz"
  return rate / units

def checkConversion (path : String) (value : Rat) (confirmed : Int) : Except String Unit := do
  if confirmed != value.floor && confirmed != value.ceil then throw s!"{path}: částka neodpovídá kurzu"

/-- Pole bez hodnoty odlisime od hodnoty v jinem tvaru. -/
private def unexpected (o : InputObj) (key expected : String) : String :=
  s!"{o.path}.{key}" ++ (if (o.fields.get? key).isNone then ": chybí " else " musí být ") ++ expected

/-- Drivejsi rok je preklep. Datum 0207-01-02 by jinak dolozilo dobu drzby a prijem by zustal osvobozeny. -/
def requiredDate (a : InputObj) (key : String) : Except String Std.Time.PlainDate := do
  let .str text := a.field key .null | throw (unexpected a key "datum RRRR-MM-DD")
  let d ← Std.Time.PlainDate.fromLeanDateString text |>.mapError fun _ => s!"{a.path}.{key}: neplatné datum, očekávám RRRR-MM-DD"
  if d.year.toInt < 1900 then throw s!"{a.path}.{key}: očekávám rok od 1900"
  return d

/-- § 4 odst. 1 pism. a) a b): datovane prodeje nemovitych veci z `ostatni.nemovitosti`. -/
def parsePropertySales (p : Params) (j : InputObj) : Except String (List PropertySale) := do
  let some data := (j.fields.get? "ostatni").bind (·.getObjVal? "nemovitosti" |>.toOption) | return []
  let .arr entries := data | throw s!"{j.path}.ostatni.nemovitosti musí být seznam"
  entries.toList.zipIdx.mapM fun (value, i) => do
    let a ← inputObj s!"{j.path}.ostatni.nemovitosti[{i}]" value
      ["nabyti", "prodej", "cena", "nabyvaciCena", "vydaje", "bydlisteOd", "bytovaPotreba"]
    let acquired ← requiredDate a "nabyti"
    let sold ← requiredDate a "prodej"
    if sold.toEpochDay.val < acquired.toEpochDay.val || sold.year.toInt != (p.year : Int) then throw s!"{a.path}: neplatné období prodeje"
    for key in ["cena", "nabyvaciCena"] do
      if (a.fields.get? key).isNone then throw s!"{a.path}.{key} je povinné"
    let residenceSince ← if (a.fields.get? "bydlisteOd").isNone then pure none else do
      let since ← requiredDate a "bydlisteOd"
      if sold.toEpochDay.val < since.toEpochDay.val then throw s!"{a.path}.bydlisteOd nesmí být po dni prodeje"
      pure (some since)
    return { acquired, sold, proceeds := ← centAmount a "cena", purchase := ← centAmount a "nabyvaciCena",
             expenses := ← centAmount a "vydaje", residenceSince, housingNeed := ← flag a "bytovaPotreba" }

def parseShareSales (p : Params) (o : InputObj) (data : Json) : Except String HoldingGroup := do
  let .arr entries := data | throw s!"{o.path}.akcie musí být seznam"
  for key in ["cpPrijmy", "cpNaklady", "cpUhrn", "cpBezTestu", "cpNakladyBezTestu", "cpNakladyCasovyTest"] do
    if (o.fields.get? key).isSome then throw s!"{o.path}.{key} nelze kombinovat se seznamem akcie"
  let sales ← entries.toList.zipIdx.mapM fun (value, i) => do
    let a ← inputObj s!"{o.path}.akcie[{i}]" value ["nabyti", "prevod", "trzba", "porizovaciCena", "vydaje", "trzniHodnota2024"]
    let acquired ← requiredDate a "nabyti"
    let transferred ← requiredDate a "prevod"
    if transferred.toEpochDay.val < acquired.toEpochDay.val || transferred.year.toInt != (p.year : Int) then throw s!"{a.path}: neplatné období převodu"
    for key in ["trzba", "porizovaciCena"] do
      if (a.fields.get? key).isNone then throw s!"{a.path}.{key} je povinné"
    let sale : ShareSale := {
      acquired, transferred, proceeds := ← centAmount a "trzba",
      purchase := ← centAmount a "porizovaciCena", expenses := ← centAmount a "vydaje" }
    if (a.fields.get? "trzniHodnota2024").isSome then
      if p.period != .tax2025 || !sale.longHeld then throw s!"{a.path}.trzniHodnota2024 vyžaduje dlouhodobý převod v roce 2025"
      return { sale with marketValue2024 := some (← centAmount a "trzniHodnota2024") }
    return sale
  return shareSalesGroup p sales

def parseInterests (p : Params) (o : InputObj) : Except String HoldingGroup := do
  let .arr entries := o.field "podily" (.arr #[]) | throw s!"{o.path}.podily musí být seznam"
  let sales ← entries.toList.zipIdx.mapM fun (value, i) => do
    let a ← inputObj s!"{o.path}.podily[{i}]" value
      ["nabyti", "prevod", "cena", "prijato", "nabyvaciCena", "trzniHodnota2024", "trzniHodnotaPriPrevodu"]
    let acquired ← requiredDate a "nabyti"
    let transferred ← requiredDate a "prevod"
    if transferred.toEpochDay.val < acquired.toEpochDay.val || transferred.year.toInt > (p.year : Int) then
      throw s!"{a.path}: neplatné období převodu"
    for key in ["cena", "nabyvaciCena"] do
      if (a.fields.get? key).isNone then throw s!"{a.path}.{key} je povinné"
    let price ← centAmount a "cena"
    let received ← if (a.fields.get? "prijato").isSome then centAmount a "prijato" else pure price
    if received ≤ 0 || price < received then throw s!"{a.path}.prijato musí být kladné a nejvýše cena"
    let sale : InterestSale := { acquired, transferred, price, received, purchase := ← centAmount a "nabyvaciCena" }
    if !sale.longHeld && received != price then throw s!"{a.path}: splátky vyžadují dlouhodobý podíl"
    let early := transferred.toEpochDay.val < (Std.Time.PlainDate.ofYearMonthDayClip 2024 12 31).toEpochDay.val
    let key := if early then "trzniHodnotaPriPrevodu" else "trzniHodnota2024"
    for k in ["trzniHodnota2024", "trzniHodnotaPriPrevodu"] do
      if (a.fields.get? k).isSome && (k != key || p.period != .tax2025 || !sale.longHeld) then
        throw s!"{a.path}.{k}: ocenění neodpovídá datu převodu, době držby nebo roku příjmu"
    if (a.fields.get? key).isSome then return { sale with valuation := some (← centAmount a key) }
    return sale
  return interestSalesGroup p sales

def parseHeldCrypto (p : Params) (o : InputObj) (short : Transfers) : Except String HoldingGroup := do
  let data := o.field "kryptoCasovyTest" (.arr #[])
  let .arr entries := data | throw s!"{o.path}.kryptoCasovyTest musí být seznam"
  let held ← entries.toList.zipIdx.mapM fun (value, i) => do
    let a ← inputObj s!"{o.path}.kryptoCasovyTest[{i}]" value ["prijmy", "naklady"]
    for key in ["prijmy", "naklady"] do
      if (a.fields.get? key).isNone then throw s!"{a.path}.{key} je povinné"
    return { proceeds := ← centAmount a "prijmy", cost := ← centAmount a "naklady" : HeldCrypto }
  let group := cryptoGroup short held
  if let some total := short.annualTotal then
    let longHeld := total - short.proceeds
    if longHeld < group.heldProceeds then
      throw s!"{o.path}.kryptoUhrn je menší než úhrn zadaných převodů"
    -- V roce 2025 se strop sdili i s cennymi papiry.
    if group.heldProceeds < longHeld && (p.period.year ≤ 2025 || cryptoTaxableShare longHeld > 0) then
      throw s!"{o.path}.kryptoCasovyTest musí zachytit dlouhodobé převody zahrnuté v kryptoUhrn včetně nákladů"
  return group

def parseTransfers (p : Params) (o : InputObj) (prefixKey : String) : Except String HoldingGroup := do
  if prefixKey == "cp" then
    if let some data := o.fields.get? "akcie" then return ← parseShareSales p o data
  if prefixKey == "krypto" then
    if let some data := o.fields.get? "kryptoPrevody" then
      let .arr entries := data | throw s!"{o.path}.kryptoPrevody musí být seznam"
      for key in ["kryptoPrijmy", "kryptoNaklady", "kryptoUhrn", "kryptoCasovyTest"] do
        if (o.fields.get? key).isSome then throw s!"{o.path}.{key} nelze kombinovat s kryptoPrevody"
      let mut group : HoldingGroup := { ordinary := {
        excludedProceeds := ← centAmount o "kryptoBezTestu", excludedCost := ← centAmount o "kryptoNakladyBezTestu" } }
      for (value, i) in entries.toList.zipIdx do
        let a ← inputObj s!"{o.path}.kryptoPrevody[{i}]" value ["prevod", "prijmy", "naklady", "casovyTest"]
        let date ← requiredDate a "prevod"
        if date.year.toInt != (p.year : Int) then throw s!"{a.path}.prevod patří do jiného roku"
        if (a.fields.get? "prijmy").isNone then throw s!"{a.path}.prijmy je povinné"
        group := group.addCrypto date (← flag a "casovyTest") (← centAmount a "prijmy") (← centAmount a "naklady")
      return group
  let amount (key : String) : Except String Rat :=
    if prefixKey == "cp" then centAmount o key else (fun n => (n : Rat)) <$> num o key
  let proceeds ← amount (prefixKey ++ "Prijmy")
  let key := prefixKey ++ "Uhrn"
  let total ← if (o.fields.get? key).isSome then do
    let amount ← amount key
    if amount < proceeds then throw s!"{o.path}.{key} je menší než {prefixKey}Prijmy"
    pure (some amount)
  else pure none
  let transfers : Transfers := {
    proceeds, cost := ← amount (prefixKey ++ "Naklady"), annualTotal := total
    excludedProceeds := ← amount (prefixKey ++ "BezTestu")
    excludedCost := ← amount (prefixKey ++ "NakladyBezTestu") }
  if prefixKey == "krypto" then return ← parseHeldCrypto p o transfers
  let held := total.getD proceeds - proceeds
  if (o.fields.get? "cpNakladyCasovyTest").isSome && (p.period != .tax2025 || held == 0) then
    throw s!"{o.path}.cpNakladyCasovyTest vyžaduje dlouhodobé převody za rok 2025"
  return { ordinary := transfers, heldProceeds := held, heldCost := ← centAmount o "cpNakladyCasovyTest" }

def monthsPaid (d : InputObj) (key : String) (fallback : Nat := 12) : Except String Nat := do
  let some m := natValue (d.field key (toJson fallback)) | throw s!"{d.path}.{key} musí být počet měsíců 0 až 12"
  if m > 12 then throw s!"{d.path}.{key} musí být počet měsíců 0 až 12"
  return m

/-- Uroky obou rezimu § 15 odst. 4. Pri soubehu jen po cast roku zavisi spolecny strop na prekryvu
obou obdobi, proto ho uzivatel musi zadat. -/
def parseInterest (p : Params) (d : InputObj) : Except String Deductions := do
  let interestMonths (key : String) (amount : Int) : Except String Nat := do
    let m ← monthsPaid d key (if amount > 0 then 12 else 0)
    if amount > 0 && m == 0 then throw s!"{d.path}.{key} musí být při kladných úrocích aspoň 1"
    return m
  let recent ← num d "uroky"
  let recentMonths ← interestMonths "urokyMesicu" recent
  let legacy ← num d "urokyStare"
  let legacyMonths ← interestMonths "urokyStareMesicu" legacy
  let key := "urokyDomacnostMesicu"
  let partYear (m : Nat) := 0 < m && m < 12
  let household ← if (d.fields.get? key).isSome then do
    let m ← monthsPaid d key
    if m < max recentMonths legacyMonths then
      throw s!"{d.path}.{key} je menší než počet měsíců jednoho z režimů"
    if recentMonths + legacyMonths < m then
      throw s!"{d.path}.{key} je větší než součet měsíců obou režimů"
    pure (some m)
  else if 0 < recent && 0 < legacy && partYear recentMonths && partYear legacyMonths then
    throw s!"{d.path}.{key} je povinné při souběhu obou režimů jen po část roku"
  else pure none
  if p.superGross && recent > 0 && legacy > 0 then throw s!"{d.path}: za rok 2020 zadejte úroky společně do uroky"
  return {
    mortgageInterest := if p.superGross then 0 else recent
    mortgageMonths := if p.superGross then 0 else recentMonths
    legacyInterest := if p.superGross then legacy + recent else legacy
    legacyMonths := if p.superGross && recent > 0 then recentMonths else legacyMonths
    householdMonths := household
    allocatedInterest := ← optionalAmount d "urokyPodilPoLimitu" }

def claimMonths (object : InputObj) (key : String) (monthly : Bool) : Except String ClaimMonths := do
  let some data := object.fields.get? key | return none
  if monthly then throw s!"{object.path}.{key} patří pouze do ročního přehledu nároku"
  let .arr values := data | throw s!"{object.path}.{key} musí být seznam měsíců"
  let mut result := []
  for value in values do
    let some n := natValue value | throw s!"{object.path}.{key} musí obsahovat měsíce 1 až 12"
    if h : 0 < n ∧ n ≤ 12 then
      let m : Fin 12 := ⟨n - 1, by omega⟩
      if result.contains m then throw s!"{object.path}.{key}: měsíc se opakuje"
      result := m :: result
    else throw s!"{object.path}.{key} musí obsahovat měsíce 1 až 12"
  return some result

/-- § 35bd odst. 1 a 2: vydaje za jedno dite. Zije-li ve vice domacnostech, i jejich pocet nebo dohodnute maximum. -/
def parsePreschool (params : Params) (path : String) (placement : Json) : Except String PreschoolPlacement := do
  if let some amount := natValue placement then return { expenses := amount }
  if placement.getObj?.toOption.isNone then
    throw s!"{path}: očekávám nezápornou částku v celých Kč nebo objekt s polem vydaje"
  let o ← inputObj path placement ["vydaje", "pocetDomacnosti", "dohodnuteMaximum"]
  let has (key : String) := o.fields.contains key
  for key in ["pocetDomacnosti", "dohodnuteMaximum"] do
    if has key && !params.period.from2027 then throw s!"{path}.{key} lze zadat od roku 2027"
  if has "pocetDomacnosti" && has "dohodnuteMaximum" then
    throw s!"{path}: uveďte jen jedno z polí pocetDomacnosti a dohodnuteMaximum"
  let households ← if has "pocetDomacnosti" then num o "pocetDomacnosti" else pure 1
  if households == 0 then throw s!"{path}.pocetDomacnosti musí být kladné celé číslo"
  let agreed ← optionalAmount o "dohodnuteMaximum"
  if agreed.any (params.minimumWage < ·) then
    throw s!"{path}.dohodnuteMaximum nesmí přesáhnout minimální mzdu {fmt params.minimumWage} Kč"
  return { expenses := ← requiredAmount o "vydaje", households := households.toNat, agreedMaximum := agreed.map Int.toNat }

def parsePersonal (params : Params) (j : InputObj) (monthly : Bool := false) : Except String Personal := do
  let p ← j.object "osobni" ["manzelSDitetemDo3", "prijemManzela", "manzelZtpp", "mesiceManzela",
    "invalidita", "mesiceInvalidity", "ztpp", "mesiceZtpp", "deti", "manzel", "student", "mesiceStudia", "skolkovne"]
  if params.period.year > 2023 && p.fields.contains "manzel" then throw s!"{p.path}.manzel patří jen do roku 2023"
  for k in ["student", "mesiceStudia", "skolkovne"] do
    if p.fields.contains k && !params.period.studyAndPreschool then
      throw s!"{p.path}.{k}: slevu zákon zná do roku 2023 a znovu od roku 2027"
  if p.fields.contains "manzel" && p.fields.contains "manzelSDitetemDo3" then
    throw s!"{p.path}: uveďte jen jeden příznak nároku na manžela"
  if monthly && (p.fields.contains "skolkovne" || p.fields.contains "manzel") then
    throw s!"{p.path}: školkovné a slevu na manžela uplatněte za rok"
  let student ← flag p "student"
  if !student && p.fields.contains "mesiceStudia" then throw s!"{p.path}.mesiceStudia vyžadují student = ano"
  let .arr placements := p.field "skolkovne" (.arr #[]) | throw s!"{p.path}.skolkovne musí být seznam s položkou za každé dítě"
  let preschool ← placements.toList.zipIdx.mapM fun (v, i) => parsePreschool params s!"{p.path}.skolkovne[{i}]" v
  let inv ← match p.field "invalidita" (.str "zadna") with
    | .str "zadna" => pure Invalidity.none
    | .str "1-2" => pure .firstOrSecond
    | .str "3" => pure .third
    | _ => throw s!"{p.path}.invalidita musí být zadna, 1-2 nebo 3"
  if inv == .none && p.fields.contains "mesiceInvalidity" then throw s!"{p.path}.mesiceInvalidity vyžadují invalidita 1-2 nebo 3"
  let ztpp ← flag p "ztpp"
  if !ztpp && p.fields.contains "mesiceZtpp" then throw s!"{p.path}.mesiceZtpp vyžadují ztpp = ano"
  let .arr a := p.field "deti" (.arr #[]) | throw s!"{p.path}.deti musí být seznam"
  let children ← a.toList.zipIdx.mapM fun (v, i) => do
    let path := s!"{p.path}.deti[{i}]"
    match v with
    | .bool b => pure ({ order := ⟨i + 1, by omega⟩, ztpp := b } : Child)
    | _ =>
      let child ← inputObj path v ["poradi", "ztpp", "mesice"]
      let n ← num child "poradi"
      if h : 0 < n.toNat then
        pure { order := ⟨n.toNat, h⟩, ztpp := ← flag child "ztpp", months := ← claimMonths child "mesice" monthly }
      else throw s!"{path}.poradi musí být kladné celé číslo"
  let mut seen : List (Nat × Fin 12) := []
  for (child, i) in children.zipIdx do
    for m in child.months.getD (List.finRange 12) do
      if seen.contains (child.order.val, m) then
        throw s!"{p.path}.deti[{i}].poradi: pořadí {child.order.val} je použito dvakrát v měsíci {m.val + 1}"
      seen := (child.order.val, m) :: seen
  let studentMonths ← if student then claimMonths p "mesiceStudia" monthly else pure (some [])
  return {
      claimSpouse := (← flag p "manzelSDitetemDo3") || (← flag p "manzel")
      studentMonths
      preschool
      spouseIncome := (← num p "prijemManzela")
      spouseZtpp := (← flag p "manzelZtpp")
      spouseMonths := ← claimMonths p "mesiceManzela" monthly
      invalidity := inv
      invalidityMonths := ← claimMonths p "mesiceInvalidity" monthly
      ztpp
      ztppMonths := ← claimMonths p "mesiceZtpp" monthly
      children }

def parseLosses (p : Params) (j : InputObj) : Except String (List PriorLoss) := do
  let .arr entries := j.field "drivejsiZtraty" (.arr #[]) | throw s!"{j.path}.drivejsiZtraty musí být seznam"
  let mut losses := []
  for (value, i) in entries.toList.zipIdx do
    let a ← inputObj s!"{j.path}.drivejsiZtraty[{i}]" value ["rok", "zustatek", "uplatnit", "vzdani"]
    let year := (← requiredAmount a "rok").toNat
    if year = 0 || p.year ≤ year || losses.any (fun (l : PriorLoss) => l.year == year) then
      throw s!"{a.path}.rok musí být jedinečný dřívější rok"
    losses := { year, available := (← requiredAmount a "zustatek").toNat, requested := (← requiredAmount a "uplatnit").toNat,
                waived := ← flag a "vzdani" } :: losses
  return losses.reverse

def parseGifts (x : InputObj) : Except String (List ReceivedGift) := do
  let .arr gifts := x.field "prijateDary" (.arr #[]) | throw s!"{x.path}.prijateDary musí být seznam"
  gifts.toList.zipIdx.mapM fun (value, i) => do
    let a ← inputObj s!"{x.path}.prijateDary[{i}]" value ["darce", "castka", "prilezitostny", "osvobozeni"]
    let exemption ← match a.field "osvobozeni" (.str "zadne") with
      | .str "zadne" => pure GiftExemption.none
      | .str "pribuzny" => pure .relative
      | .str "domacnost" => pure .household
      | _ => throw s!"{a.path}.osvobozeni musí být zadne, pribuzny nebo domacnost"
    return { donor := (← requiredAmount a "darce").toNat, amount := ← requiredAmount a "castka",
             occasional := ← flag a "prilezitostny", exemption }

def derivativeAmount (a : InputObj) : Except String DerivativeIncome := do
  for key in ["prijmy", "vydaje"] do
    unless a.fields.contains key do throw s!"{a.path}.{key} je povinné"
  return { proceeds := ← centAmount a "prijmy", cost := ← centAmount a "vydaje" }

def parseTaxpayer (p : Params) (j : InputObj) (grouped := false) : Except String Taxpayer := do
  let o ← j.object "osvc" ["remeslo", "zivnost", "najemObchodni", "jine", "vydaje", "skutecneVydaje", "prechod",
    "prvniEvidenceTrzeb"]
  let firstRegisteredSale ← flag o "prvniEvidenceTrzeb"
  if firstRegisteredSale && !p.period.from2027 then throw s!"{o.path}.prvniEvidenceTrzeb je dostupná od roku 2027"
  let rj ← j.object "najem" ["prijmy", "vydaje", "skutecneVydaje"]
  let x ← j.object "ostatni" ["cpPrijmy", "cpNaklady", "cpUhrn", "kryptoPrijmy", "kryptoNaklady", "kryptoUhrn",
    "cpBezTestu", "cpNakladyBezTestu", "kryptoBezTestu", "kryptoNakladyBezTestu",
    "prilezitostne", "prilezitostneNaklady", "prijateDary", "derivaty", "skupinyDerivatu", "akcie", "podily", "nemovitosti", "cpNakladyCasovyTest", "kryptoCasovyTest", "kryptoPrevody"]
  if x.fields.contains "skupinyDerivatu" && !grouped then
    throw s!"{x.path}.skupinyDerivatu: vyžaduje samostatný roční výpočet výkladu"
  let d ← j.object "odpocty" ["dary", "uroky", "urokyMesicu", "urokyStare", "urokyStareMesicu",
    "urokyDomacnostMesicu", "urokyPodilPoLimitu", "sporeni", "penze", "zivotniPojisteni"]
  if p.period.year ≤ 2023 && d.fields.contains "sporeni" then
    throw s!"{d.path}.sporeni: do roku 2023 zadejte zvlášť penze a zivotniPojisteni"
  for key in ["penze", "zivotniPojisteni"] do
    if p.period.year > 2023 && d.fields.contains key then
      throw s!"{d.path}.{key} patří jen do roku 2023, od roku 2024 zadejte sporeni"
  let derivatives ← if (x.fields.get? "derivaty").isNone then pure [] else do
    let a ← x.object "derivaty" ["prijmy", "vydaje"]
    pure [← derivativeAmount a]
  let (securities, crypto, interests) := holdingTransfers p (← parseTransfers p x "cp")
    (← parseTransfers p x "krypto") (← parseInterests p x)
  let interest ← parseInterest p d
  let (mode, actualExpenses) ← expenses o
  let transition ← if (o.fields.get? "prechod").isNone then pure none else do
    let a ← o.object "prechod" ["pohledavky", "dluhy", "zasoby"]
    let t : Transition := { receivables := ← num a "pohledavky", debts := ← num a "dluhy", stock := ← num a "zasoby" }
    if mode == .flat && (t.debts != 0 || t.stock != 0) then
      throw s!"{a.path}: při výdajích procentem z příjmu se základ upravuje jen o pohledávky (§ 23 odst. 8 písm. b) bod 3)"
    pure (some t)
  let (rentMode, rentExpenses) ← expenses rj
  pure {
    withheld := ← flag j "vybranoSrazkou"
    employment := (← num j "zamestnani")
    priorLosses := ← parseLosses p j
    capital := ← parseCapital j
    selfEmployed := {
      craft := (← num o "remeslo")
      trade := (← num o "zivnost")
      bizRent := (← num o "najemObchodni")
      other := (← num o "jine")
      mode, actualExpenses, transition, firstRegisteredSale }
    rent := { income := (← num rj "prijmy"), mode := rentMode, actualExpenses := rentExpenses }
    other := {
      securities, crypto, interests, derivatives
      occasional := (← num x "prilezitostne")
      occasionalCost := (← num x "prilezitostneNaklady"), gifts := ← parseGifts x
      property := propertySales (← parsePropertySales p j) }
    deductions := { interest with
      gifts := (← num d "dary")
      retirement := (← num d "sporeni")
      pensionSaving := ← num d "penze"
      lifeInsurance := ← num d "zivotniPojisteni" }
    personal := ← parsePersonal p j }

/-- Rok bez vyhlasenych parametru: pravidla zavedeneho obdobi a predpoklad mezd ze vstupu. -/
-- MODEL: [estimate.scope] predpoklad prijima jen rocni vypocet, ostatni prikazy pocitaji vyhlasena obdobi.
def parseEstimate (value : Json) (year : Nat) : Except String Params := do
  let o ← inputObj "$.odhad" value ["pravidlaRoku", "prumernaMzda", "minimalniMzda", "rustPrumerneMzdy", "rustMinimalniMzdy",
    "rozhodnyPrijemDohody"]
  let latest := (Params.all.map (·.year)).foldl max 0
  let rules := ((← optionalAmount o "pravidlaRoku").getD latest).toNat
  let some base := Params.ofYear? rules | throw s!"$.odhad.pravidlaRoku: nepodporované období {rules}"
  if year ≤ rules || rules + 10 < year then throw s!"$.odhad: rok {year} musí následovat nejvýše deset let po roce pravidel {rules}"
  let amount (key : String) : Except String (Option Nat) := return (← optionalAmount o key).map Int.toNat
  let wage (fixedKey growth : String) : Except String (Option Nat × Rat) := do
    let fixed ← amount fixedKey
    if fixed.isSome == (o.fields.get? growth).isSome then throw s!"$.odhad vyžaduje právě jedno z polí {fixedKey} a {growth}"
    if fixed == some 0 then throw s!"$.odhad.{fixedKey} musí být kladné"
    let .num n := o.field growth (toJson (0 : Nat)) | throw s!"$.odhad.{growth} musí být roční růst v procentech"
    let some hundredths := wholeValue (n.mantissa * 100) n.exponent
      | throw s!"$.odhad.{growth} vyžaduje přesnost nejvýše na setiny procenta"
    if hundredths < 0 || 10000 < hundredths then throw s!"$.odhad.{growth} musí být 0 až 100"
    return (fixed, (hundredths : Rat) / 100)
  let (average, averageGrowth) ← wage "prumernaMzda" "rustPrumerneMzdy"
  let (minimum, minimumGrowth) ← wage "minimalniMzda" "rustMinimalniMzdy"
  return base.estimate year average minimum averageGrowth minimumGrowth (← amount "rozhodnyPrijemDohody")

/-- Predpoklad pouzity ve vypoctu, jak jej nese strojovy vystup i tabulka. -/
def estimateJson (p : Params) : Option Json :=
  p.assumed.map fun a => Json.mkObj [("pravidlaRoku", toJson p.period.year), ("prumernaMzda", toJson a.averageWage),
    ("minimalniMzda", toJson a.minimumWage), ("rozhodnyPrijemDohody", toJson a.agreementThreshold)]

def exactNumber (x : Rat) : Json :=
  if x.den == 1 then toJson x.num else Json.mkObj [("citatel", toJson x.num), ("jmenovatel", toJson x.den)]

def InputObj.entries (o : InputObj) (key : String) (keys : List String) : Except String (List InputObj) := do
  let .arr xs := o.field key (.arr #[]) | throw s!"{o.path}.{key} musí být seznam"
  xs.toList.zipIdx.mapM fun (x, i) => inputObj s!"{o.path}.{key}[{i}]" x keys

def requiredText (o : InputObj) (key : String) : Except String String := do
  let .str value := o.field key .null | throw (unexpected o key "text")
  if value.trimAscii.isEmpty then throw s!"{o.path}.{key} nesmí být prázdné"
  return value.trimAscii.toString

/-- Skutecnost, kterou vypocet jen predpoklada, a pole, kterym ji uzivatel dolozi. -/
def supposed (field text : String) : List (String × Json) := [("predpoklad", toJson text), ("predpokladPole", toJson field)]

def identifier (s : String) : Bool :=
  s.toList.head?.any Char.isAlpha && s.toList.all (fun c => c.isAlphanum || c == '_')

def label (o : InputObj) (k : String) : Except String String := do
  let text ← requiredText o k
  if o.field k .null != .str text || text.toList.any (fun c =>
      c.toNat < 32 || (127 ≤ c.toNat && c.toNat ≤ 159) || c.toNat == 0x2028 || c.toNat == 0x2029) then
    throw s!"{o.path}.{k} musí být jednořádkový text bez krajních mezer"
  return text

def requiredFlag (o : InputObj) (key : String) : Except String Bool := do
  if (o.fields.get? key).isNone then throw s!"{o.path}.{key} je povinné"
  flag o key

/-- Lhuta ve vystupu: posledni den, den pred posunem a opora v predpisu. -/
def deadlineJson (d : CzLaw.DanovyRad.Deadlines.Deadline) (rule : Name) (law : String) (extra : List (String × Json) := []) : Json :=
  Json.mkObj (extra ++ [("den", toJson (toString d.last)), ("puvodni", toJson (toString d.nominal)),
    ("posun", toJson (toString d.last != toString d.nominal)), ("ustanoveni", toJson law), ("deklarace", toJson rule.toString)])

def optionalDate (a : InputObj) (key : String) : Except String (Option Std.Time.PlainDate) :=
  if (a.fields.get? key).isSome then some <$> requiredDate a key else pure none

def signedAmount (a : InputObj) (key : String) : Except String Int := do
  let .num n := a.field key .null | throw s!"{a.path}.{key} musí být částka se znaménkem"
  let some i := wholeValue n.mantissa n.exponent | throw s!"{a.path}.{key} musí být v celých Kč"
  return i

def uniqueIds (path : String) (ids : List String) : Except String Unit := do
  let mut seen := []
  for id in ids do
    if seen.contains id then throw s!"{path}: duplicitní položka {id}"
    seen := id :: seen

end CzTax
