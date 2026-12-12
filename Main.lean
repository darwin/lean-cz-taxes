import Lean.Data.Json
import Std.Time.Format
import CzLaw
import CzFixes

/-!
# dpfo — vypocet variant dane z prijmu fyzickych osob ze souboru JSON

Pouziti: `lake exe dpfo <soubor.json>`

Soubor nese seznam variant; kazda varianta je jeden poplatnik za zvoleny rok. Vystup je
tabulka radku vypoctu (sloupec = varianta). Varianta, ktera uvede pocet mesicu s minimalnim
vymerovacim zakladem, dostane i rocni zdravotni pojistne OSVC. Varianta, ktera uvede pocet mesicu
hlavni nebo vedlejsi cinnosti, dostane i rocni duchodove pojistne OSVC. Varianta, ktera uvede
pasmo pausalniho rezimu, dostane pripustna pasma, pausalni zalohy a, je-li dan rovna pausalni dani,
pausalni dan a pojistne misto bezne DPFO. Vychozi hodnoty jednotlivych poli urcuje parser.
Format popisuje `doc/vstup.md`, priklad je `examples/varianty.json`.

Soubor se skutecnymi castkami patri mimo repozitar (viz AGENTS.md).
-/

open Lean CzLaw.Zdp.Dpfo CzFixes.Formulare.Zdp.Dpfo
open CzLaw.ZdravotniPojistne.Zamestnanec (TopUpPayer)
open CzLaw.SocialniPojistne.Osvc (ActivityYear ActivityMonths)
open CzLaw (ZdravotniPojistne.Osvc.Result ZdravotniPojistne.Osvc.compute
  SocialniPojistne.Osvc.Result SocialniPojistne.Osvc.compute SocialniPojistne.Osvc.Activity
  Zdp.PausalniRezim.Band Zdp.PausalniRezim.Result Zdp.PausalniRezim.Amounts Zdp.PausalniRezim.compute
  Zdp.PausalniRezim.cashAfterTax Zdp.PausalniRezim.cash)

/-- Objekt varianty spolu s cestou pro diagnostiku. -/
structure InputObj where
  path : String
  fields : Std.TreeMap.Raw String Json compare

def inputObj (path : String) (value : Json) (keys : List String) : Except String InputObj := do
  let .ok fields := value.getObj? | throw s!"{path} musí být objekt"
  for (key, _) in fields.toList do
    unless keys.contains key do throw s!"{path}.{key}: neznámý klíč"
  return ⟨path, fields⟩

def InputObj.field (o : InputObj) (key : String) (fallback : Json) : Json :=
  (o.fields.get? key).getD fallback

def InputObj.object (o : InputObj) (key : String) (keys : List String) : Except String InputObj :=
  inputObj (o.path ++ "." ++ key) (o.field key (Json.mkObj [])) keys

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

/-- Presna castka v Kc s nejvyse dvema nenulovymi desetinnymi misty. -/
def centAmount (o : InputObj) (key : String) : Except String Rat := do
  let .num n := o.field key (toJson (0 : Nat)) | throw s!"{o.path}.{key} musí být částka v Kč"
  let some cents := wholeValue (n.mantissa * 100) n.exponent
    | throw s!"{o.path}.{key} vyžaduje přesnost nejvýše na haléře"
  if cents < 0 then throw s!"{o.path}.{key} musí být nezáporné"
  return (cents : Rat) / 100

def requiredDate (a : InputObj) (key : String) : Except String Std.Time.PlainDate := do
  let .str text := a.field key .null | throw s!"{a.path}.{key} musí být datum RRRR-MM-DD"
  let d ← Std.Time.PlainDate.fromLeanDateString text |>.mapError fun _ => s!"{a.path}.{key}: neplatné datum"
  if toString d != text then throw s!"{a.path}.{key} musí být datum RRRR-MM-DD"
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
      throw s!"{o.path}.kryptoUhrn je menší než úhrn zadaných převodu"
    -- V roce 2025 se strop sdili i s cennymi papiry.
    if group.heldProceeds < longHeld && (p.period == .tax2025 || cryptoTaxableShare longHeld > 0) then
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
def parseInterest (d : InputObj) : Except String Deductions := do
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
      throw s!"{d.path}.{key} je menší než počet měsíců jednoho z režimu"
    if recentMonths + legacyMonths < m then
      throw s!"{d.path}.{key} je větší než součet měsíců obou režimů"
    pure (some m)
  else if 0 < recent && 0 < legacy && partYear recentMonths && partYear legacyMonths then
    throw s!"{d.path}.{key} je povinné při souběhu obou režimů jen po část roku"
  else pure none
  return {
    mortgageInterest := recent, mortgageMonths := recentMonths
    legacyInterest := legacy, legacyMonths := legacyMonths, householdMonths := household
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

def parsePersonal (j : InputObj) (monthly : Bool := false) : Except String Personal := do
  let p ← j.object "osobni" ["manzelSDitetemDo3", "prijemManzela", "manzelZtpp", "mesiceManzela",
    "invalidita", "ztpp", "deti"]
  let inv ← match p.field "invalidita" (.str "zadna") with
    | .str "zadna" => pure Invalidity.none
    | .str "1-2" => pure .firstOrSecond
    | .str "3" => pure .third
    | _ => throw s!"{p.path}.invalidita musí být zadna, 1-2 nebo 3"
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
  return {
      spouseWithToddler := (← flag p "manzelSDitetemDo3")
      spouseIncome := (← num p "prijemManzela")
      spouseZtpp := (← flag p "manzelZtpp")
      spouseMonths := ← claimMonths p "mesiceManzela" monthly
      invalidity := inv
      ztpp := (← flag p "ztpp")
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

def parseTaxpayer (p : Params) (j : InputObj) : Except String Taxpayer := do
  let o ← j.object "osvc" ["remeslo", "zivnost", "najemObchodni", "jine", "vydaje", "skutecneVydaje", "prechod"]
  let rj ← j.object "najem" ["prijmy", "vydaje", "skutecneVydaje"]
  let x ← j.object "ostatni" ["cpPrijmy", "cpNaklady", "cpUhrn", "kryptoPrijmy", "kryptoNaklady", "kryptoUhrn",
    "cpBezTestu", "cpNakladyBezTestu", "kryptoBezTestu", "kryptoNakladyBezTestu",
    "prilezitostne", "prilezitostneNaklady", "prijateDary", "akcie", "podily", "nemovitosti", "cpNakladyCasovyTest", "kryptoCasovyTest", "kryptoPrevody"]
  let d ← j.object "odpocty" ["dary", "uroky", "urokyMesicu", "urokyStare", "urokyStareMesicu",
    "urokyDomacnostMesicu", "urokyPodilPoLimitu", "sporeni"]
  let (securities, crypto, interests) := holdingTransfers p (← parseTransfers p x "cp")
    (← parseTransfers p x "krypto") (← parseInterests p x)
  let interest ← parseInterest d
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
      mode, actualExpenses, transition }
    rent := { income := (← num rj "prijmy"), mode := rentMode, actualExpenses := rentExpenses }
    other := {
      securities, crypto, interests
      occasional := (← num x "prilezitostne")
      occasionalCost := (← num x "prilezitostneNaklady"), gifts := ← parseGifts x
      property := propertySales (← parsePropertySales p j) }
    deductions := { interest with
      gifts := (← num d "dary")
      retirement := (← num d "sporeni") }
    personal := ← parsePersonal j }

/-- Castka s mezerami po tisicich. -/
def fmt (i : Int) : String :=
  let s := toString i.natAbs
  let rec go (cs : List Char) : List Char :=
    if cs.length ≤ 3 then cs else go (cs.take (cs.length - 3)) ++ [' '] ++ cs.drop (cs.length - 3)
  (if i < 0 then "-" else "") ++ String.ofList (go s.toList)

/-- Castky s nejvyse ctyrmi desetinnymi misty zapiseme desetinne. Jiny pomer mesicu jako zlomek. -/
def fmtAmount (x : Rat) : String := Id.run do
  if x.den = 1 then return fmt x.num
  if 10000 % x.den != 0 then return s!"{fmt x.num}/{x.den}"
  let scaled := x.num.natAbs * 10000 / x.den
  let digits := (toString (10000 + scaled % 10000)).drop 1
  let fraction := digits.toString.toList.reverse.dropWhile (· == '0')
  return (if x < 0 then "-" else "") ++ fmt (scaled / 10000) ++ "," ++ String.ofList fraction.reverse

/-- Priblizna sirka znaku v terminalu podle bloku Unicode: kombinujici diakritika, spojovace
a volice variant 0, vychodoasijske siroke znaky a piktogramy emoji 2, ostatni 1. Uplna tabulka
sirek by byla radove delsi a terminaly se v ni u emoji stejne neshoduji. -/
def charWidth (c : Char) : Nat :=
  let n := c.toNat
  let within (lo hi : Nat) := lo ≤ n && n ≤ hi
  if within 0x0300 0x036F || within 0x200B 0x200F || within 0xFE00 0xFE0F then 0
  else if within 0x1100 0x115F || within 0x2E80 0xA4CF || within 0xAC00 0xD7A3 || within 0xF900 0xFAFF
      || within 0xFE30 0xFE6F || within 0xFF00 0xFF60 || within 0xFFE0 0xFFE6 || within 0x1F300 0x1FAFF
      || within 0x20000 0x3FFFD then 2
  else 1

def displayWidth (s : String) : Nat := s.toList.foldl (· + charWidth ·) 0

def padL (n : Nat) (s : String) : String := String.ofList (List.replicate (n - displayWidth s) ' ') ++ s
def padR (n : Nat) (s : String) : String := s ++ String.ofList (List.replicate (n - displayWidth s) ' ')

/-- Vstup pro jeden druh cinnosti s mesici pro § 5b a § 10. -/
-- MODEL: [pension-counts.worked] bez poctu mesicu vykonu pouzijeme vyssi z poctu pro § 5b a § 10.
def parseActivityMonths (o : InputObj) (baseKey workedKey participationKey : String) :
    Except String (Option ActivityMonths) := do
  if (o.fields.get? baseKey).isNone then
    for key in [workedKey, participationKey] do
      if (o.fields.get? key).isSome then throw s!"{o.path}.{key} vyžaduje {baseKey}"
    return none
  let forBase ← monthsPaid o baseKey
  let forParticipation ← monthsPaid o participationKey forBase
  let worked ← monthsPaid o workedKey (max forBase forParticipation)
  let months : ActivityMonths := { worked, forBase, forParticipation }
  unless months.coversCounts do
    throw s!"{o.path}.{workedKey}: počet měsíců výkonu musí pokrýt měsíce pro § 5b i § 10"
  return some months

/-- Rocni pojistne OSVC, o ktere varianta zada poctem kalendarnich mesicu. Zdravotni pojistne
urcuji mesice, ve kterych pro ni platil minimalni vymerovaci zaklad (§ 3a odst. 3 a 4 zakona
c. 592/1992 Sb.). Duchodove pojistne urcuji mesice hlavni, nebo vedlejsi cinnosti (§ 5b odst. 2
zakona c. 589/1992 Sb.). -/
structure HealthSchedule where
  minimumMonths : Nat
  advances : List Int
  paid : Option Int

def parseHealthSchedule (p : Params) (o : InputObj) (jobMonths : List (Fin 12) := []) : Except String (Option HealthSchedule) := do
  if (o.fields.get? "zdravotniZalohy").isNone then return none
  let a ← o.object "zdravotniZalohy" ["cinnost", "stat", "zamestnaniSMinimem", "jinaVyjimka", "zamestnaniHlavniZdroj", "neschopnost",
    "zahajeni", "dosavadniZaloha", "prehled", "zaplaceno"]
  let active := (← claimMonths a "cinnost" false).getD (List.finRange 12)
  let state := (← claimMonths a "stat" false).getD []
  let job := (← claimMonths a "zamestnaniHlavniZdroj" false).getD []
  let sick := (← claimMonths a "neschopnost" false).getD []
  let exempt := state ++ (← claimMonths a "zamestnaniSMinimem" false).getD jobMonths ++
    (← claimMonths a "jinaVyjimka" false).getD []
  let required := active.filter fun m => !exempt.contains m
  let start ← flag a "zahajeni"
  let previous ← optionalAmount a "dosavadniZaloha"
  let report ← if (a.fields.get? "prehled").isSome then do
    let r ← a.object "prehled" ["mesic", "vymerovaciZaklad", "mesicuVykonu"]
    let since := (← requiredAmount r "mesic").toNat
    let worked := (← requiredAmount r "mesicuVykonu").toNat
    if since < 1 || since > 12 || worked < 1 || worked > 12 then throw s!"{r.path}: neplatné měsíce"
    pure (some (since, (⟨(← requiredAmount r "vymerovaciZaklad"), worked⟩ : CzLaw.ZdravotniPojistne.Osvc.PreviousReport)))
  else pure none
  if start && (report.isSome || previous.isSome) then throw s!"{a.path}: při zahájení není předchozí přehled"
  let advances ← (List.finRange 12).mapM fun m => do
    let advance := CzLaw.ZdravotniPojistne.Osvc.ordinaryAdvance p
    if !active.contains m then return 0
    let duty := CzLaw.ZdravotniPojistne.Osvc.advanceDuty p (required.contains m) start
      (state.contains m) (job.contains m) (sick.contains m)
    if duty == .exempt then return 0
    let minimum := duty == .withMinimum
    if start then return advance minimum none
    if let some (since, r) := report then
      if since ≤ m.val + 1 then return advance minimum (some r)
    let some old := previous | throw s!"{a.path}.dosavadniZaloha je povinná před použitím přehledu"
    return max old (advance minimum none)
  return some { minimumMonths := required.length, advances, paid := ← optionalAmount a "zaplaceno" }

/-- § 14 zakona c. 589/1992 Sb.: povinne mesicni zalohy na duchodove pojistne a skutecne zaplaceny uhrn. -/
structure PensionSchedule where
  advances : List Int
  paid : Option Int

def parsePensionSchedule (p : Params) (o : InputObj) (pension : Option ActivityYear)
    (history : Option CzLaw.SocialniPojistne.Osvc.StartHistory) : Except String (Option PensionSchedule) := do
  if (o.fields.get? "duchodoveZalohy").isNone then return none
  let a ← o.object "duchodoveZalohy" ["mesice", "prehled", "dosavadniZaloha", "zaplaceno"]
  let some (.single activity _) := pension
    | throw s!"{a.path} vyžaduje jeden druh činnosti s počtem měsíců"
  let due := (← claimMonths a "mesice" false).getD (List.finRange 12)
  let previous := (← optionalAmount a "dosavadniZaloha").getD 0
  let report ← if (a.fields.get? "prehled").isSome then do
    let r ← a.object "prehled" ["mesic", "danovyZaklad", "mesicuVykonu"]
    let filed := (← requiredAmount r "mesic").toNat
    let worked := (← requiredAmount r "mesicuVykonu").toNat
    if filed < 1 || filed > 12 || worked < 1 || worked > 12 then throw s!"{r.path}: neplatné měsíce"
    pure (some (filed, (⟨(← requiredAmount r "danovyZaklad"), worked⟩ : CzLaw.SocialniPojistne.Osvc.PreviousReport)))
  else pure none
  let exempt := history.any (·.advanceExempt p false)
  let reduced := history.any (·.reducedMinimum p)
  let advances := (List.finRange 12).map fun m =>
    if exempt || !due.contains m then 0
    else CzLaw.SocialniPojistne.Osvc.scheduledAdvance p activity reduced (m.val + 1) report previous
  return some { advances, paid := ← optionalAmount a "zaplaceno" }

structure Premiums where
  /-- Bez poctu mesicu s minimem se zdravotni pojistne nepocita. -/
  health : Option Nat
  /-- Bez druhu cinnosti a poctu jejich mesicu se duchodove pojistne nepocita. -/
  pension : Option ActivityYear
  startHistory : Option CzLaw.SocialniPojistne.Osvc.StartHistory := none
  employeeBase : Nat := 0
  retirementMonths : Option Nat := none
  healthSchedule : Option HealthSchedule := none
  pensionSchedule : Option PensionSchedule := none
  choices : CzLaw.SocialniPojistne.Osvc.Choices := {}

-- MODEL: [employee-insurance.concurrent] bez udaje ve vstupu odvodime z `mzdyPoMesicich` uhrn vymerovacich zakladu
-- ze zamestnani pro spolecne maximum (§ 15a odst. 6 zakona c. 589/1992 Sb.) a pro rozpis zdravotnich zaloh mesice,
-- ve kterych zaklad vcetne doplatku dosahuje minimalni mzdy (§ 3 odst. 6 a § 3a odst. 3 pism. b) zakona c. 592/1992 Sb.).
def parsePremiums (p : Params) (j : InputObj) (wageBase : Nat := 0) (jobMonths : List (Fin 12) := []) : Except String Premiums := do
  let o ← j.object "pojistne" ["zdravotniMinimumMesicu", "duchodoveHlavniMesicu", "duchodoveVedlejsiMesicu",
    "duchodoveRozhodneMesicu", "duchodoveHlavniRozhodneMesicu", "duchodoveHlavniVykonMesicu",
    "duchodoveVedlejsiVykonMesicu", "zahajeniOsvc", "zakladyZeZamestnani", "starobniDuchodMesicu", "zdravotniZalohy", "duchodoveZalohy", "duchodovaPrihlaska", "duchodovyUrcenyZaklad"]
  let main ← parseActivityMonths o "duchodoveHlavniMesicu" "duchodoveHlavniVykonMesicu" "duchodoveHlavniRozhodneMesicu"
  let secondary ← parseActivityMonths o "duchodoveVedlejsiMesicu" "duchodoveVedlejsiVykonMesicu" "duchodoveRozhodneMesicu"
  let pension ← match main, secondary with
    | some m, some s => do
      if m.worked + s.worked > 12 then throw s!"{o.path}: součet měsíců výkonu hlavní a vedlejší činnosti přesahuje 12"
      if m.worked + s.worked = 0 then throw s!"{o.path}: u obou druhů činnosti chybí měsíce výkonu"
      if m.worked = 0 then pure (some (.single .secondary s))
      else if s.worked = 0 then pure (some (.single .main m))
      else pure (some (.mixed m s))
    | some m, none => pure (some (.single .main m))
    | none, some s => pure (some (.single .secondary s))
    | none, none => pure none
  let health ← if (o.fields.get? "zdravotniMinimumMesicu").isSome then
      some <$> monthsPaid o "zdravotniMinimumMesicu" else pure none
  let startHistory ← if (o.fields.get? "zahajeniOsvc").isSome then do
    let h ← o.object "zahajeniOsvc" ["rok", "posledniPredchoziRok"]
    let start := (← requiredAmount h "rok").toNat
    let previous := (← optionalAmount h "posledniPredchoziRok").map Int.toNat
    if start = 0 || p.year < start || previous.any (fun y => y = 0 || start ≤ y) then
      throw s!"{h.path}: neplatné pořadí roku činnosti"
    pure (some { startYear := start, previousYear := previous })
  else pure none
  let retirementMonths ← if (o.fields.get? "starobniDuchodMesicu").isSome then
    some <$> monthsPaid o "starobniDuchodMesicu" else pure none
  let healthSchedule ← parseHealthSchedule p o jobMonths
  if let some s := healthSchedule then
    if health.any (· != s.minimumMonths) then throw s!"{o.path}.zdravotniMinimumMesicu nesouhlasí s přehledem měsíců"
  let health := health.orElse fun _ => healthSchedule.map (·.minimumMonths)
  let pensionSchedule ← parsePensionSchedule p o pension startHistory
  let choices : CzLaw.SocialniPojistne.Osvc.Choices :=
    { enrolled := ← flag o "duchodovaPrihlaska", chosenBase := ← optionalAmount o "duchodovyUrcenyZaklad" }
  if choices != {} then
    match pension with
    | some (.single ..) => pure ()
    | _ => throw s!"{o.path}: duchodovaPrihlaska a duchodovyUrcenyZaklad vyžadují jeden druh činnosti s počtem měsíců"
  let given ← num o "zakladyZeZamestnani"
  let employeeBase := if (o.fields.get? "zakladyZeZamestnani").isSome then given.toNat else wageBase
  return { health, pension, startHistory, retirementMonths, healthSchedule, pensionSchedule, choices, employeeBase }

/-- § 7a odst. 6 ZDP: zvolene pasmo pro zalohy, pocet mesicu a pripadne pasmo z oznameni za tento rok. -/
structure FlatRegime where
  chosen : Zdp.PausalniRezim.Band
  months : Nat
  notified : Option Zdp.PausalniRezim.Band
  paid : Option CzLaw.Zdp.PausalniRezim.PaidAdvances
  /-- § 2b: poplatnik je po vsechny mesice rezimu prihlasen k prirazce. -/
  surcharge : Bool := false

def parseTaxPayments (a : InputObj) : Except String TaxPayments := do
  let withheld ← num a "srazeneZalohy"
  let refunded ← num a "vracenyPreplatek"
  if refunded > withheld then throw s!"{a.path}.vracenyPreplatek přesahuje sražené zálohy"
  return { withheld, refunded, other := ← num a "ostatniDanoveZalohy", bonuses := ← num a "vyplaceneBonusy" }

def parsePaidAdvances (o : InputObj) : Except String (Option CzLaw.Zdp.PausalniRezim.PaidAdvances) := do
  if (o.fields.get? "zaplaceneZalohy").isNone then return none
  let a ← o.object "zaplaceneZalohy" ["dan", "duchodove", "zdravotni", "srazeneZalohy",
    "ostatniDanoveZalohy", "vyplaceneBonusy", "ostatniDuchodoveZalohy", "ostatniZdravotniZalohy", "vracenyPreplatek"]
  let tax ← parseTaxPayments a
  return some {
    flatTax := ← requiredAmount a "dan", flatPension := ← requiredAmount a "duchodove"
    flatHealth := ← requiredAmount a "zdravotni", withheldTax := tax.withheld, refundedTax := tax.refunded
    otherTax := tax.other, paidBonuses := tax.bonuses
    otherPension := ← num a "ostatniDuchodoveZalohy", otherHealth := ← num a "ostatniZdravotniZalohy" }

def parseFlatRegime (p : Params) (j : InputObj) : Except String (Option FlatRegime) := do
  if (j.fields.get? "pausalniRezim").isNone then return none
  let o ← j.object "pausalniRezim" ["pasmo", "mesicu", "oznamenePasmo", "zaplaceneZalohy", "prirazka"]
  let band (key : String) : Except String Zdp.PausalniRezim.Band := match natValue (o.field key .null) with
    | some 1 => pure Zdp.PausalniRezim.Band.first
    | some 2 => pure .second
    | some 3 => pure .third
    | _ => throw s!"{o.path}.{key} musí být 1, 2 nebo 3"
  let chosen ← band "pasmo"
  let notified ← if (o.fields.get? "oznamenePasmo").isSome then some <$> band "oznamenePasmo" else pure none
  let some months := (natValue (o.field "mesicu" (toJson 12))).filter (fun m => 1 ≤ m && m ≤ 12)
    | throw s!"{o.path}.mesicu musí být počet měsíců 1 až 12"
  let surcharge ← flag o "prirazka"
  if surcharge && !p.period.from2027 then throw s!"{o.path}.prirazka je dostupná od roku 2027"
  if surcharge && chosen != .first then throw s!"{o.path}.prirazka vyžaduje první pásmo"
  return some { chosen, months, notified, paid := ← parsePaidAdvances o, surcharge }

structure MonthlyWage where
  month : Nat
  gross : Int
  healthTopUp : TopUpPayer
  payer : Option Nat
  personal : Personal
  signed : Bool

def MonthlyWage.samePayer (w : MonthlyWage) (payer month : Nat) : Bool :=
  w.month == month && w.payer == some payer

def MonthlyWage.separate (w : MonthlyWage) (p : Params) : Bool := separateWage p w.gross w.signed

def MonthlyWage.withheld (w : MonthlyWage) (p : Params) : Int :=
  if w.separate p then separateWageTax p w.gross else 0

def MonthlyWage.joint (w : MonthlyWage) (p : Params) (g : AgreementMonth) : Bool :=
  w.samePayer g.payer g.month && !w.separate p && !g.finalWithholding p

def MonthlyWage.slip (w : MonthlyWage) (p : Params) (agreements : List AgreementMonth) : Payslip :=
  if w.separate p then ⟨0, 0, 0⟩ else
  match agreements.find? (w.joint p) with
  | some g => g.slipWithWage w.gross w.personal p
  | none => payslip p w.gross w.signed w.personal

/-- Pojistne z jedne mesicni mzdy: cast zamestnavatele a cast zamestnance na socialnim a zdravotnim pojisteni. -/
structure WageInsurance where
  month : Nat
  gross : Int
  companySocial : Int
  employeeSocial : Int
  health : CzLaw.ZdravotniPojistne.Zamestnanec.Contribution

def WageInsurance.employee (w : WageInsurance) : Int := w.employeeSocial + w.health.employee
def WageInsurance.company (w : WageInsurance) : Int := w.companySocial + w.health.employer
def WageInsurance.cost (w : WageInsurance) : Int := w.gross + w.company

/-- § 5 a § 15a zakona c. 589/1992 Sb., § 2 a § 3 zakona c. 592/1992 Sb.: pojistne z mezd v poradi mesicu. -/
-- MODEL: [employee-insurance.scope] pojistne zamestnance pocitame jen z `mzdyPoMesicich` jako u jedineho zamestnavatele
-- v beznem pracovnim pomeru. Doplatek zdravotniho do minima za cely mesic pocitame jen pri zadani platce.
-- Rocni `zamestnani`, dohody, slevy na pojistnem a rozdeleni maxima mezi vice zamestnavatelu nepocitame.
def wageInsurance (p : Params) (wages : List MonthlyWage) : List WageInsurance :=
  let sorted := wages.mergeSort (fun a b => a.month ≤ b.month)
  let social := CzLaw.SocialniPojistne.Zamestnanec.year p (sorted.map (·.gross))
  (sorted.zip social).map fun (w, cs, es) =>
    ⟨w.month, w.gross, cs, es, CzLaw.ZdravotniPojistne.Zamestnanec.withMinimum p w.gross w.healthTopUp⟩

def parseWages (j : InputObj) : Except String (List MonthlyWage) := do
  let some data := j.fields.get? "mzdyPoMesicich" | return []
  if (j.fields.get? "zamestnani").isSome then throw s!"{j.path}: mzdyPoMesicich a zamestnani zadávají stejnou mzdu"
  let .arr entries := data | throw s!"{j.path}.mzdyPoMesicich musí být seznam"
  let mut wages := []
  for (value, i) in entries.toList.zipIdx do
    let a ← inputObj s!"{j.path}.mzdyPoMesicich[{i}]" value
      ["mesic", "hrubaMzda", "osobni", "prohlaseni", "platce", "doplatekZdravotniho"]
    let m ← requiredAmount a "mesic"
    if m < 1 || m > 12 || wages.any (fun (w : MonthlyWage) => w.month = m.toNat) then
      throw s!"{a.path}.mesic musí být jedinečný měsíc 1 až 12"
    let gross ← requiredAmount a "hrubaMzda"
    let healthTopUp ← match a.field "doplatekZdravotniho" (.str "zadny") with
      | .str "zadny" => pure TopUpPayer.none
      | .str "zamestnanec" => pure TopUpPayer.employee
      | .str "zamestnavatel" => pure TopUpPayer.employer
      | _ => throw s!"{a.path}.doplatekZdravotniho musí být zadny, zamestnanec nebo zamestnavatel"
    let signed ← if (a.fields.get? "prohlaseni").isSome then flag a "prohlaseni" else pure true
    let payer := (← optionalAmount a "platce").map Int.toNat
    wages := { month := m.toNat, gross, healthTopUp, payer, signed, personal := ← parsePersonal a true } :: wages
  return wages.reverse

def parseAgreements (j : InputObj) (wages : List MonthlyWage) : Except String (List AgreementMonth) := do
  let .arr entries := j.field "dpp" (.arr #[]) | throw s!"{j.path}.dpp musí být seznam"
  let mut result := []
  for (value, i) in entries.toList.zipIdx do
    let a ← inputObj s!"{j.path}.dpp[{i}]" value ["platce", "mesic", "odmeny", "prohlaseni", "osobni"]
    let payer := (← requiredAmount a "platce").toNat
    let month := (← requiredAmount a "mesic").toNat
    if month < 1 || month > 12 then throw s!"{a.path}.mesic musí být 1 až 12"
    if result.any (fun (g : AgreementMonth) => g.payer == payer && g.month == month) then
      throw s!"{a.path}: všechny odměny jednoho plátce za měsíc patří do jednoho seznamu"
    let wage := wages.find? (fun w => w.samePayer payer month)
    let signed ← if (a.fields.get? "prohlaseni").isSome then flag a "prohlaseni" else pure (wage.any (·.signed))
    if wage.any (fun w => w.signed != signed) then
      throw s!"{a.path}.prohlaseni musí odpovídat prohlášení u mzdy téhož plátce"
    if wage.isSome && (a.fields.get? "osobni").isSome then
      throw s!"{a.path}.osobni: společné měsíční slevy zadejte u mzdy téhož plátce"
    if signed && (result.any (fun (g : AgreementMonth) => g.signed && g.month == month) ||
        wages.any (fun w => w.signed && w.month == month && w.payer != some payer)) then
      throw s!"{a.path}.prohlaseni je již u jiného plátce v tomto měsíci"
    let .arr pay := a.field "odmeny" .null | throw s!"{a.path}.odmeny musí být seznam"
    let earnings ← pay.toList.mapM fun v => do
      let some n := natValue v | throw s!"{a.path}.odmeny musí být v celých nezáporných Kč"
      pure (n : Int)
    result := { payer, month, earnings, signed, personal := ← parsePersonal a true } :: result
  return result.reverse

def parseObzp (p : Params) (j : InputObj) : Except String (Option (List Int)) := do
  if (j.fields.get? "obzp").isNone then return none
  let a ← j.object "obzp" ["trvalyPobyt", "zamestnani", "osvc", "stat"]
  if (a.fields.get? "trvalyPobyt").isNone then throw s!"{a.path}.trvalyPobyt je povinné"
  let resident ← flag a "trvalyPobyt"
  let covered (key : String) : Except String (List (Fin 12)) := do
    let some ms ← claimMonths a key false | throw s!"{a.path}.{key} je povinné i pro prázdný seznam"
    return ms
  let employee ← covered "zamestnani"
  let selfEmployed ← covered "osvc"
  let state ← covered "stat"
  return some ((List.finRange 12).map fun m =>
    CzLaw.ZdravotniPojistne.Obzp.monthlyPremium p resident (employee.contains m) (selfEmployed.contains m) (state.contains m))

/-- Polozka zapoctu vcetne puvodu ve vstupnim seznamu pred rozdelenim podle zakladu. -/
structure CreditSource extends GeneralSource where
  state : String
  index : Nat

structure Variant where
  name : String
  input : Json
  /-- Sloupec zakladni varianty, proti ktere tabulka vypise rozdil. -/
  base : Option Nat := none
  cooperation : Bool := false
  forms : Bool := false
  changes : List Change := []
  separateIncome : Int := 0
  taxpayer : Taxpayer
  flow : Option CashFlow
  premiums : Premiums
  flat : Option FlatRegime
  payments : Option TaxPayments
  wages : List MonthlyWage
  /-- Pojistne z `mzdyPoMesicich`, prazdne pri rocnim udaji `zamestnani`. -/
  insurance : List WageInsurance := []
  agreements : List AgreementMonth
  includeWithholding : Bool
  /-- § 4 odst. 1 pism. a) a b): datovane prodeje nemovitych veci pro vypis dne osvobozeni. -/
  properties : List PropertySale := []
  /-- § 38f: zahranicni prijmy pro prosty zapocet v obecnem a v samostatnem zakladu dane. -/
  foreignGeneral : List CreditSource := []
  foreignSeparate : List CreditSource := []
  obzp : Option (List Int)
  concurrent : Option Bool
  signed : Option Bool

structure Assessment where
  variant : Variant
  tax : Option Result := none
  taxBalance : Option Int := none
  /-- Srazka nebo samostatna zaloha nezahrnuta do rocni dane. -/
  agreementTax : Option Int := none
  wageTax : Option Int := none
  health : Option (Nat × ZdravotniPojistne.Osvc.Result) := none
  pension : Option (ActivityYear × SocialniPojistne.Osvc.Result) := none
  flat : Option Zdp.PausalniRezim.Result := none
  balances : Option CzLaw.Zdp.PausalniRezim.Balances := none
  /-- § 38a: posledni znama danova povinnost a zalohy na dalsi zalohove obdobi. -/
  advances : Option (Int × List Advance) := none
  /-- § 38f: zapocet v obecnem zakladu, v samostatnem zakladu a nezapoctena dan. -/
  credit : Option (Rat × Rat × Rat) := none

def Assessment.outsideTax (r : Assessment) : Int := r.agreementTax.getD 0 + r.wageTax.getD 0

/-- § 6 odst. 4: mzdy a DPP se srazkou nebo samostatnou zalohou zahrnute rocni volbou do priznani. -/
def Variant.includedSeparate (v : Variant) (p : Params) : Int :=
  if v.includeWithholding then
    ((v.wages.filter (·.separate p)).map (·.gross)).sum + agreementWages v.agreements true p - agreementWages v.agreements false p
  else 0

def Variant.annualEmployment (v : Variant) (p : Params) : Int :=
  v.taxpayer.employment + agreementWages v.agreements false p + v.includedSeparate p

/-- § 38a odst. 5: podil zamestnani pro zalohy bez prijmu, ze kterych platce nemel srazet zalohy. -/
def Variant.employmentShare (v : Variant) (p : Params) (t : Taxpayer) : Rat :=
  advanceShare t (withoutAdvanceDuty p (v.includedSeparate p))

/-- § 38g a § 7a: prijmy v samostatnem zakladu zustavaji zdanitelnymi prijmy § 8. -/
def Variant.forIncomeTests (v : Variant) : Taxpayer :=
  { v.taxpayer with capital := { v.taxpayer.capital with other := v.taxpayer.capital.other + v.separateIncome } }

def filingLabel (p : Params) (a : Assessment) : String := Id.run do
  let v := a.variant
  let agreements := v.agreements.filter fun g => !(g.finalWithholding p) && 0 < g.earnings.sum
  let wages := v.wages.filter (fun w => 0 < w.gross && !w.separate p)
  let payers := wages.map (fun w => (w.month, w.payer)) ++ agreements.map (fun g => (g.month, some g.payer))
  let overlap := payers.any fun (m, p) => payers.any fun (n, q) => m == n && p != q
  let complete := v.taxpayer.employment = 0 || !wages.isEmpty
  let knownUnsigned := agreements.any (!·.signed) || wages.any (!·.signed)
  let signed := if knownUnsigned then some false else v.signed.orElse fun _ =>
    if complete then some true else none
  let employers := v.concurrent.orElse fun _ => if complete && !overlap then some false else none
  let t := { v.forIncomeTests with employment := v.taxpayer.employment + agreementWages agreements false p }
  return match filingReason t employers signed (a.flat.map (·.amounts.isSome)) p with
    | .lowIncome => "ne (do limitu)"
    | .employeeExemption => "ne (vyjimka zamestnance)"
    | .flatTax => "ne (pausalni dan)"
    | .loss => "ano (danova ztrata)"
    | .grossIncome => "ano (prijmy nad limit)"
    | .otherIncome => "ano (dalsi prijmy)"
    | .concurrent => "ano (soubeh platcu)"
    | .unsigned => "ano (bez prohlaseni)"
    | .failedFlat => "ano (nesplneni § 7a)"
    | .needEmployers => "chybi soubeh platcu"
    | .needDeclarations => "chybi prohlaseni"

/-- § 7a: vysledek testu rozhodne mezi castkami pasma a beznym priznanim s obema prehledy. -/
def Variant.assess (v : Variant) (p : Params) : Except String Assessment := do
  let assessPension (year : ActivityYear) := do
    let eligible := v.premiums.retirementMonths.getD 0
    if year.worked < eligible then throw "starobniDuchodMesicu přesahuje počet měsíců výkonu"
    let some r := CzLaw.SocialniPojistne.Osvc.computeYear p year v.taxpayer v.premiums.startHistory v.premiums.employeeBase eligible
      (if v.premiums.choices == {} then none else some v.premiums.choices)
      | throw (if v.premiums.choices.chosenBase.isSome then
          "duchodovyUrcenyZaklad vyžaduje účast na pojištění a částku od povinného základu do ročního maxima"
        else "nenulový dílčí základ § 7 nelze rozdělit bez započteného měsíce pro § 10 nebo § 5b")
    pure (year, r)
  let withheld := if v.agreements.isEmpty then none else some (v.agreements.map (·.withheld p)).sum
  let wageWithheld := if v.wages.isEmpty then none else some (v.wages.map (·.withheld p)).sum
  let credit := if v.includeWithholding then withheld.getD 0 + wageWithheld.getD 0 else 0
  let outside (tax : Int) := if v.includeWithholding then 0 else tax
  let agreementTax := withheld.map outside
  let wageTax := wageWithheld.map outside
  let taxInput := { v.taxpayer with
    employment := v.annualEmployment p,
    withheld := v.taxpayer.withheld || credit > 0 }
  let credited := !(v.foreignGeneral.isEmpty && v.foreignSeparate.isEmpty)
  if let some f := v.flat then
    if credited then throw "zapocetZahranicniDane je určen pro běžný režim"
    if v.premiums.healthSchedule.isSome then throw "zdravotniZalohy jsou určeny pro běžný režim po celý rok"
    if v.premiums.pensionSchedule.isSome then throw "duchodoveZalohy jsou určeny pro běžný režim po celý rok"
    let flat := Zdp.PausalniRezim.compute p f.chosen f.months
      { v.forIncomeTests with employment := v.taxpayer.employment + agreementWages v.agreements false p } f.notified f.surcharge
    let surcharge := if f.surcharge then CzLaw.Zdp.PausalniRezim.surchargeTotal f.months else 0
    if flat.amounts.isSome && v.premiums.choices != {} then throw "důchodové volby jsou určeny pro běžný režim"
    if flat.amounts.isSome && v.taxpayer.selfEmployed.transition.isSome then
      throw "osvc.prechod patří do roku před změnou, ne do roku s dani rovnou paušální dani"
    if flat.amounts.isSome then return { variant := v, flat := some flat, agreementTax := withheld, wageTax := wageWithheld }
    -- MODEL: [failed-default.main] bez udaju pro prehled predpokladame hlavni cinnost v mesicich rezimu a zadne vyloucene mesice.
    let (year, pension) ← assessPension (v.premiums.pension.getD (.single .main { worked := f.months }))
    let r := CzLaw.Zdp.PausalniRezim.settleAfterFlat p taxInput pension (f.paid.map fun a => { a with otherTax := a.otherTax + credit }) v.separateIncome surcharge
    let liability := if f.surcharge then CzLaw.Zdp.PausalniRezim.liabilityWithSurcharge p taxInput surcharge
      else lastKnownLiability p taxInput
    return {
      advances := some (liability, incomeTaxAdvances liability (v.employmentShare p taxInput))
      variant := v, flat := some flat, agreementTax, wageTax, tax := some r.tax, pension := some (year, r.pension)
      health := some (CzLaw.ZdravotniPojistne.Osvc.minimumMultiple, r.health), balances := r.balances, taxBalance := r.balances.map (·.tax) }
  if v.premiums.retirementMonths.isSome && v.premiums.pension.isNone then
    throw "starobniDuchodMesicu vyžaduje měsíce důchodového pojištění"
  let withPayments := { taxInput with withheld := taxInput.withheld || v.payments.any (·.withheld > 0) }
  let c := computeCredited p withPayments v.separateIncome
    (v.foreignGeneral.map (·.toForeignIncome)) (v.foreignSeparate.map (·.toForeignIncome))
    (if v.forms then roundedRatio else id)
  let tax := if credited then c.result else compute p withPayments v.separateIncome
  let general := v.forms && !v.foreignGeneral.isEmpty
  let ratios := if general then v.foreignGeneral.filterMap fun f =>
      ratioChange (taxBase withPayments) f.toForeignIncome f.state f.index
    else []
  -- Pri zmene zakladu po vylouceni § 10 nema prepocitany koeficient vlastni radek 324.
  let ratio := if v.forms && partial10 taxInput == 0 && v.foreignGeneral.all (·.income10 == 0)
    then roundedRatio else id
  let liability := lastKnownLiability p taxInput (v.foreignGeneral.map (·.toGeneralSource)) ratio
  let advances := (liability, incomeTaxAdvances liability (v.employmentShare p taxInput))
  let assessed := { v with changes := v.changes ++ ratios }
  return {
    credit := if credited then some (c.generalCredit, c.separateCredit, c.unclaimed) else none
    advances := some advances
    variant := assessed, agreementTax, wageTax, tax := some tax, taxBalance := v.payments.map (fun a => a.balance tax.annualNet - credit)
    health := v.premiums.health.map fun m => (m, ZdravotniPojistne.Osvc.compute p m v.taxpayer)
    pension := ← v.premiums.pension.mapM assessPension }

def rows : List (String × (Result → Rat)) := [
  ("dilci zaklad § 6", fun r => r.partial6),
  ("dilci zaklad § 7", fun r => r.partial7),
  ("dilci zaklad § 8", fun r => r.partial8),
  ("dilci zaklad § 9", fun r => r.partial9),
  ("dilci zaklad § 10", fun r => r.partial10),
  ("nevyuzita letosni ztrata", fun r => r.unusedLoss),
  ("zaklad dane § 5", fun r => r.taxBase),
  ("nezdanitelne casti § 15", fun r => r.deductions),
  ("zaklad zaokr. § 16/2", fun r => r.reducedBase),
  ("dan § 16", fun r => r.tax16),
  ("narok na slevy § 35ba", fun r => r.credits35ba),
  ("uplatnene slevy § 35ba", fun r => r.tax16 - r.taxAfterCredits),
  ("dan po slevach § 35ba", fun r => r.taxAfterCredits),
  ("narok na zvyhodneni § 35c", fun r => r.childBenefit),
  ("uplatnena sleva na dite", fun r => r.childCredit),
  ("rocni narok na bonus", fun r => r.annualBonus),
  ("dan poplatnika § 16ab", fun r => r.taxComputed),
  ("predepsana dan § 38b", fun r => r.taxDue),
  ("rocni dan minus narok na bonus", fun r => r.annualNet)]

def healthMonthsLabel := "zdravotni: mesicu s minimem § 3a"

def healthRows : List (String × (ZdravotniPojistne.Osvc.Result → Rat)) := [
  ("zdravotni: 50 % zakladu § 7", fun r => r.assessmentBase),
  ("zdravotni: minimalni zaklad § 3a", fun r => r.minimumBase),
  ("zdravotni: vymerovaci zaklad § 3a", fun r => r.premiumBase),
  ("zdravotni: pojistne OSVC § 2", fun r => r.premium)]

def pensionMonths (field : ActivityMonths → Nat) : ActivityYear → String
  | .single _ m => toString (field m)
  | .mixed m s => s!"{field m} + {field s}"

abbrev PensionRow := String × (ActivityYear → SocialniPojistne.Osvc.Result → String)

/-- Ve smisenem roce jsou pocty mesicu v poradi hlavni + vedlejsi. Pomlcka znaci, ze se dany
udaj pro variantu nepouzije. -/
def pensionRows (showMixed : Bool) : List PensionRow :=
  let months : List PensionRow := [
    ("duchodove: druh cinnosti § 9", fun i _ => match i with
      | .single .main _ => "hlavni"
      | .single .secondary _ => "vedlejsi"
      | .mixed .. => "hlavni + vedlejsi"),
    ("duchodove: mesicu cinnosti § 5b", fun i _ => pensionMonths (·.forBase) i),
    ("duchodove: mesicu pro ucast § 10", fun i r =>
      if r.decisiveAmount.isSome then pensionMonths (·.forParticipation) i else "-")]
  let split : List PensionRow := [
    ("duchodove: mesicu vykonu § 9", fun i _ => pensionMonths (·.worked) i),
    ("duchodove: prijem vedlejsi pro ucast § 10", fun _ r => (r.mixed.map fun m => fmtAmount m.secondaryIncome).getD "-"),
    ("duchodove: danovy zaklad hlavni § 5b", fun _ r => (r.mixed.map fun m => fmtAmount m.mainTaxBase).getD "-"),
    ("duchodove: danovy zaklad vedlejsi § 5b", fun _ r => (r.mixed.map fun m => fmtAmount m.secondaryTaxBase).getD "-")]
  months ++ (if showMixed then split else []) ++ [
  ("duchodove: rozhodna castka § 10", fun _ r => (r.decisiveAmount.map fmt).getD "-"),
  ("duchodove: ucast na pojisteni § 10", fun _ r => match r.mixed with
    | some m => if m.secondaryInsured then "hlavni i vedlejsi" else "jen hlavni"
    | none => if r.participates then "ano" else "ne"),
  ("duchodove: 55 % zakladu § 7", fun _ r => fmtAmount r.assessmentBase),
  ("duchodove: minimalni zaklad § 5b", fun _ r => if r.participates then fmt r.minimumBase else "-"),
  ("duchodove: vymerovaci zaklad § 5b", fun _ r => fmtAmount r.premiumBase),
  ("duchodove: pojistne OSVC § 7/1", fun _ r => fmt r.premium)]

def bandList (bands : List Zdp.PausalniRezim.Band) : String :=
  if bands.isEmpty then "-" else ", ".intercalate (bands.map fun b => toString b.number)

/-- Radky pausalniho rezimu. Neni-li dan rovna pausalni dani, uvede radek § 7a/1 nesplnene pismeno
a radky rocnich castek maji pomlcku. -/
abbrev FlatRow := String × (FlatRegime → Zdp.PausalniRezim.Result → String)

def flatRows (p : Params) : List FlatRow :=
  let amount (field : Zdp.PausalniRezim.Amounts → String) (r : Zdp.PausalniRezim.Result) :=
    (r.amounts.map field).getD "-"
  let head : List FlatRow := [("pausalni: rozhodne prijmy § 2a/5", fun _ r => fmtAmount r.income),
   ("pausalni: pripustna pasma § 2a/5", fun _ r => bandList r.admissible),
   ("pausalni: zvolene pasmo § 2a/1", fun f _ => toString f.chosen.number),
   ("pausalni: oznamene pasmo § 38ldb", fun f _ => (f.notified.map (toString ·.number)).getD "-"),
   ("pausalni: mesicu v rezimu § 7a/6", fun f _ => toString f.months),
   ("pausalni: mesicni zaloha § 38lk", fun _ r => fmt r.monthlyAdvance)]
  -- Radek prirazky nesou jen obdobi, ve kterych § 2b plati, aby se vystupy drivejsich let nemenily.
  let surcharge : List FlatRow := if p.period.from2027 then
    [("pausalni: prirazka za rok § 2b a § 16ab/4", fun f _ =>
      if f.surcharge then fmt (CzLaw.Zdp.PausalniRezim.surchargeTotal f.months) else "-")] else []
  let tail : List FlatRow := [
   ("pausalni: uhrn zaloh § 38lk", fun _ r => fmt r.advances),
   ("pausalni: dan rovna pausalni § 7a/1", fun _ r =>
     if r.amounts.isSome then "ano" else if r.onlyMinorOtherIncome then "ne (pism. a)"
     else if r.failures.contains .bandIncome then "ne (pism. a, b)" else "ne (pism. b)"),
   ("pausalni: posuzovana pasma § 7a", fun _ r => bandList r.considered),
   ("pausalni: duvody § 7a", fun _ r => if r.failures.isEmpty then "-" else
     String.intercalate ", " (r.failures.map fun
       | .bandIncome => "prijmy nad pasmo"
       | .employment => "zamestnani"
       | .otherIncome => "uhrn § 8 az 10")),
   ("pausalni: pasmo pausalni dane § 7a/6", fun _ => amount fun a => toString a.band.number),
   ("pausalni: pausalni dan § 7a/6", fun _ => amount fun a => fmt a.tax),
   ("pausalni: duchodove pojistne § 5b/3", fun _ => amount fun a => fmt a.pension),
   ("pausalni: zdravotni pojistne § 3a/5", fun _ => amount fun a => fmt a.health),
   ("pausalni: dan a pojistne za rok", fun _ => amount fun a => fmt a.total),
   ("pausalni: rozdil rocniho modelu proti zaloham", fun _ r => (r.settlement.map fmt).getD "-"),
   ("pausalni: saldo pri radne uhrade stejneho pasma", fun f r =>
     ((r.costIfPaidInFull f.chosen).map fun cost => fmt (cost - r.advances)).getD "-")]
  head ++ surcharge ++ tail

/-- Skutecne zaplacene casti pausalnich zaloh a vysledky priznani a obou prehledu. -/
def balanceRows : List (String × (CzLaw.Zdp.PausalniRezim.PaidAdvances → CzLaw.Zdp.PausalniRezim.Balances → Int)) := [
  ("z pausalnich zaloh: dan (r. 86)", fun a _ => a.flatTax),
  ("z pausalnich zaloh: duchodove", fun a _ => a.flatPension),
  ("z pausalnich zaloh: zdravotni", fun a _ => a.flatHealth),
  ("vyporadani: doplatek/preplatek DPFO", fun _ b => b.tax),
  ("vyporadani: doplatek/preplatek duchodove", fun _ b => b.pension),
  ("vyporadani: doplatek/preplatek zdravotni", fun _ b => b.health)]

def advanceLabels : List String :=
  ["zalohy § 38a: posledni znama povinnost", "zalohy § 38a: pocet v dalsim obdobi", "zalohy § 38a: vyse jedne zalohy"]

/-- Zalohy na dalsi zalohove obdobi. Varianta s dani rovnou pausalni dani je neplati a ma pomlcky. -/
def advanceCells (r : Assessment) : List String :=
  match r.advances with
  | some (liability, advances) =>
    [fmt liability, toString advances.length, ((advances.head?.map fun a => fmt a.amount).getD "-")]
  | none => ["-", "-", "-"]

def balanceLabels : List String := ["doplatek/preplatek DPFO (r. 91)", "podat priznani § 38g"]
def spouseLabels : List String := ["sleva na manzela § 35bb"]
def separateLabels : List String := ["samostatny zaklad § 16a", "dan ze samostatneho zakladu § 16a"]
def transitionLabels : List String := ["uprava zakladu § 23/8"]
def propertyLabels (count : Nat) : List String :=
  ["nemovitosti: prijem z prodeje", "nemovitosti: osvobozeny prijem", "nemovitosti: zaklad § 10"]
    ++ (List.range count).map (fun i => s!"nemovitost {i + 1}: osvobozeno od")
def transferKinds : List (String × (Other → Transfers) × Int) :=
  [("CP", Other.securities, securitiesExemptLimit), ("krypto", Other.crypto, cryptoExemptLimit),
   ("podily", Other.interests, 0)]

def transferLabels (kind : String) : List String :=
  ["osvobozeno", "po testu prijmy", "po testu vydaje", "ostatni prijmy", "ostatni vydaje"].map
    fun field => s!"{kind}: {field}"

def creditLabels : List String :=
  ["zapocet § 38f: obecny zaklad", "zapocet § 38f: samostatny zaklad", "zapocet § 38f: nezapocteno"]
def lossLabels (year : Nat) : List String := [s!"ztrata {year}: uplatneno", s!"ztrata {year}: pro dalsi rok"]
def wageLabels (month : Nat) : List String := [s!"mzda {month}: zaloha pred slevami", s!"mzda {month}: zaloha po slevach", s!"mzda {month}: bonus na dite",
  s!"mzda {month}: socialni zamestnance", s!"mzda {month}: zdravotni zaklad", s!"mzda {month}: doplatek zdravotniho",
  s!"mzda {month}: zdravotni zamestnance", s!"mzda {month}: cista mzda",
  s!"mzda {month}: naklad zamestnavatele", s!"mzda {month}: druh dane", s!"mzda {month}: srazka"]
def agreementLabels (payer month : Nat) : List String :=
  ["ucast", "druh dane", "srazka", "zaloha", "bonus"].map fun label => s!"DPP {payer}/{month}: {label}"
def wageTotalLabels : List String := ["mzdy: uhrn zaloh", "mzdy: uhrn bonusu", "mzdy: socialni zamestnance",
  "mzdy: zdravotni zamestnance", "mzdy: uhrn cistych mezd", "mzdy: socialni zamestnavatele", "mzdy: zdravotni zamestnavatele",
  "mzdy: pojistne zamestnavatele", "mzdy: naklad zamestnavatele",
  "mzdy: dan mimo rocni DPFO", "mzdy a DPP: uhrn srazek"]
/-- Dvanact zaloh, jejich soucet a vyrovnani se zaplacenymi zalohami pro zdravotni nebo duchodove pojistne. -/
def scheduleLabels (premium : String) : List String :=
  (List.range' 1 12).map (fun m => s!"{premium}: zaloha {m}") ++
    [s!"{premium}: soucet povinnych zaloh", s!"{premium}: doplatek/preplatek"]
def discountLabels : List String := ["duchodove: pred slevou", "duchodove: pomerny zaklad § 14bb", "duchodove: sleva § 14bb"]
def startLabels : List String := ["duchodove: zprosteni zaloh za zahajeni § 14/9"]
def choiceLabels : List String := ["duchodove: prihlaska k ucasti § 10/4", "duchodove: urceny zaklad § 5b/1",
  "duchodove: navic proti povinnemu"]
def obzpLabels : List String := (List.range' 1 12).map (fun m => s!"OBZP: mesic {m}") ++ ["OBZP: rok"]
def agreementTaxLabels := ["DPP: dan mimo rocni DPFO"]
def flowLabels : List String := ["penezni tok po rocni DPFO"]
def netLabels : List String := ["penezni tok po DPFO a pojistnem"]
def paidCashLabels : List String := ["penezni tok pri radne uhrade stejneho pasma"]

/-- Vsechny radky, ktere tabulka umi zobrazit, s jednim zastupcem za mesic, platce, rok ztraty a nemovitost.
Slouzi prehledu, ktere radky porovnava aspon jeden vnejsi pripad. -/
def allRowLabels (p : Params) : List String :=
  rows.map Prod.fst ++ balanceLabels ++ spouseLabels ++ separateLabels ++ advanceLabels ++ transitionLabels ++ propertyLabels 1
    ++ transferKinds.flatMap (transferLabels ·.1) ++ creditLabels ++ lossLabels p.year ++ wageLabels 1 ++ agreementLabels 1 1 ++ agreementTaxLabels ++ wageTotalLabels
    ++ healthMonthsLabel :: healthRows.map Prod.fst ++ scheduleLabels "zdravotni" ++ (pensionRows true).map Prod.fst
    ++ discountLabels ++ startLabels ++ choiceLabels ++ scheduleLabels "duchodove" ++ obzpLabels
    ++ (flatRows p).map Prod.fst ++ balanceRows.map Prod.fst ++ flowLabels ++ netLabels ++ paidCashLabels

/-- Radky pojistneho a penezniho toku se zobrazi, jen kdyz je aspon jedna varianta zada.
Varianta bez udaje ma v takovem radku pomlcku. Penezni tok po pojistnem odecita ta pojistna,
o ktera varianta zada. Je-li dan varianty rovna pausalni dani, maji radky bezne DPFO pomlcku
a penezni tok odecita pausalni dan a pausalni pojistna. -/
def tableColumns (p : Params) (vs : List Assessment) (includeZeroAdvances : Bool := false) :
    List String × List (List String) := Id.run do
  let months := (List.range' 1 12).filter fun m => vs.any fun a => a.variant.wages.any (·.month == m)
  let wageRows := months.flatMap wageLabels
  let lossYears := (vs.flatMap fun a => a.variant.taxpayer.priorLosses.map (·.year)).eraseDups
  let lossRows := lossYears.flatMap lossLabels
  let groups := ((vs.flatMap fun a => a.variant.agreements.map fun g => (g.payer, g.month))).eraseDups
  let agreementRows := groups.flatMap fun (payer, month) => agreementLabels payer month
  let showObzp := vs.any (·.variant.obzp.isSome)
  let showSeparate := vs.any (·.variant.separateIncome > 0)
  let showSpouse := vs.any (·.variant.taxpayer.personal.spouseWithToddler)
  let showAdvances := vs.any fun r =>
    r.advances.any (fun a => includeZeroAdvances || !a.2.isEmpty) || !r.variant.foreignGeneral.isEmpty
  let showTransition := vs.any (·.variant.taxpayer.selfEmployed.transition.isSome)
  let transfers := transferKinds.filter fun (_, field, _) => vs.any fun a =>
    let s := field a.variant.taxpayer.other
    s.annualTotal.getD s.proceeds > 0 || s.excludedProceeds > 0
  let showCredit := vs.any (·.credit.isSome)
  let propertyCount := (vs.map (·.variant.properties.length)).foldl max 0
  let showFlow := vs.any (·.variant.flow.isSome)
  let showHealthSchedule := vs.any (·.variant.premiums.healthSchedule.isSome)
  let showHealth := vs.any (·.health.isSome)
  let showPensionSchedule := vs.any (·.variant.premiums.pensionSchedule.isSome)
  let showChoices := vs.any fun r => r.pension.isSome && r.variant.premiums.choices != {}
  let showPension := vs.any (·.pension.isSome)
  let pensionFields := pensionRows (vs.any fun r => r.pension.any (·.2.mixed.isSome))
  let showDiscount := vs.any fun r => r.pension.isSome && r.variant.premiums.retirementMonths.isSome
  let showStart := vs.any fun r => r.pension.isSome && r.variant.premiums.startHistory.isSome
  let showFlat := vs.any (·.flat.isSome)
  let showBalances := vs.any (fun v => v.flat.isSome && v.tax.isSome)
  let showNet := showFlow && (showHealth || showPension || showFlat || showObzp || vs.any (!·.variant.insurance.isEmpty))
  let paidCash (r : Assessment) : Option Int := do
    let flow ← r.variant.flow
    let f ← r.variant.flat
    let cost ← (← r.flat).costIfPaidInFull f.chosen
    return flow.receipts - flow.payments - cost - (r.variant.obzp.getD []).sum - r.outsideTax
  let showPaidCash := vs.any fun r => (paidCash r).isSome
  let shown (condition : Bool) (labels : List String) : List String := if condition then labels else []
  let labels := ["Varianta"] ++ rows.map Prod.fst ++ balanceLabels ++ shown showSpouse spouseLabels
    ++ shown showSeparate separateLabels
    ++ shown showAdvances advanceLabels ++ shown showTransition transitionLabels
    ++ shown (propertyCount > 0) (propertyLabels propertyCount)
    ++ transfers.flatMap (transferLabels ·.1) ++ shown showCredit creditLabels
    ++ lossRows ++ wageRows ++ agreementRows ++ shown (!groups.isEmpty) agreementTaxLabels ++ shown (!months.isEmpty) wageTotalLabels
    ++ shown showHealth (healthMonthsLabel :: healthRows.map Prod.fst)
    ++ shown showHealthSchedule (scheduleLabels "zdravotni")
    ++ shown showPension (pensionFields.map Prod.fst)
    ++ shown showDiscount discountLabels ++ shown showStart startLabels ++ shown showChoices choiceLabels
    ++ shown showPensionSchedule (scheduleLabels "duchodove")
    ++ shown showObzp obzpLabels
    ++ shown showFlat ((flatRows p).map Prod.fst)
    ++ shown showBalances (balanceRows.map Prod.fst)
    ++ shown showFlow flowLabels ++ shown showNet netLabels ++ shown showPaidCash paidCashLabels
  let mut columns := #[]
  for (r, i) in vs.zipIdx do
    let v := r.variant
    let flatAmounts := r.flat.bind (·.amounts)
    let values := rows.map fun (_, field) => (r.tax.map (fmtAmount ∘ field)).getD "-"
    let health := if !showHealth then [] else match r.health with
      | some (months, premium) => toString months :: healthRows.map fun (_, field) => fmtAmount (field premium)
      | none => List.replicate (healthRows.length + 1) "-"
    let schedule := if !showHealthSchedule then [] else match v.premiums.healthSchedule, r.health with
      | some s, some (_, annual) => s.advances.map fmt ++ [fmt s.advances.sum,
          (s.paid.map fun paid => fmt (CzLaw.ZdravotniPojistne.Osvc.advanceBalance annual.premium paid)).getD "-"]
      | _, _ => List.replicate 14 "-"
    let pension := if !showPension then [] else match r.pension with
      | some (input, premium) => pensionFields.map fun (_, cell) => cell input premium
      | none => pensionFields.map fun _ => "-"
    let discount := if !showDiscount then [] else match r.pension with
      | some (_, a) => [fmt (a.premium + a.discount), fmtAmount a.retirementBasis, fmt a.discount]
      | none => ["-", "-", "-"]
    let exemption := if !showStart then [] else [match r.pension, v.premiums.startHistory with
      | some _, some h => if h.advanceExempt p v.flat.isSome then "ano" else "ne"
      | _, _ => "-"]
    let choices := if !showChoices then [] else match r.pension with
      | some (year, a) =>
        let c := v.premiums.choices
        let mandatory := CzLaw.SocialniPojistne.Osvc.computeYear p year v.taxpayer v.premiums.startHistory
          v.premiums.employeeBase (v.premiums.retirementMonths.getD 0)
        [if c.enrolled then "ano" else "ne", (c.chosenBase.map fmt).getD "-",
          (mandatory.map fun m => fmt (a.premium - m.premium)).getD "-"]
      | none => ["-", "-", "-"]
    let pensionSchedule := if !showPensionSchedule then [] else match v.premiums.pensionSchedule, r.pension with
      | some s, some (_, annual) => s.advances.map fmt ++ [fmt s.advances.sum,
          (s.paid.map fun paid => fmt (CzLaw.SocialniPojistne.Osvc.settlement annual.premium paid 0)).getD "-"]
      | _, _ => List.replicate 14 "-"
    let obzp := if !showObzp then [] else match v.obzp with
      | some amounts => (amounts ++ [amounts.sum]).map fmt
      | none => List.replicate 13 "-"
    let flat := if !showFlat then [] else match v.flat, r.flat with
      | some regime, some r => (flatRows p).map fun (_, cell) => cell regime r
      | _, _ => (flatRows p).map fun _ => "-"
    let balances := if !showBalances then [] else match v.flat.bind (·.paid), r.balances with
      | some a, some b => balanceRows.map fun (_, field) => fmt (field a b)
      | _, _ => List.replicate balanceRows.length "-"
    let afterTax := v.flow.bind fun f => match flatAmounts with
      | some a => some (Zdp.PausalniRezim.cashAfterTax f a)
      | none => r.tax.map f.afterTax
    let afterTax := afterTax.map (· - r.outsideTax)
    let premiums := match flatAmounts with
      | some a => [a.pension, a.health]
      | none => r.health.toList.map (ZdravotniPojistne.Osvc.Result.premium ∘ Prod.snd) ++
          r.pension.toList.map (SocialniPojistne.Osvc.Result.premium ∘ Prod.snd)
    let premiums := premiums ++ v.obzp.toList.map List.sum ++ v.insurance.map (·.employee)
    let flow := if showFlow then [(afterTax.map fmt).getD "-"] else []
    let net := if !showNet then [] else
      [if premiums.isEmpty then "-" else (afterTax.map fun n => fmt (n - premiums.sum)).getD "-"]
    -- Pri dani rovne pausalni se nic neodecita, ale lhuta ztraty bezi dal.
    let uses := if r.tax.isSome then lossUses p v.taxpayer else applyLosses p.year 0 v.taxpayer.priorLosses
    let lossCells := lossYears.flatMap fun y =>
      match uses.find? (·.year == y) with
      | some u => [if r.tax.isSome then fmtAmount u.used else "-", fmtAmount u.nextYear]
      | none => ["-", "-"]
    let taxKind (separate : Bool) :=
      if !separate then "zaloha" else if p.period.from2027 then "samostatna zaloha" else "srazka"
    let slips := v.wages.map fun w => (w.month, w.slip p v.agreements)
    -- Cista mzda mesice se spolecnou zalohou z dohody by michala dva prijmy, proto ma pomlcku.
    let netWage (i : WageInsurance) : Option Int := do
      let s ← slips.lookup i.month
      let w ← v.wages.find? (·.month == i.month)
      if v.agreements.any (w.joint p) then none else some (i.gross - i.employee - s.advance + s.bonus - w.withheld p)
    let wageCells := months.flatMap fun m =>
      match slips.lookup m, v.insurance.find? (·.month == m), v.wages.find? (·.month == m) with
      | some s, some i, some w => [fmt s.gross, fmt s.advance, fmt s.bonus, fmt i.employeeSocial,
          fmt i.health.base, fmt i.health.topUp, fmt i.health.employee,
          ((netWage i).map fmt).getD "-", fmt i.cost, taxKind (w.separate p), fmt (w.withheld p)]
      | _, _, _ => List.replicate (wageLabels m).length "-"
    let agreementCells := groups.flatMap fun (payer, month) =>
      match v.agreements.find? (fun g => g.payer == payer && g.month == month) with
      | none => List.replicate 5 "-"
      | some g =>
        let joint := v.wages.any (·.joint p g)
        [if g.insured p then "ano" else "ne",
          taxKind (g.finalWithholding p), fmt (g.withheld p)]
          ++ (if joint then ["ve mzde", "ve mzde"] else [fmt (g.slip p).advance, fmt (g.slip p).bonus])
    let wageTotals := if months.isEmpty then [] else if v.wages.isEmpty then List.replicate wageTotalLabels.length "-"
      else [fmt (slips.map (·.2.advance)).sum, fmt (slips.map (·.2.bonus)).sum,
        fmt (v.insurance.map (·.employeeSocial)).sum, fmt (v.insurance.map (·.health.employee)).sum,
        ((v.insurance.mapM netWage).map fun nets => fmt nets.sum).getD "-",
        fmt (v.insurance.map (·.companySocial)).sum, fmt (v.insurance.map (·.health.employer)).sum,
        fmt (v.insurance.map (·.company)).sum, fmt (v.insurance.map (·.cost)).sum,
        (r.wageTax.map fmt).getD "-", fmt ((v.wages.map (·.withheld p)).sum + (v.agreements.map (·.withheld p)).sum)]
    let cells := [s!"{i + 1}. {v.name}"] ++ values ++ [(r.taxBalance.map fmt).getD "-", filingLabel p r]
      ++ (if showSpouse then [if r.tax.isSome then fmt (spouseCredit v.taxpayer.personal) else "-"] else [])
      ++ (if showSeparate then
      (if r.tax.isSome then [fmt v.separateIncome, fmt (separateTax v.separateIncome)] else ["-", "-"]) else []) ++ (if showAdvances then advanceCells r else [])
      ++ (if showTransition then [if r.tax.isSome && v.taxpayer.selfEmployed.transition.isSome
        then fmt v.taxpayer.selfEmployed.transitionAdjustment else "-"] else [])
      ++ (if propertyCount > 0 then
        let all := (v.properties.map (·.proceeds)).sum
        (if v.properties.isEmpty then ["-", "-", "-"] else
          [fmtAmount all, fmtAmount (all - v.taxpayer.other.property.proceeds), fmtAmount v.taxpayer.other.property.gain])
        ++ (List.range propertyCount).map fun i => match v.properties[i]? with
          | some sale => toString sale.firstExemptDay
          | none => "-"
        else [])
      ++ transfers.flatMap (fun (_, field, limit) => ((field v.taxpayer.other).breakdown limit).map fmtAmount)
      ++ (if showCredit then match r.credit with
        | some (general, separate, unclaimed) => [fmtAmount general, fmtAmount separate, fmtAmount unclaimed]
        | none => ["-", "-", "-"] else []) ++ lossCells ++ wageCells ++ agreementCells
      ++ (if groups.isEmpty then [] else [(r.agreementTax.map fmt).getD "-"]) ++ wageTotals ++ health ++ schedule ++ pension ++ discount ++ exemption ++ choices ++ pensionSchedule ++ obzp ++ flat ++ balances ++ flow ++ net
      ++ (if showPaidCash then [((paidCash r).map fmt).getD "-"] else [])
    columns := columns.push cells
  return (labels, columns.toList)

/-- Odvody a cisty tok z tehoz vymereni. Neuplatnene pojistne se do souctu nepocita. -/
def Assessment.totals (r : Assessment) : Int × Option Int := Id.run do
  let a := r.flat.bind (·.amounts)
  let tax := (a.map (·.tax)).orElse fun _ => r.tax.map (·.annualNet)
  let health := (a.map (·.health)).orElse fun _ => r.health.map (·.2.premium)
  let pension := (a.map (·.pension)).orElse fun _ => r.pension.map (·.2.premium)
  let total := tax.getD 0 + r.outsideTax + health.getD 0 + pension.getD 0 + (r.variant.obzp.map List.sum).getD 0
    + (r.variant.insurance.map (·.employee)).sum
  return (total, r.variant.flow.map fun f => f.receipts - f.payments - total)

/-- Penezni castky z tehoz vymereni pro strojove porovnani scenaru. Neuplatnene pojistne zustane null. -/
def Assessment.amounts (r : Assessment) : Json := Id.run do
  let a := r.flat.bind (·.amounts)
  let tax := (a.map (·.tax)).orElse fun _ => r.tax.map (·.annualNet)
  let health := (a.map (·.health)).orElse fun _ => r.health.map (·.2.premium)
  let pension := (a.map (·.pension)).orElse fun _ => r.pension.map (·.2.premium)
  let (total, cash) := r.totals
  let employee (field : WageInsurance → Int) : Json :=
    if r.variant.insurance.isEmpty then .null else toJson (r.variant.insurance.map field).sum
  return Json.mkObj [("danPoBonusu", toJson tax), ("danDppMimoPriznani", toJson r.agreementTax),
    ("danMzdyMimoPriznani", toJson r.wageTax),
    ("zdravotni", toJson health), ("duchodove", toJson pension),
    ("obzp", toJson (r.variant.obzp.map List.sum)),
    ("socialniZamestnance", employee (·.employeeSocial)), ("zdravotniZamestnance", employee (·.health.employee)),
    ("odvody", toJson total), ("tokPoOdvodech", toJson cash)]

/-- Rozdil odvodu a cisteho toku proti zakladni variante. Tok se porovna, jen kdyz ho maji obe varianty. -/
def baseDifference (vs : List Assessment) (r : Assessment) : Option (String × Int × Option Int) := do
  let b ← vs[← r.variant.base]?
  let (total, cash) := r.totals
  let (baseTotal, baseCash) := b.totals
  return (b.variant.name, total - baseTotal, do return (← cash) - (← baseCash))

def differenceLabels := ["zaklad varianty", "rozdil odvodu proti zakladu", "rozdil toku proti zakladu"]

def differenceCells (vs : List Assessment) (r : Assessment) : List String :=
  match baseDifference vs r with
    | some (name, total, cash) => [name, fmt total, (cash.map fmt).getD "-"]
    | none => ["-", "-", "-"]

def table (p : Params) (vs : List Assessment) : String := Id.run do
  let (labels, columns) := tableColumns p vs
  let showBase := vs.any (·.variant.base.isSome)
  let labels := labels ++ (if showBase then differenceLabels else [])
  let columns := if !showBase then columns else (columns.zip vs).map fun (cells, r) =>
    cells ++ differenceCells vs r
  let width (cells : List String) := (cells.map displayWidth).foldl max 0
  let mut lines := labels.map (padR (width labels))
  for cells in columns do
    let padded := cells.map (padL (width cells))
    lines := List.zipWith (fun line cell => line ++ " | " ++ cell) lines padded
  return "\n".intercalate lines ++ "\n"

/-- Platby vykazane v prubehu roku a zuctovani po jeho skonceni. -/
def Assessment.paymentAmounts (r : Assessment) (p : Params) : Json := Id.run do
  let v := r.variant
  let ordinaryHealthBalance := do
    let (_, annual) ← r.health
    let paid ← v.premiums.healthSchedule.bind (·.paid)
    return CzLaw.ZdravotniPojistne.Osvc.advanceBalance annual.premium paid
  let ordinaryPensionBalance := do
    let (_, annual) ← r.pension
    let paid ← v.premiums.pensionSchedule.bind (·.paid)
    return CzLaw.SocialniPojistne.Osvc.settlement annual.premium paid 0
  let wages := v.wages.flatMap fun w =>
    let slip := w.slip p v.agreements
    [(s!"mzda[{w.month}].zaloha", toJson slip.advance), (s!"mzda[{w.month}].bonus", toJson slip.bonus),
     (s!"mzda[{w.month}].srazka", toJson (w.withheld p))]
  let wages := wages ++ v.insurance.flatMap fun i =>
    [(s!"mzda[{i.month}].socialniZamestnance", toJson i.employeeSocial), (s!"mzda[{i.month}].zdravotniZamestnance", toJson i.health.employee),
     (s!"mzda[{i.month}].pojistneZamestnavatele", toJson i.company)]
  let agreements := v.agreements.flatMap fun g => Id.run do
    let key := s!"dpp[{g.payer}/{g.month}]"
    let withheld := (key ++ ".srazka", toJson (g.withheld p))
    if v.wages.any (·.joint p g) then return [withheld]
    let slip := g.slip p
    return [withheld, (key ++ ".zaloha", toJson slip.advance), (key ++ ".bonus", toJson slip.bonus)]
  return Json.mkObj <| [("pausalniZalohy", toJson (r.flat.map (·.advances))),
      ("doplatekDane", toJson r.taxBalance), ("doplatekDuchodove", toJson ((r.balances.map (·.pension)).orElse fun _ => ordinaryPensionBalance)),
      ("duchodoveMesicuVykonu", toJson (r.pension.map (·.1.worked))),
      ("duchodoveZalohy", toJson (v.premiums.pensionSchedule.map (·.advances))),
      ("doplatekZdravotni", toJson ((r.balances.map (·.health)).orElse fun _ => ordinaryHealthBalance)),
      ("zdravotniZalohy", toJson (v.premiums.healthSchedule.map (·.advances))), ("obzpPoMesicich", toJson v.obzp),
      ("posledniZnamaDan", toJson (r.advances.map (·.1))),
      ("zalohyDalsiObdobi", toJson (r.advances.map fun (_, advances) => advances.map fun (a : Advance) =>
        Json.mkObj [("mesic", toJson a.month), ("castka", toJson a.amount)]))]
      ++ wages ++ agreements

/-- Vyber pravidel podle skutecne pouzitych vetvi. Podminky prubehu vyhodnocuje stejny parser a model jako tabulka. -/
def Assessment.groups (r : Assessment) (p : Params) : List String := Id.run do
  let v := r.variant
  let t := v.taxpayer
  let has (o : Json) (key : String) := (o.getObjVal? key).isOk
  let other := (v.input.getObjVal? "ostatni").toOption.getD .null
  let ins := (v.input.getObjVal? "pojistne").toOption.getD .null
  let hasPrefix (prefix_ : String) := (other.getObj?.toOption.map (·.toList)).getD [] |>.any (·.1.startsWith prefix_)
  let successful := r.flat.any (·.amounts.isSome)
  let ordinary := r.tax.isSome
  let business := ordinary && (has v.input "osvc" || v.cooperation || r.pension.isSome || r.health.isSome)
  let sec := hasPrefix "cp" || has other "akcie"
  let crypto := hasPrefix "krypto"
  let mort := t.deductions.mortgageInterest > 0 || t.deductions.legacyInterest > 0
  let secondary := r.pension.any (·.2.decisiveAmount.isSome)
  let mainActivity := r.pension.any fun (year, _) => match year with
    | .single .main _ | .mixed .. => true
    | .single .secondary _ => false
  let reduced := v.premiums.startHistory.any (·.reducedMinimum p)
  let bands := (v.flat.map (·.chosen)).toList ++ (r.flat.bind (·.amounts) |>.map (·.band)).toList
  let activity := CzLaw.Zdp.PausalniRezim.activityForBands v.forIncomeTests
  let mostlyCraft := CzLaw.Zdp.PausalniRezim.mostly activity activity.craft
  let mostlyTrade := CzLaw.Zdp.PausalniRezim.mostly activity (activity.craft + activity.trade)
  let credits := (if ordinary then [t.personal] else []) ++ (v.wages.filter (·.signed)).map (·.personal)
    ++ (v.agreements.filter fun g => g.signed && !(v.wages.any fun w => w.samePayer g.payer g.month)).map (·.personal)
  let children := credits.flatMap (·.children)
  let defaults := [("annual", true), ("estimate", p.assumed.isSome), ("ordinary", ordinary), ("advances", r.advances.isSome), ("ordinary-filing", ordinary && (v.flat.isNone || p.period == .tax2025)), ("employment", t.employment != 0),
    ("personal", ordinary && has v.input "osobni"), ("children", !children.isEmpty),
    ("spouse-test", ordinary && t.personal.spouseWithToddler),
    ("spouse-credit", ordinary && t.personal.spouseWithToddler && t.personal.spouseIncome ≤ spouseIncomeLimit),
    ("invalidity12", credits.any (·.invalidity == .firstOrSecond)), ("invalidity3", credits.any (·.invalidity == .third)),
    ("ztpp", credits.any (·.ztpp)), ("first-child", children.any (·.order.val == 1)),
    ("second-child", children.any (·.order.val == 2)), ("third-child", children.any (·.order.val >= 3)),
    ("separate", ordinary && v.separateIncome > 0), ("business", business), ("flat-expenses", business && t.selfEmployed.mode == .flat),
    ("actual-expenses", business && t.selfEmployed.mode == .actual), ("rent", ordinary && has v.input "najem"),
    ("flat-rent", ordinary && has v.input "najem" && t.rent.mode == .flat),
    ("capital", has v.input "kapital"), ("securities", sec), ("crypto", crypto),
    ("aggregate", (sec && !has other "akcie") || (crypto && !has other "kryptoPrevody")),
    ("shares", has other "akcie"), ("dated-crypto", has other "kryptoPrevody"),
    ("interests", has other "podily"),
    ("cap2025", p.period == .tax2025 && (sec || crypto || has other "podily")), ("occasional", has other "prilezitostne"),
    ("gifts", has other "prijateDary"), ("gift", ordinary && t.deductions.gifts > 0),
    ("retirement", ordinary && t.deductions.retirement > 0), ("mortgage", ordinary && mort),
    ("mortgage-mixed", ordinary && t.deductions.legacyInterest > 0 && t.deductions.mortgageInterest > 0),
    ("loss", ordinary && !t.priorLosses.isEmpty), ("loss-carry", !ordinary && !t.priorLosses.isEmpty), ("payment", r.taxBalance.isSome),
    ("cooperation", v.cooperation), ("flat", v.flat.isSome), ("flat-tax", successful),
    ("band-first", bands.contains .first), ("band-second", bands.contains .second), ("band-third", bands.contains .third),
    ("craft-limit", v.flat.isSome && mostlyCraft), ("trade-limit", v.flat.isSome && !mostlyCraft && mostlyTrade),
    ("basic-limit", v.flat.isSome && !mostlyTrade), ("qualified-second-limit", v.flat.isSome && mostlyTrade),
    ("flat-pension", v.flat.isSome), ("flat-health", v.flat.isSome),
    ("flat-paid", successful && (r.flat.bind fun f => v.flat.bind fun x => f.costIfPaidInFull x.chosen).isSome),
    ("failed-flat", v.flat.isSome && ordinary), ("failed-default", v.flat.isSome && ordinary && v.premiums.pension.isNone),
    ("balances", r.balances.isSome), ("health", r.health.isSome), ("health-schedule", v.premiums.healthSchedule.isSome),
    ("pension-schedule", v.premiums.pensionSchedule.isSome),
    ("transition", ordinary && t.selfEmployed.transition.isSome),
    ("foreign-credit", r.credit.isSome), ("property", !v.properties.isEmpty),
    ("employee-insurance", !v.insurance.isEmpty), ("salary", !v.insurance.isEmpty),
    ("health-minimum", v.wages.any (·.healthTopUp != .none)),
    ("pension-choices", r.pension.isSome && v.premiums.choices != {}),
    ("pension", r.pension.isSome), ("secondary", secondary), ("mixed", r.pension.any (·.2.mixed.isSome)),
    ("main-minimum", mainActivity && !reduced), ("starter-minimum", mainActivity && reduced),
    ("pension-before-discount", r.pension.isSome && v.premiums.retirementMonths.getD 0 == 0 && !r.pension.any (·.2.mixed.isSome)),
    ("default-worked", r.pension.isSome && ((has ins "duchodoveHlavniMesicu" && !has ins "duchodoveHlavniVykonMesicu")
      || (has ins "duchodoveVedlejsiMesicu" && !has ins "duchodoveVedlejsiVykonMesicu"))),
    ("default-participation", secondary && ((has ins "duchodoveVedlejsiMesicu" && !has ins "duchodoveRozhodneMesicu")
      || (mainActivity && !has ins "duchodoveHlavniRozhodneMesicu"))),
    ("pension-start", r.pension.isSome && v.premiums.startHistory.isSome),
    ("pension-discount", r.pension.isSome && v.premiums.retirementMonths.getD 0 > 0),
    ("obzp", v.obzp.isSome), ("agreements", !v.agreements.isEmpty),
    ("small-wage", v.wages.any (!·.signed)),
    ("agreements-withholding", (!v.agreements.isEmpty || v.wages.any (·.separate p)) && !p.period.from2027),
    ("filing-until-2026", !p.period.from2027), ("filing-from-2027", p.period.from2027),
    ("flat-surcharge", v.flat.any (·.surcharge)),
    ("surcharged-advances", v.flat.any (·.surcharge) && r.advances.isSome),
    ("joint-wage", v.agreements.any fun g => v.wages.any (·.joint p g)),
    ("payroll", !v.wages.isEmpty || v.agreements.any fun g => !(g.finalWithholding p)),
    ("ordinary-flow", ordinary && v.flow.isSome), ("flat-flow", successful && v.flow.isSome),
    ("premium-flow", ordinary && v.flow.isSome && (r.health.isSome || r.pension.isSome || v.obzp.isSome))]
  return (defaults.filter Prod.snd).map Prod.fst

/-- Hranice pro porovnani sousednich vstupu; pravidlo delky drzby i rocni limity poskytuje model. -/
def Assessment.limits (r : Assessment) : Json := Id.run do
  let shares := (r.variant.input.getObjVal? "ostatni" >>= (·.getObjVal? "akcie") >>= Json.getArr?).toOption.getD #[]
  let days := shares.filterMap fun sale => do
    let text ← (sale.getObjVal? "nabyti" >>= Json.getStr?).toOption
    let date ← (Std.Time.PlainDate.fromLeanDateString text).toOption
    return toString (holdingAnniversary date)
  return Json.mkObj [("cennePapiry", toJson securitiesExemptLimit), ("krypto", toJson cryptoExemptLimit),
    ("prilezitostne", toJson otherIncomeExemptLimit), ("vyrociAkcii", toJson days),
    ("osvobozeniNemovitosti", toJson (r.variant.properties.map fun sale => toString sale.firstExemptDay)),
    ("hledatUcast", toJson (r.pension.any fun (y, _) => match y with
      | .single .secondary m | .mixed _ m => m.forParticipation > 0
      | _ => false)),
    ("vedlejsiUcast", toJson (r.pension.bind fun (_, v) => v.decisiveAmount.map fun _ =>
      (v.mixed.map (·.secondaryInsured)).getD v.participates))]

/-- Zakonna hranice, kterou varianta meri. Strop je castka, nad kterou se dal nic nezapocte. Mez meni
prekrocenim rezim. Prah prinese vyhodu az svym dosazenim. -/
structure Boundary where
  id : String
  rule : Name
  provision : String
  kind : String
  quantity : Rat
  limit : Rat
  /-- Pole vstupu, jejichz zvyseni velicinu zvysi. -/
  fields : List String := []

def Boundary.met (b : Boundary) : Bool := if b.kind == "prah" then b.limit ≤ b.quantity else b.quantity ≤ b.limit

/-- Castka v Kc jako cislo JSON, halere na dve desetinna mista. -/
def amountJson (x : Rat) : Json :=
  if x.den == 1 then toJson x.num else .num ⟨(x * 100).floor, 2⟩

/-- Hranice z konstant modelu, ktere se tykaji zadane varianty, s velicinou z tehoz vymereni. -/
def Assessment.boundaries (r : Assessment) (p : Params) : List Boundary := Id.run do
  let v := r.variant
  let t := v.taxpayer
  let d := t.deductions
  let present (object : String) (keys : List String) : List String :=
    let o := (v.input.getObjVal? object).toOption.getD .null
    (keys.filter fun key => (o.getObjVal? key).isOk).map fun key => s!"{object}.{key}"
  let business := present "osvc" ["zivnost", "remeslo", "jine", "najemObchodni"]
  let wage := if (v.input.getObjVal? "zamestnani").isOk then ["zamestnani"] else []
  let mut result : List Boundary := []
  if let some f := v.flat then
    let tests := { v.forIncomeTests with employment := t.employment + agreementWages v.agreements false p }
    let activity := CzLaw.Zdp.PausalniRezim.activityForBands tests
    let craft := CzLaw.Zdp.PausalniRezim.mostly activity activity.craft
    let trade := CzLaw.Zdp.PausalniRezim.mostly activity (activity.craft + activity.trade)
    for band in (f.notified.toList ++ [f.chosen]).eraseDups.mergeSort (·.number ≤ ·.number) do
      let rule := match band with
        | .first => if craft then ``CzLaw.Zdp.PausalniRezim.firstBandCraftLimit
            else if trade then ``CzLaw.Zdp.PausalniRezim.firstBandFlatRateLimit else ``CzLaw.Zdp.PausalniRezim.firstBandLimit
        | .second => if trade then ``CzLaw.Zdp.PausalniRezim.secondBandFlatRateLimit else ``CzLaw.Zdp.PausalniRezim.secondBandLimit
        | .third => ``CzLaw.Zdp.PausalniRezim.thirdBandLimit
      result := result ++ [⟨s!"pasmo{band.number}", rule, "§ 2a odst. 5", "mez",
        activity.income, CzLaw.Zdp.PausalniRezim.incomeLimit activity band, business⟩]
    result := result ++ [⟨"pausalniOstatniPrijmy", ``CzLaw.Zdp.PausalniRezim.otherIncomeLimit,
      "§ 7a odst. 1 písm. b)", "mez",
      otherTaxableIncome tests - tests.capital.businessInterest, CzLaw.Zdp.PausalniRezim.otherIncomeLimit,
      present "kapital" ["ostatni"] ++ present "najem" ["prijmy"] ++ present "ostatni" ["prilezitostne"]⟩]
  if let some tax := r.tax then
    result := result ++ [⟨"vyssiSazba", ``rateThreshold, "§ 16 odst. 1", "mez",
      tax.reducedBase, rateThreshold p, wage ++ business ++ present "najem" ["prijmy"]⟩]
    result := result ++ [⟨"nepredepsanaDan", ``unassessedTaxLimit, "§ 38b", "mez",
      tax.taxComputed, unassessedTaxLimit, wage ++ business ++ present "najem" ["prijmy"]⟩]
    if d.gifts > 0 then
      let floor := (tax.taxBase * giftMinPct / 100).floor + 1
      result := result ++ [
        ⟨"daryMinimum", ``giftMinPct, "§ 15 odst. 1", "prah",
          d.gifts, min giftMinAmount floor, ["odpocty.dary"]⟩,
        ⟨"daryStrop", ``Params.giftMaxPct, "§ 15 odst. 1", "strop",
          d.gifts, CzLaw.percent p.giftMaxPct tax.taxBase, ["odpocty.dary"]⟩]
    if d.retirement > 0 then
      result := result ++ [⟨"sporeni", ``retirementCap, "§ 15 odst. 6", "strop",
        d.retirement, retirementCap, ["odpocty.sporeni"]⟩]
    if d.mortgageInterest > 0 then
      result := result ++ [⟨"uroky", ``mortgageInterestCap, "§ 15 odst. 4", "strop",
        d.mortgageInterest, mortgageCap d.mortgageMonths, ["odpocty.uroky"]⟩]
    if d.legacyInterest > 0 then
      result := result ++ [⟨"urokyStare", ``legacyMortgageCap, "čl. IV zákona č. 386/2020 Sb.", "strop",
        d.legacyInterest, mortgageCap d.legacyMonths legacyMortgageCap, ["odpocty.urokyStare"]⟩]
    if t.personal.spouseWithToddler then
      result := result ++ [⟨"prijemManzela", ``spouseIncomeLimit, "§ 35bb odst. 2 písm. b)", "mez",
        t.personal.spouseIncome, spouseIncomeLimit, ["osobni.prijemManzela"]⟩]
    if !t.personal.children.isEmpty then
      let income := { t with employment := v.annualEmployment p }
      result := result ++ [⟨"prijemProBonus", ``bonusIncomeThreshold, "§ 35c odst. 4", "prah",
        bonusIncome income, bonusIncomeThreshold p, wage ++ business⟩]
  let other := (v.input.getObjVal? "ostatni").toOption.getD .null
  let has (key : String) := (other.getObjVal? key).isOk
  let transfers (s : Transfers) := s.annualTotal.getD s.proceeds
  if has "cpPrijmy" || has "cpUhrn" || has "akcie" then
    result := result ++ [⟨"cennePapiry", ``securitiesExemptLimit, "§ 4 odst. 1 písm. t)", "mez",
      transfers t.other.securities, securitiesExemptLimit, present "ostatni" ["cpPrijmy"]⟩]
  if has "kryptoPrijmy" || has "kryptoUhrn" || has "kryptoPrevody" then
    result := result ++ [⟨"krypto", ``cryptoExemptLimit, "§ 4 odst. 1 písm. zj)", "mez",
      transfers t.other.crypto, cryptoExemptLimit, present "ostatni" ["kryptoPrijmy"]⟩]
  if has "prilezitostne" then
    result := result ++ [⟨"prilezitostne", ``otherIncomeExemptLimit, "§ 10 odst. 3 písm. a)", "mez",
      t.other.occasional, otherIncomeExemptLimit, ["ostatni.prilezitostne"]⟩]
  if let some (_, pension) := r.pension then
    if let some decisive := pension.decisiveAmount then
      result := result ++ [⟨"rozhodnaCastka", ``CzLaw.SocialniPojistne.Osvc.decisiveAmount,
        "§ 10 odst. 2 zákona č. 155/1995 Sb.", "prah",
        (pension.mixed.map (·.secondaryIncome)).getD (partial7 t), decisive, business⟩]
    result := result ++ [⟨"maximalniZaklad", ``CzLaw.SocialniPojistne.Osvc.maximumBase,
      "§ 15a zákona č. 589/1992 Sb.", "strop",
      pension.assessmentBase + v.premiums.employeeBase, CzLaw.SocialniPojistne.Osvc.maximumBase p, business⟩]
  -- MODEL: [limits.turnover] obrat pro DPH odhadujeme prijmy ze samostatne cinnosti za kalendarni rok. Skutecny obrat
  -- podle § 4a zakona c. 235/2004 Sb. pocita uplaty bez dane podle dne uskutecneni plneni, viz prikaz `dph`.
  if t.selfEmployed.income > 0 then
    result := result ++ [⟨"obratDph", ``CzLaw.Dph.Registrace.turnoverLimit, "§ 6 odst. 1 zákona č. 235/2004 Sb.",
      "mez", t.selfEmployed.income, CzLaw.Dph.Registrace.turnoverLimit, business⟩]
  return result

def Boundary.json (b : Boundary) : Json :=
  let reserve := if b.kind == "prah" then b.quantity - b.limit else b.limit - b.quantity
  Json.mkObj [("id", toJson b.id), ("deklarace", toJson (toString b.rule)), ("ustanoveni", toJson b.provision),
    ("druh", toJson b.kind), ("hodnota", amountJson b.quantity), ("mez", amountJson b.limit), ("rezerva", amountJson reserve),
    ("splneno", toJson b.met), ("pole", toJson b.fields)]

/-- Predpoklad pouzity ve vypoctu, jak jej nese strojovy vystup i tabulka. -/
def estimateJson (p : Params) : Option Json :=
  p.assumed.map fun a => Json.mkObj [("pravidlaRoku", toJson p.period.year), ("prumernaMzda", toJson a.averageWage),
    ("minimalniMzda", toJson a.minimumWage), ("rozhodnyPrijemDohody", toJson a.agreementThreshold)]

def exactNumber (x : Rat) : Json :=
  if x.den == 1 then toJson x.num else Json.mkObj [("citatel", toJson x.num), ("jmenovatel", toJson x.den)]

def verifiedFor (p : Params) (rule : Rule) : Bool :=
  p.assumed.isNone && rule.periods.contains p.year

def changeJson (p : Params) (c : Change) : Json :=
  Json.mkObj ([("id", toJson c.rule.id), ("radek", toJson c.row), ("presne", exactNumber c.exact),
    ("podleFormulare", exactNumber c.adjusted), ("duvod", toJson c.rule.reason),
    ("doklad", toJson c.rule.evidence), ("overenoProObdobi", toJson c.rule.periods),
    ("overeno", toJson (verifiedFor p c.rule))] ++
    c.state.toList.map (("stat", toJson ·)) ++ c.index.toList.map (("polozka", toJson ·)))

/-- Strojove srovnani potrebuje i nulovy pocet zaloh, ktery se v kratke tabulce nezobrazuje. -/
def Assessment.rowsJson (r : Assessment) (p : Params) : Json :=
  let (keys, columns) := tableColumns p [r] (includeZeroAdvances := true)
  Json.mkObj ((keys.drop 1).zip (((columns.headD []).drop 1).map toJson))

def assessmentData (p : Params) (vs : List Assessment) : Json :=
  Json.mkObj ([("korekce", toJson (if vs.any (·.variant.forms) then "formulare" else "zadne"))] ++
    (estimateJson p).toList.map (("odhad", ·)) ++ [("rok", toJson p.year), ("varianty", toJson (vs.map fun r =>
    let base := match baseDifference vs r with
      | some (name, total, cash) => [("zaklad", toJson name),
          ("rozdilProtiZakladu", Json.mkObj [("odvody", toJson total), ("tokPoOdvodech", toJson cash)])]
      | none => []
    Json.mkObj ([("nazev", toJson r.variant.name), ("korekce", toJson (r.variant.changes.map (changeJson p))),
      ("omezeniKorekci", Json.arr #[]), ("castky", r.amounts), ("platby", r.paymentAmounts p),
      ("skupiny", toJson (r.groups p)), ("meze", r.limits),
      ("hranice", toJson ((r.boundaries p).map Boundary.json)),
      ("radky", r.rowsJson p)] ++ base)))])

def variantKeys : List String := ["zapocetZahranicniDane", "samostatnyZaklad", "nazev", "tok", "zamestnani", "vybranoSrazkou", "osvc", "kapital", "najem", "ostatni", "odpocty", "osobni", "pojistne", "pausalniRezim", "platbyDane", "mzdyPoMesicich", "dpp", "zahrnoutSrazkuDpp", "priznani", "drivejsiZtraty", "obzp"]

/-- § 38f odst. 8 a 10: jedna polozka za stat a zaklad dane, do ktereho prijem patri. -/
def parseForeign (j : InputObj) : Except String (List CreditSource × List CreditSource) := do
  let some data := j.fields.get? "zapocetZahranicniDane" | return ([], [])
  let .arr entries := data | throw s!"{j.path}.zapocetZahranicniDane musí být seznam"
  let mut general := []
  let mut separate := []
  let mut seen : List (String × String) := []
  for (value, i) in entries.toList.zipIdx do
    let a ← inputObj s!"{j.path}.zapocetZahranicniDane[{i}]" value ["stat", "zaklad", "prijem", "dan", "sazbaSmlouvy", "prijem10", "dan10"]
    let .str state := a.field "stat" .null | throw s!"{a.path}.stat musí být text"
    let .str base := a.field "zaklad" (.str "obecny") | throw s!"{a.path}.zaklad musí být obecny nebo samostatny"
    let state := state.trimAscii.toString
    if state.isEmpty then throw s!"{a.path}.stat musí být neprázdný"
    if seen.contains (state, base) then throw s!"{a.path}: stát {state} je v základu {base} uveden dvakrát"
    seen := (state, base) :: seen
    let rate ← centAmount a "sazbaSmlouvy"
    if (a.fields.get? "sazbaSmlouvy").isNone || rate > 100 then throw s!"{a.path}.sazbaSmlouvy musí být procento 0 až 100"
    let f : CreditSource := {
      state, index := i, income := ← requiredAmount a "prijem",
      taxPaid := ← requiredAmount a "dan", treatyRatePct := rate
      income10 := ← num a "prijem10", tax10 := ← num a "dan10" }
    if (a.fields.get? "prijem10").isSome || (a.fields.get? "dan10").isSome then
      if base != "obecny" || (a.fields.get? "prijem10").isNone || (a.fields.get? "dan10").isNone ||
          f.income10 > f.income || f.tax10 > f.taxPaid || (f.income10 == 0 && f.tax10 > 0) ||
          (f.income10 == f.income && f.tax10 != f.taxPaid) then
        throw s!"{a.path}: prijem10 a dan10 musí společně vymezit část obecného základu a daně"
    match base with
    | "obecny" => general := general ++ [f]
    | "samostatny" => separate := separate ++ [f]
    | _ => throw s!"{a.path}.zaklad musí být obecny nebo samostatny"
  return (general, separate)

def parseVariant (p : Params) (j : InputObj) (fallback : String) : Except String Variant := do
  let .str name := j.field "nazev" (.str fallback)
    | throw s!"{j.path}.nazev musí být text"
  if name.trimAscii.isEmpty || name.toList.any (fun c =>
      c.toNat < 32 || (127 ≤ c.toNat && c.toNat ≤ 159) || c.toNat == 0x2028 || c.toNat == 0x2029) then
    throw s!"{j.path}.nazev musí být neprázdný jednořádkový text"
  let flow ← if (j.fields.get? "tok").isSome then do
    let f ← j.object "tok" ["prijato", "zaplaceno"]
    for key in ["prijato", "zaplaceno"] do
      unless (f.fields.get? key).isSome do throw s!"{f.path}.{key} je povinné"
    pure (some (⟨← num f "prijato", ← num f "zaplaceno"⟩ : CashFlow))
  else pure none
  let flat ← parseFlatRegime p j
  let payments ← if (j.fields.get? "platbyDane").isSome then do
    if flat.isSome then throw s!"{j.path}.platbyDane: u paušálního režimu patří platby do zaplaceneZalohy"
    let a ← j.object "platbyDane" ["srazeneZalohy", "vracenyPreplatek", "ostatniDanoveZalohy", "vyplaceneBonusy"]
    let _ ← requiredAmount a "srazeneZalohy"
    some <$> parseTaxPayments a
  else pure none
  let wages ← parseWages j
  let insurance := wageInsurance p wages
  let (foreignGeneral, foreignSeparate) ← parseForeign j
  let separateIncome ← num (← j.object "samostatnyZaklad" ["zahranicniDividendy"]) "zahranicniDividendy"
  if (foreignSeparate.map (·.income)).sum > separateIncome then
    throw s!"{j.path}.zapocetZahranicniDane: příjmy v samostatném základu přesahují samostatnyZaklad.zahranicniDividendy"
  let t ← parseTaxpayer p j
  let filing ← j.object "priznani" ["soubezniPlatci", "prohlaseniUVsech"]
  let fact (key : String) : Except String (Option Bool) :=
    if (filing.fields.get? key).isSome then some <$> flag filing key else pure none
  let taxpayer := { t with employment := t.employment + (wages.map fun w => wageForReturn p w.gross w.signed false).sum }
  return {
    name, input := .obj j.fields, separateIncome, foreignGeneral, foreignSeparate, properties := ← parsePropertySales p j, taxpayer, flow,
    premiums := ← parsePremiums p j (wages.map fun w => (max w.gross 0).toNat).sum
      ((List.finRange 12).filter fun m => insurance.any fun i => i.month == m.val + 1 && p.minimumWage ≤ i.health.base),
    flat, payments, wages, insurance,
    agreements := ← parseAgreements j wages
    includeWithholding := ← flag j "zahrnoutSrazkuDpp"
    concurrent := ← fact "soubezniPlatci", signed := ← fact "prohlaseniUVsech", obzp := ← parseObzp p j }

def Variant.hasFlatTax (v : Variant) (p : Params) : Bool :=
  v.flat.any fun f =>
    let t := { v.forIncomeTests with employment := v.taxpayer.employment + agreementWages v.agreements false p }
    (CzLaw.Zdp.PausalniRezim.flatTaxBand t f.chosen f.notified).isSome

/-- Pausalni dan bez priznani formulare nepouziva. -/
def Variant.prepareForms (v : Variant) (p : Params) (forms : Bool) : Variant :=
  if !forms || v.hasFlatTax p then { v with forms } else
    let (taxpayer, changes) := prepare v.taxpayer
    { v with forms, taxpayer, changes }

def expandCooperation (p : Params) (j : InputObj) (owner : Variant) : Except String (List Variant) := do
  let some data := j.fields.get? "spoluprace" | return [owner]
  let a ← inputObj (j.path ++ ".spoluprace") data ["podilProcent", "jmenovatelPodilu", "mesicu", "umrti", "manzel"]
  let partner ← parseVariant p (← a.object "manzel" variantKeys) (owner.name ++ " (manzel)")
  let partner := partner.prepareForms p owner.forms
  let numerator ← requiredAmount a "podilProcent"
  let denominator := (← optionalAmount a "jmenovatelPodilu").getD 1
  if denominator = 0 then throw s!"{a.path}.jmenovatelPodilu musí být kladný"
  let result := cooperate owner.taxpayer partner.taxpayer ((numerator : Rat) / denominator)
    (← requiredAmount a "mesicu").toNat (← flag a "umrti") (owner.hasFlatTax p || partner.hasFlatTax p)
  let (fromActivity, toActivity) ← result.mapError fun e => s!"{a.path}: {e}"
  let first := { owner with cooperation := true, taxpayer := { owner.taxpayer with selfEmployed := fromActivity } }
  let transferred := if numerator == 0 then [] else
    (owner.changes.filter (·.rule.id == businessRule.id)).map fun c => { c with row := "pred rozdelenim / " ++ c.row }
  let second := { partner with
    cooperation := true
    changes := partner.changes ++ transferred
    taxpayer := { partner.taxpayer with selfEmployed := toActivity } }
  if first.hasFlatTax p || second.hasFlatTax p then throw s!"{a.path}: § 13/4: daň rovná paušální dani"
  return [first, second]

/-- RFC 7396: objekty se slucuji do hloubky, klic s hodnotou null se odstrani, jina hodnota vcetne seznamu nahradi puvodni. -/
partial def mergePatch (base patch : Json) : Json :=
  match patch with
  | .obj fields =>
    let start := match base with
      | .obj b => b.toList
      | _ => []
    Json.mkObj <| fields.toList.foldl (init := start) fun acc (key, value) =>
      let rest := acc.filter (·.1 != key)
      if value.isNull then rest else rest ++ [(key, mergePatch ((acc.lookup key).getD .null) value)]
  | other => other

/-- Varianta s klicem `zaklad` prevezme vstup drivejsi varianty a zmeni jen uvedena pole. -/
def expandBase (path : String) (value : Json) (earlier : List (String × Json × Nat × Nat)) :
    Except String (Json × Option (Nat × Nat)) := do
  let .ok fields := value.getObj? | return (value, none)
  let some ref := fields.get? "zaklad" | return (value, none)
  let .str name := ref | throw s!"{path}.zaklad musí být název dřívější varianty"
  match earlier.filter (·.1 == name) with
  | [(_, base, first, count)] =>
    let patch := Json.mkObj (fields.toList.filter (·.1 != "zaklad"))
    let inherited := match base with
      | .obj b => Json.mkObj (b.toList.filter (·.1 != "nazev"))
      | other => other
    return (mergePatch inherited patch, some (first, count))
  | [] => throw s!"{path}.zaklad: dřívější varianta {name} neexistuje"
  | _ => throw s!"{path}.zaklad: název {name} má více dřívějších variant"

/-- Samotne dedeni pro vyber varianty z rozepsaneho dokumentu. Teprve vybrane
vstupy projdou kontrolou a vypoctem, podklad muze jeste obsahovat otaznik. -/
def expandNamed (value : Json) : Except String String := do
  let root ← inputObj "$" value ["varianty"]
  let .arr vs := root.field "varianty" .null | throw "$.varianty musí být seznam"
  let mut earlier : List (String × Json × Nat × Nat) := []
  for (v, i) in vs.toList.zipIdx do
    let path := s!"$.varianty[{i}]"
    let .ok (.str name) := v.getObjVal? "nazev" | throw s!"{path}.nazev musí být text"
    if earlier.any (·.1 == name) then throw s!"{path}.nazev se opakuje"
    let (expanded, _) ← expandBase path v earlier
    earlier := earlier ++ [(name, expanded, i, 1)]
  return (toJson (earlier.map (·.2.1))).compress

/-- Rok bez vyhlasenych parametru: pravidla zavedeneho obdobi a predpoklad mezd ze vstupu. -/
-- MODEL: [estimate.scope] predpoklad prijima jen rocni vypocet, ostatni prikazy pocitaji vyhlasena obdobi.
def parseEstimate (value : Json) (year : Nat) : Except String Params := do
  let o ← inputObj "$.odhad" value ["pravidlaRoku", "prumernaMzda", "minimalniMzda", "rustPrumerneMzdy", "rustMinimalniMzdy",
    "rozhodnyPrijemDohody"]
  let latest := (Params.all.map (·.year)).foldl max 0
  let rules := ((← optionalAmount o "pravidlaRoku").getD latest).toNat
  let some base := Params.ofYear? rules | throw s!"$.odhad.pravidlaRoku: nepodporované období {rules}"
  if year ≤ rules || rules + 10 < year then throw s!"$.odhad: rok {year} musí následovat nejvýše deset let po roce pravidel {rules}"
  let wage (amount growth : String) : Except String (Option Int × Rat) := do
    let fixed ← optionalAmount o amount
    if fixed.isSome == (o.fields.get? growth).isSome then throw s!"$.odhad vyžaduje právě jedno z polí {amount} a {growth}"
    if fixed == some 0 then throw s!"$.odhad.{amount} musí být kladné"
    let .num n := o.field growth (toJson (0 : Nat)) | throw s!"$.odhad.{growth} musí být roční růst v procentech"
    let some hundredths := wholeValue (n.mantissa * 100) n.exponent
      | throw s!"$.odhad.{growth} vyžaduje přesnost nejvýše na setiny procenta"
    if hundredths < 0 || 10000 < hundredths then throw s!"$.odhad.{growth} musí být 0 až 100"
    return (fixed, (hundredths : Rat) / 100)
  let (average, averageGrowth) ← wage "prumernaMzda" "rustPrumerneMzdy"
  let (minimum, minimumGrowth) ← wage "minimalniMzda" "rustMinimalniMzdy"
  return base.estimate year average minimum averageGrowth minimumGrowth (← optionalAmount o "rozhodnyPrijemDohody")

def parseVariants (value : Json) : Except String (Params × List Variant × Json) := do
  let root ← inputObj "$" value ["popis", "varianty", "rok", "odhad", "korekce"]
  let forms ← match root.field "korekce" (.str "formulare") with
    | .str "formulare" => pure true
    | .str "zadne" => pure false
    | _ => throw "$.korekce musí být formulare nebo zadne"
  let year := ((← optionalAmount root "rok").getD p2026.year).toNat
  let p ← match root.fields.get? "odhad", Params.ofYear? year with
    | some estimate, _ => parseEstimate estimate year
    | none, some p => pure p
    | none, none => throw s!"nepodporované období {year} pro roční DPFO"
  if let some v := root.fields.get? "popis" then
    unless v.getStr?.isOk do throw "$.popis musí být text"
  let some (.arr vs) := root.fields.get? "varianty" | throw "$.varianty musí být seznam"
  if vs.isEmpty then throw "$.varianty musí obsahovat alespoň jednu variantu"
  let mut variants : List Variant := []
  let mut earlier : List (String × Json × Nat × Nat) := []
  let mut expanded : List Json := []
  for (value, i) in vs.toList.zipIdx do
    let path := s!"$.varianty[{i}]"
    let (input, base) ← expandBase path value earlier
    let j ← inputObj path input ("spoluprace" :: variantKeys)
    let v ← parseVariant p j s!"varianta {i + 1}"
    let columns ← expandCooperation p j (v.prepareForms p forms)
    -- Horni mez po rozdeleni spoluprace, pred vydaji a ztratami. Tuzemske mzdy ani
    -- samostatny zaklad nemohou pokryt zahranicni prijmy obecneho zakladu.
    for (v, k) in columns.zipIdx do
      let available := v.taxpayer.selfEmployed.income + otherTaxableIncome v.taxpayer
      let excluded := otherTaxableIncome { other := v.taxpayer.other }
      let assigned := (v.foreignGeneral.map (·.income10)).sum
      if assigned > excluded || (v.foreignGeneral.map (·.income)).sum - assigned > available - excluded then
        let source := if k == 0 then path else path ++ ".spoluprace.manzel"
        throw s!"{source}.zapocetZahranicniDane: příjmy v obecném základu přesahují zdanitelné příjmy § 7 až 10 (ověřte prijem10 a dan10)"
    let linked := columns.zipIdx.map fun (v, k) =>
      { v with base := base.bind fun (first, count) => if k < count then some (first + k) else none }
    earlier := earlier ++ [((columns.head?.map (·.name)).getD "", input, variants.length, columns.length)]
    expanded := expanded ++ [input]
    variants := variants ++ linked
  return (p, variants, Json.mkObj ([("rok", toJson p.year), ("varianty", toJson expanded),
    ("korekce", toJson (if forms then "formulare" else "zadne"))]
    ++ (root.fields.get? "odhad").toList.map (("odhad", ·))))

/-- Ciste hodnoty pro porovnani pocitame z puvodniho vstupu vcetne spoluprace.
Ciselne bunky zustavaji bez znacek pro dalsi zpracovani. -/
def printRowChanges (input : Json) (p : Params) (vs : List Assessment) : IO Unit := do
  let baseline : Except String (List Assessment) := do
    let (_, original, _) ← parseVariants (input.setObjVal! "korekce" (.str "zadne"))
    original.mapM (·.assess p)
  match baseline with
  | .error msg => IO.println s!"Čisté srovnání není dostupné: {msg}"
  | .ok original =>
    let (labels, columns) := tableColumns p (original ++ vs)
    let cells (data : List Assessment) (cols : List (List String)) :=
      (cols.zip data).map fun (col, r) => col ++ differenceCells data r
    let before := cells original (columns.take vs.length)
    let after := cells vs (columns.drop vs.length)
    for ((old, new), i) in (before.zip after).zipIdx do
      for (label, (a, b)) in (labels ++ differenceLabels).zip (old.zip new) do
        if label != "Varianta" && a != b then IO.println s!"{i+1}. {label}: {a} -> {b}"

def advanceCommand (year band : String) (args : List String) : Except String String := do
  let y ← match year with
    | "2025" => pure WageYear.y2025
    | "2026" => pure .y2026
    | "2027" => pure .y2027
    | _ => throw s!"nepodporované období {year} pro paušální zálohu"
  let b ← match band with
    | "1" => pure Zdp.PausalniRezim.Band.first
    | "2" => pure .second
    | "3" => pure .third
    | _ => throw "pásmo musí být 1, 2 nebo 3"
  let registration ← match args with
    | [] => pure none
    | ["--eet-off", v] => match v.toNat? with
      | some amount => pure (some (amount : Int))
      | none => throw "příjmy předchozího roku musí být nezáporné celé Kč"
    | _ => throw "volba: --eet-off <rozhodne-prijmy-predchoziho-roku>"
  let r ← CzLaw.Zdp.PausalniRezim.monthlyByYear y b registration
  return s!"Paušální záloha {year}, pásmo {band} (Kč)\ndaň: {fmt r.tax}\ndůchodové: {fmt r.pension}\nzdravotní: {fmt r.health}\ncelkem: {fmt r.total}"

/-- Lhuta ve vystupu: posledni den, den pred posunem a opora v predpisu. -/
def deadlineJson (d : CzLaw.DanovyRad.Deadlines.Deadline) (rule : Name) (law : String) (extra : List (String × Json) := []) : Json :=
  Json.mkObj (extra ++ [("den", toJson (toString d.last)), ("puvodni", toJson (toString d.nominal)),
    ("posun", toJson (toString d.last != toString d.nominal)), ("ustanoveni", toJson law), ("deklarace", toJson rule.toString)])

/-- Lhuty a dny splatnosti k roku vypoctu: oznameni pausalniho rezimu, zalohy behem roku, priznani, prehledy
a doplatky po jeho skonceni a zalohy na dan v dalsim zalohovem obdobi. -/
-- MODEL: [calendar.law] lhuty po skonceni roku pocitame podle zneni ucinneho v obdobi modelu.
def deadlinesCommand (data : Json) : Except String String := do
  let root ← inputObj "$" data ["rok", "odhad", "lhutaPriznani", "dalsiLhutaPriznani", "bezPriznani", "nesplneniPausalu",
    "podaniPrehleduDuchodove", "podaniPrehleduZdravotni"]
  let year := (← requiredAmount root "rok").toNat
  let p ← match root.fields.get? "odhad", Params.ofYear? year with
    | some estimate, _ => parseEstimate estimate year
    | none, some p => pure p
    | none, none => throw s!"nepodporované období {year} pro lhůty"
  let months := ((← optionalAmount root "lhutaPriznani").getD 3).toNat
  if !([3, 4, 6].contains months) then throw "$.lhutaPriznani musí být 3, 4 nebo 6 měsíců"
  let nextMonths := ((← optionalAmount root "dalsiLhutaPriznani").getD months).toNat
  if !([3, 4, 6].contains nextMonths) then throw "$.dalsiLhutaPriznani musí být 3, 4 nebo 6 měsíců"
  let y : Int := year
  let filing := CzLaw.DanovyRad.Deadlines.filingDeadline y months
  let noReturn ← flag root "bezPriznani"
  let failedFlat ← flag root "nesplneniPausalu"
  if noReturn && failedFlat then throw "nesplneniPausalu vyžaduje přiznání"
  let pensionReport := CzLaw.SocialniPojistne.Osvc.reportDeadline filing.last noReturn
  let healthReport := CzLaw.ZdravotniPojistne.Osvc.reportDeadline filing.last noReturn
  let filed (key : String) (deadline : CzLaw.DanovyRad.Deadlines.Deadline) : Except String Std.Time.PlainDate := do
    if (root.fields.get? key).isNone then return deadline.last
    let day ← requiredDate root key
    if day.year.toInt != y + 1 || deadline.last.toEpochDay.val < day.toEpochDay.val then
      throw s!"$.{key} musí být den roku {year + 1} nejpozději v poslední den lhůty {deadline.last}"
    return day
  let pensionFiled ← filed "podaniPrehleduDuchodove" pensionReport
  let healthFiled ← filed "podaniPrehleduZdravotni" healthReport
  let flatDeadline (d : CzLaw.DanovyRad.Deadlines.Deadline) := if failedFlat then some d.last else none
  let dates (day : Std.Time.PlainDate) (d : CzLaw.DanovyRad.Deadlines.Deadline) :=
    [("podaniPrehledu", toJson (toString day)), ("rozhodnePodani", toJson (toString ((flatDeadline d).getD day)))]
  let monthly (rule : Name) (law : String) (due : Nat → CzLaw.DanovyRad.Deadlines.Deadline) : Json :=
    toJson ((List.range 12).map fun i => deadlineJson (due (i + 1)) rule law [("mesic", toJson (i + 1))])
  let filingLaw := "§ 136 odst. 1 a 2 daňového řádu"
  return (Json.mkObj <| (estimateJson p).toList.map (("odhad", ·)) ++ [
    ("rok", toJson year), ("lhutaPriznani", toJson months), ("dalsiLhutaPriznani", toJson nextMonths),
    ("oznameniPausalnihoRezimu", deadlineJson (CzLaw.Zdp.PausalniRezim.notificationDeadline y)
      ``CzLaw.Zdp.PausalniRezim.notificationDeadline "§ 38lc odst. 1 a § 38lda odst. 1"),
    ("oznameniPausalnihoRezimuDalsiRok", deadlineJson (CzLaw.Zdp.PausalniRezim.notificationDeadline (y + 1))
      ``CzLaw.Zdp.PausalniRezim.notificationDeadline "§ 38lc odst. 1 a § 38lda odst. 1"),
    ("oznameniJineVyse", deadlineJson (CzLaw.Zdp.PausalniRezim.otherAmountDeadline y)
      ``CzLaw.Zdp.PausalniRezim.otherAmountDeadline "§ 38ldb odst. 1"),
    ("vyporadaniPausalniDane", deadlineJson (CzLaw.Zdp.PausalniRezim.settlementDeadline y)
      ``CzLaw.Zdp.PausalniRezim.settlementDeadline "§ 38lh odst. 1, § 38li a § 38lj odst. 1"),
    ("pausalniZalohy", monthly ``CzLaw.Zdp.PausalniRezim.advanceDueDay "§ 38lk odst. 5"
      (CzLaw.Zdp.PausalniRezim.advanceDueDay y)),
    ("duchodoveZalohy", monthly ``CzLaw.SocialniPojistne.Osvc.advanceDueDay "§ 14a odst. 1 zákona č. 589/1992 Sb."
      (CzLaw.SocialniPojistne.Osvc.advanceDueDay y)),
    ("zdravotniZalohy", monthly ``CzLaw.ZdravotniPojistne.Osvc.advanceDueDay "§ 7 odst. 2 zákona č. 592/1992 Sb."
      (CzLaw.ZdravotniPojistne.Osvc.advanceDueDay y)),
    ("priznani", if noReturn then .null else deadlineJson filing ``CzLaw.DanovyRad.Deadlines.filingDeadline filingLaw),
    ("doplatekDane", if noReturn then .null else deadlineJson (CzLaw.DanovyRad.Deadlines.taxDueDay y months) ``CzLaw.DanovyRad.Deadlines.taxDueDay
      "§ 135 odst. 3 daňového řádu"),
    ("prehledDuchodove", deadlineJson pensionReport ``CzLaw.SocialniPojistne.Osvc.reportDeadline
      (if noReturn then "§ 23a zákona č. 589/1992 Sb." else "§ 15 odst. 1 zákona č. 589/1992 Sb.")),
    ("prehledZdravotni", deadlineJson healthReport ``CzLaw.ZdravotniPojistne.Osvc.reportDeadline
      "§ 24 odst. 2 zákona č. 592/1992 Sb."),
    ("doplatekDuchodove", deadlineJson (CzLaw.SocialniPojistne.Osvc.balanceDueDay pensionFiled (flatDeadline pensionReport))
      ``CzLaw.SocialniPojistne.Osvc.balanceDueDay
      (if failedFlat then "§ 14a odst. 3 a § 15 odst. 1 zákona č. 589/1992 Sb." else "§ 14a odst. 3 zákona č. 589/1992 Sb.")
      (dates pensionFiled pensionReport)),
    ("doplatekZdravotni", deadlineJson (CzLaw.ZdravotniPojistne.Osvc.balanceDueDay healthFiled (flatDeadline healthReport))
      ``CzLaw.ZdravotniPojistne.Osvc.balanceDueDay
      (if failedFlat then "§ 8 odst. 5 a § 24 odst. 2 zákona č. 592/1992 Sb." else "§ 8 odst. 5 zákona č. 592/1992 Sb.")
      (dates healthFiled healthReport)),
    ("zalohyDane", toJson ((advanceDates y months nextMonths).map fun (m, due) =>
      deadlineJson due ``advanceDates "§ 38a odst. 1, 3 a 4" [("mesic", toJson m)]))
  ]).compress

def vatCommand (data : Json) : Except String String := do
  let root ← inputObj "$" data ["rok", "drivejsiPlatcovstvi", "plneni"]
  let year := (← requiredAmount root "rok").toNat
  if (Params.ofYear? year).isNone then throw s!"nepodporované období {year} pro obrat DPH"
  let early ← flag root "drivejsiPlatcovstvi"
  let .arr entries := root.field "plneni" .null | throw "$.plneni musí být seznam"
  let supplies ← entries.toList.zipIdx.mapM fun (value, i) => do
    let a ← inputObj s!"$.plneni[{i}]" value ["datum", "uplata"]
    let date ← requiredDate a "datum"
    if date.year.toInt != (year : Int) then throw s!"{a.path}.datum patří do jiného roku"
    if (a.fields.get? "uplata").isNone then throw s!"{a.path}.uplata je povinná"
    return { date, amount := ← centAmount a "uplata" : CzLaw.Dph.Registrace.Supply }
  let r := CzLaw.Dph.Registrace.crossings year supplies
  let day := ((r.starts early).map toString).getD "nevzniká"
  return s!"Obrat za rok {year}: {fmtAmount r.turnover} Kč\nPlátcovství DPH: {day}"

/-- Body, ve kterych se meni sklon ciste castky podle mesicni mzdy, serazene podle mzdy. -/
def wageBreakpoints (p : Params) (profit : Int) (months : Nat) (person : Personal) (lo hi : Nat) : List (String × Nat) :=
  let taxed (w : Nat) := 0 < (CzLaw.Zdp.Dppo.payoutAt p profit months w person).personalTaxAfterBonus
  let higher (w : Nat) : Bool :=
    decide (rateThreshold p < reducedBase { employment := (w * months : Nat), personal := person } p)
  -- Rocni dan i zaokrouhleny zaklad s mzdou neklesaji. Prvni mzdu najde puleni.
  let rec search (test : Nat → Bool) (a b : Nat) : Nat :=
    if h : a < b then
      let mid := (a + b) / 2
      if test mid then search test a mid else search test (mid + 1) b
    else a
    termination_by b - a
    decreasing_by all_goals omega
  let maximum := ((CzLaw.SocialniPojistne.Osvc.maximumBase p).toNat + months - 1) / months
  let points := [("minimalni mzda", lo)]
    ++ (if taxed hi && !taxed lo then [("dan prevysi slevy a zvyhodneni", search taxed lo hi)] else [])
    ++ (if higher hi then [("vyssi sazba dane", search higher lo hi)] else [])
    ++ [("maximalni vymerovaci zaklad", maximum), ("nejvyssi mzda z rozpoctu", hi)]
  (points.filter fun (_, w) => lo ≤ w && w ≤ hi).mergeSort fun a b => a.2 ≤ b.2

/-- Srovnani ze stejneho rozpoctu jednoho spolecnika bez dalsich prijmu. -/
def companyCommand (data : Json) : Except String String := do
  let standalone := (data.getObjVal? "vyplacenyPodil").isOk
  let j ← inputObj "$" data <| if standalone then ["rok", "vyplacenyPodil"] else ["rok", "zisk", "mesicu", "mesicniMzda", "osobni", "zdravotniPojisteniJinak", "hledatMzdu", "krokMzdy"]
  let some p := Params.ofYear? ((← optionalAmount j "rok").getD p2026.year).toNat | throw "nepodporovaný rok s.r.o."
  if standalone then
    let base := CzLaw.Zdp.Dppo.dividendBase (← centAmount j "vyplacenyPodil")
    return (Json.mkObj [("rok", toJson p.year), ("zakladSrazky", toJson base),
      ("srazka", toJson (CzLaw.Zdp.Dppo.dividendWithholding base))]).compress
  let profit ← requiredAmount j "zisk"
  let months ← monthsPaid j "mesicu"
  if months == 0 then throw "$.mesicu musí být 1 až 12"
  let affordable := CzLaw.Zdp.Dppo.affordableWage p months profit.toNat
  let wage := (← optionalAmount j "mesicniMzda").getD affordable
  -- Vyslovne zadana nulova mzda znamena samou dividendu i ve mzdove vetvi.
  let explicitZero := (j.fields.get? "mesicniMzda").isSome && wage == 0
  if wage < p.minimumWage && !explicitZero then throw "rozpočet nebo zadaná mzda nedosahuje minimální mzdy za plný měsíc"
  let pay := if explicitZero then {} else CzLaw.Zdp.Dppo.payroll p months wage
  if profit < pay.cost then throw "mzda a odvody firmy převyšují zisk"
  let person ← parsePersonal j
  let coveredFlag ← flag j "zdravotniPojisteniJinak"
  let covered := (j.fields.get? "zdravotniPojisteniJinak").isNone || coveredFlag
  let d := CzLaw.Zdp.Dppo.payout p profit {} person
  let w := CzLaw.Zdp.Dppo.payout p profit pay person
  let net := fun (x : Int) => CzLaw.Zdp.Dppo.netAfterCoverage p profit months x person covered
  let coverage := if covered then [] else
    [("obzp", Json.mkObj [("dividenda", toJson (CzLaw.Zdp.Dppo.uncoveredPremium p 0)),
        ("mzdaAZbylaDividenda", toJson (CzLaw.Zdp.Dppo.uncoveredPremium p months))]),
     ("cistePoObzp", Json.mkObj [("dividenda", toJson (net 0)), ("mzdaAZbylaDividenda", toJson (net wage))])]
  let coverage := if covered then coverage else coverage.map fun (key, value) =>
    if key == "obzp" && explicitZero then (key, value.setObjVal! "mzdaAZbylaDividenda" (toJson (CzLaw.Zdp.Dppo.uncoveredPremium p 0)))
    else (key, value)
  let search ← if !(← flag j "hledatMzdu") then pure [] else do
    let lo := p.minimumWage.toNat
    let maxSteps := 500000
    let step ← if j.field "krokMzdy" .null == .str "auto" then
        pure ((affordable - lo) / (maxSteps + 1) + 1)
      else pure ((← optionalAmount j "krokMzdy").getD 1).toNat
    if step = 0 then throw "$.krokMzdy musí být kladný"
    if (affordable - lo) / step > maxSteps then throw "$.krokMzdy: průchod by přesáhl 500 000 mezd, zvolte větší krok"
    -- Kdyz rozpocet nestaci ani na minimalni mzdu, zbyva sama dividenda.
    let possible := lo ≤ affordable
    let (best, bestNet) := if possible then CzLaw.Zdp.Dppo.bestWage p profit months person covered lo affordable step
      else (0, net 0)
    let points := (if possible then wageBreakpoints p profit months person lo affordable else []).map fun (name, x) =>
      Json.mkObj [("bod", toJson name), ("mesicniMzda", toJson x), ("cistaCastka", toJson (net x))]
    pure [("hledani", Json.mkObj [("od", toJson lo), ("do", toJson affordable), ("krok", toJson step),
      ("mesicniMzda", toJson best), ("cistaCastka", toJson bestNet), ("samaDividenda", toJson (net 0)),
      ("nejlepsi", toJson (if net 0 < bestNet then "mzda" else "dividenda")), ("body", toJson points)])]
  return (Json.mkObj ([("rok", toJson p.year), ("zisk", toJson profit), ("mesicu", toJson months),
    ("mesicniMzda", toJson wage), ("dividenda", toJson d), ("mzdaAZbylaDividenda", toJson w),
    ("rozdilCisteho", toJson (net wage - net 0))] ++ coverage ++ search)).compress

/-- Seznam zadani vrati seznam vysledku v jednom volani. -/
def companyBatch (data : Json) : Except String String :=
  match data with
  | .arr items => do return "[" ++ ",".intercalate (← items.toList.mapM companyCommand) ++ "]"
  | _ => companyCommand data

def readJsonFile (path : String) : IO (Except String Json) := do
  let read : IO String := do
    if path == "-" then (← IO.getStdin).readToEnd else IO.FS.readFile path
  let input ← read.toBaseIO
  -- Uvodni znacka BOM z editoru neni soucasti JSON, RFC 8259 ji dovoluje ignorovat.
  let text := input.map fun s => if s.startsWith "\uFEFF" then (s.drop 1).toString else s
  return (text.mapError (fun e => s!"nelze přečíst soubor {path}: {e}")) >>= fun content =>
    (Json.parse content).mapError fun e => s!"{path}: neplatný JSON ({e})"

/-- Stejna napoveda pri chybe pouziti i na vyslovnou zadost. -/
def usage : String := "\
Použití: lake exe dpfo [--json | --data] SOUBOR.json
         lake exe dpfo PŘÍKAZ [ARGUMENTY]

Roční výpočet
  Bez volby vypíše tabulku. Místo souboru lze uvést - pro standardní vstup.
  --json  Doklad s částkami, použitými pravidly, citacemi a korekcemi
  --data  Částky a rozbalený vstup bez citací
  rozbal SOUBOR.json       Jen dědění pojmenovaných variant bez kontroly částek

Další výpočty
  sro SOUBOR.json          Mzda a dividenda v jednočlenné s.r.o.
  dph SOUBOR.json          Obrat a vznik plátcovství DPH
  terminy SOUBOR.json      Lhůty přiznání, přehledů a plateb
  pausalni-zaloha ROK PÁSMO [--eet-off PŘÍJMY]
                           Měsíční záloha ve zvoleném pásmu
  hranice-zivnost ROK      Bod zvratu pro živnost a první pásmo
  radky                    Názvy řádků ročního výpočtu
  korekce                  Přehled korekcí a ověřených období
  -h, --help               Tato nápověda

Příklad: lake exe dpfo examples/varianty.json
Pro Markdown použijte ./cz-tax --help. Popis polí najdete v doc/vstup.md."

def main (args : List String) : IO UInt32 := do
  let commands := ["sro", "terminy", "dph", "rozbal", "hranice-zivnost", "pausalni-zaloha", "radky", "korekce"]
  match args with
  | ["--help"] | ["-h"] =>
    IO.println usage
    return 0
  | [command, "--help"] | [command, "-h"] =>
    if commands.contains command then
      IO.println usage
      return 0
    IO.eprintln usage
    return 2
  | ["hranice-zivnost", year] =>
    let some p := year.toNat?.bind Params.ofYear? | IO.eprintln s!"chyba: nepodporovaný rok {year}"; return 1
    IO.println (Json.mkObj [("maximum", toJson CzLaw.Zdp.PausalniRezim.firstBandFlatRateLimit),
      ("hranice", toJson (CzLaw.Zdp.PausalniRezim.tradeCut p)),
      ("veta", toJson (toString ``CzLaw.Zdp.PausalniRezim.trade_flat_cheaper_iff))]).compress
    return 0
  | ["korekce"] =>
    IO.println (toJson (rules.map fun r => Json.mkObj [("id", toJson r.id),
      ("doklad", toJson r.evidence), ("overenoProObdobi", toJson r.periods)])).compress
    return 0
  | ["radky"] =>
    IO.println (toJson (allRowLabels p2027)).compress
    return 0
  | ["sro", path] | ["dph", path] | ["terminy", path] | ["rozbal", path] =>
    match (← readJsonFile path) >>= (match args.head? with
      | some "rozbal" => expandNamed
      | some "sro" => companyBatch
      | some "terminy" => deadlinesCommand
      | _ => vatCommand) with
    | .ok result => IO.println result; return 0
    | .error e => IO.eprintln s!"chyba: {e}"; return 1
  | "pausalni-zaloha" :: year :: band :: rest =>
    match advanceCommand year band rest with
    | .ok result => IO.println result; return 0
    | .error e => IO.eprintln s!"chyba: {e}"; return 1
  | [path] | ["--json", path] | ["--data", path] =>
    if path.startsWith "-" && path != "-" || args.length == 1 && commands.contains path then
      if ["--json", "--data"].contains path || commands.contains path then
        IO.eprintln s!"chyba: za {path} chybí argument"
      else
        IO.eprintln s!"chyba: neznámá volba {path}"
      IO.eprintln usage
      return 2
    let parsed ← readJsonFile path
    let result : Except String (Params × List Assessment × Json) := do
      let (p, vs, input) ← parsed >>= parseVariants
      let assessed ← vs.zipIdx.mapM fun (v, i) => (v.assess p).mapError fun e => s!"$.varianty[{i}].pojistne: {e}"
      return (p, assessed, input)
    match result with
    | .ok (p, assessed, input) =>
      if args.length == 2 then
        let data := assessmentData p assessed
        if args.head? == some "--data" then IO.println (data.setObjVal! "vstup" input).compress; return 0
        let bin := (← IO.appPath).parent.getD "."
        let script := bin / ".." / ".." / ".." / "tools" / "receipt.py"
        let result ← IO.Process.output { cmd := "python3", args := #["-B", script.toString] }
          (some (Json.mkObj [("data", data), ("quotes", toJson CzLaw.allQuotes)]).compress)
        if result.exitCode != 0 then IO.eprint result.stderr; return result.exitCode
        IO.print result.stdout
        return 0
      let (taxVersion, healthVersion, pensionVersion) := match p.period with
        | .tax2025 => ("1. 10. 2025", "1. 7. 2025", "1. 7. a 1. 9. 2025")
        | .tax2026 => ("1. 8. 2026", "1. 11. 2026", "1. 11. 2026")
        | .tax2027 => ("1. 1. 2027", "1. 11. 2026", "1. 1. 2027")
      let period := if p.assumed.isSome then s!"odhad roku {p.year} podle pravidel období {p.period.year}" else s!"za rok {p.year}"
      if let some a := p.assumed then
        IO.println s!"ODHAD: rok {p.year} nemá vyhlášené parametry. Předpoklad: průměrná mzda {a.averageWage} Kč, minimální mzda {a.minimumWage} Kč, rozhodný příjem dohody {a.agreementThreshold} Kč."
      let mode := if assessed.any (·.variant.forms) then "formulare" else "zadne"
      IO.println s!"Daň z příjmů fyzických osob {period} (zákon č. 586/1992 Sb., znění od {taxVersion}), korekce: {mode}"
      if assessed.any (·.health.isSome) then
        IO.println s!"Zdravotní pojistné OSVČ {period} (zákon č. 592/1992 Sb., znění od {healthVersion})"
      if assessed.any (·.pension.isSome) then
        IO.println s!"Důchodové pojistné OSVČ {period} (zákony č. 589/1992 Sb. a č. 155/1995 Sb., znění od {pensionVersion})"
      if assessed.any (·.flat.isSome) then
        IO.println s!"Paušální režim {period} (§ 2a, § 7a a § 38lk zákona č. 586/1992 Sb., pojistné podle zákonů č. 589/1992 Sb. a č. 592/1992 Sb.)"
      for (r, i) in assessed.zipIdx do
        for c in r.variant.changes do
          let state := (c.state.map fun s => " / " ++ (toJson s).compress).getD ""
          let verified := if verifiedFor p c.rule then "" else " (neověřeno pro toto období)"
          IO.println s!"{i+1}. {c.rule.id} [{c.row}{state}]: {fmtAmount c.exact} -> {fmtAmount c.adjusted}{verified}"
      if assessed.any (!·.variant.changes.isEmpty) then
        printRowChanges (parsed.toOption.getD input) p assessed
      IO.println ""
      IO.print (table p assessed)
      return 0
    | .error e =>
      IO.eprintln s!"chyba: {e}"
      return 1
  | _ =>
    IO.eprintln usage
    return 2
