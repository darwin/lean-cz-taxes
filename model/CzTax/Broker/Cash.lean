import CzTax.Broker.Money

/-! Kontrola puvodnich pohybu je nezavisla na kurzu, uzavreni pozice a volbe vykladu. -/

namespace CzTax.Broker
open Lean

/-- Bez data jde jako dosud o podklady za cely rok. -/
def interimEnd (year : Nat) (b : InputObj) : Except String (Option Std.Time.PlainDate) := do
  unless b.fields.contains "vypisDo" do return none
  let day ← requiredDate b "vypisDo"
  if day.year.toInt != (year : Int) then throw s!"{b.path}.vypisDo: datum mimo zadaný rok"
  return if toString day == s!"{year}-12-31" then none else some day

def requireAnnual (year : Nat) (b : InputObj) : Except String Unit := do
  if let some day ← interimEnd year b then
    throw (s!"{b.path}.vypisDo: průběžný výpis do {day}. Pro roční výpočet doložte výpis k 31. 12. {year}. " ++
      "Dílčí přehled zobrazí příkaz kontrakty.")

structure CashAudit where
  status : String := "neovereno"
  rows : Array Json := #[]
  errors : Array String := #[]
  pending : Array String := #[]
  subtotals : Array Json := #[]

def CashAudit.json (c : CashAudit) : Json :=
  Json.mkObj ([("stav", toJson c.status), ("ucty", .arr c.rows),
    ("chyby", toJson c.errors), ("kPosouzeni", toJson c.pending)] ++
    if c.subtotals.isEmpty then [] else [("mezisoucty", .arr c.subtotals)])

def CashAudit.requireComplete (c : CashAudit) : Except String Unit := do
  let issues := c.errors ++ c.pending
  unless issues.isEmpty do throw (String.intercalate "\n" issues.toList)

private structure Movement where
  account : String
  currency : String
  day : Std.Time.PlainDate
  amount : Rat
  field : String
  kind : String
  detail : List (String × Json) := []

-- Druh urcuje radek rekapitulace, sam o sobe o zdaneni nerozhoduje.
private def reviewKinds := ["urok", "nahradaDividendy", "srazkaNahrady", "srazkaUroku", "srazka", "poplatek",
  "dphPoplatku", "poplatekSmeny", "nakupAkcie", "kratkyProdej", "vraceniKapitalu", "rabat"]
private def movementKinds := ["vklad", "vyber", "smena", "ostatni"] ++ reviewKinds
private def subtotalKinds := ["dividenda", "prodejAkcie", "kontrakt"] ++ movementKinds

-- Jmenovatel plateb i jejich souctu a rozdilu deli 10 ^ statementPlaces.
-- Kratke castky zapiseme bez doplnovani nul na plnou presnost.
private def decimalNumber (x : Rat) : JsonNumber := Id.run do
  let mut scale := 1
  let mut places := 0
  for _ in [:statementPlaces] do
    if scale % x.den == 0 then break
    scale := scale * 10
    places := places + 1
  return ⟨x.num * (scale / x.den : Nat), places⟩

private def decimal (x : Rat) : Json := .num (decimalNumber x)

-- Drobne rozdily v hlaseni ukazeme bez vedeckeho zapisu JSON.
private def cashText (x : Rat) : String :=
  let n := decimalNumber x
  let digits := n.mantissa.natAbs.repr
  if digits.length > n.exponent then toString n
  else
    let zeros := String.ofList (List.replicate (n.exponent - digits.length) '0')
    (if x < 0 then "-0." else "0.") ++ zeros ++ digits

private def movement (a : InputObj) (kind : String) (outgoing : Bool) (owner := "hlavni") (key := "castka") :
    Except String Movement := do
  let value ← statementAmount a key
  return ⟨← account a owner, ← currencyCode a, ← requiredDate a "den",
    if outgoing then -value else value, a.path ++ "." ++ key, kind, []⟩

private def records (a : InputObj) (key : String) : Except String (List (String × InputObj)) := do
  let .obj items := a.field key (Json.mkObj []) | throw s!"{a.path}.{key}: očekávám objekt podle ID"
  items.toList.mapM fun (id, value) => do
    let path := a.path ++ "." ++ key ++ "." ++ id
    checkId path id
    let .obj fields := value | throw s!"{path}: očekávám objekt"
    return (id, ⟨path, fields⟩)

private def outgoing (a : InputObj) : Except String Bool := do
  match ← label a "smer" with
  | "prijem" => return false
  | "vydaj" => return true
  | _ => throw s!"{a.path}.smer: očekávám prijem nebo vydaj"

private def reviewText (a : InputObj) (key : String) : Except String String := do
  let text ← label a key
  if text == "?" then throw s!"{a.path}.{key}: chybí posouzení"
  return text

-- Spolecne posouzeni plati jen pro dalsi pohyby daneho druhu. Radek ma prednost.
private def additional (b : InputObj) (year : Nat) (ids : Std.HashSet String) :
    Except String (Array Movement × Array String) := do
  let reviews ← b.object "posouzeni" reviewKinds
  for (kind, _) in reviews.fields.toList do
    let _ ← reviewText reviews kind
  let mut items := #[]
  let mut pending := #[]
  let mut missing : Std.TreeMap String (Array String) := {}
  let mut exchanges : Std.TreeMap String (List Movement) := {}
  let mut fees := #[]
  for (id, raw) in ← records b "pohyby" do
    let a ← inputObj raw.path (.obj raw.fields) ["ucet", "den", "mena", "castka", "smer", "druh", "doklad", "par", "posouzeni"]
    if ids.contains id then throw s!"{a.path}: ID se opakuje u události nebo poplatku"
    let kind ← label a "druh"
    unless movementKinds.contains kind do throw s!"{a.path}.druh: neznámý druh pohybu {kind}"
    let mut detail := [("doklad", toJson (← label a "doklad"))]
    let item ← movement a kind (← outgoing a)
    if item.day.year.toInt != (year : Int) then throw s!"{a.path}.den: datum mimo zadaný rok"
    if item.amount == 0 then throw s!"{a.path}.castka: očekávám nenulový pohyb"
    if kind == "smena" || (kind == "poplatekSmeny" && a.fields.contains "par") then
      let key ← label a "par"
      checkId (a.path ++ ".par") key
      detail := ("par", toJson key) :: detail
      if kind == "smena" then exchanges := exchanges.insert key (item :: exchanges.getD key [])
      else fees := fees.push (a.path, key)
    else if a.fields.contains "par" then throw s!"{a.path}.par: patří ke směně nebo jejímu poplatku"
    if kind == "vklad" || kind == "vyber" || kind == "smena" then
      if a.fields.contains "posouzeni" then throw s!"{a.path}.posouzeni: tento druh posouzení nepřebírá"
      if kind != "smena" && (kind == "vklad") != decide (item.amount > 0) then
        throw s!"{a.path}.smer: nesouhlasí s druhem pohybu"
    else if a.fields.contains "posouzeni" || reviews.fields.contains kind then
      let (source, field) := if a.fields.contains "posouzeni" then (a, "posouzeni") else (reviews, kind)
      detail := ("posouzeni", toJson (← reviewText source field)) ::
        ("zdrojPosouzeni", toJson (source.path ++ "." ++ field)) :: detail
    else if kind == "ostatni" then
      pending := pending.push s!"{a.path}.posouzeni: doložte daňové posouzení pohybu mimo výpočet"
    else missing := missing.insert kind ((missing.getD kind #[]).push id)
    items := items.push { item with detail }
  for (key, legs) in exchanges.toList do
    let [x, y] := legs | throw s!"{b.path}.pohyby: u směny {key} doložte oba pohyby"
    if x.currency == y.currency || x.amount * y.amount >= 0 then
      throw s!"{b.path}.pohyby: směna {key} vyžaduje dvě různé měny a opačné směry"
  for (path, key) in fees do
    unless exchanges.contains key do throw s!"{path}.par: chybí směna {key}"
  for (kind, names) in missing.toList do
    pending := pending.push (s!"{reviews.path}.{kind}: doložte posouzení společně nebo u pohybů " ++
      String.intercalate ", " names.toList)
  return (items, pending)

-- Prochazime i radky pozic, ktere jeste nemaji dolozeny zpusob uzavreni.
private def collect (b : InputObj) (year : Nat) : Except String (Array Movement × Array String) := do
  let mut items := #[]
  let mut ids : Std.HashSet String := {}
  for table in ["udalosti", "kontrakty"] do
    for (id, a) in ← records b table do
      ids := ids.insert id
      let contract := table == "kontrakty"
      let owner ← account a
      if contract then
        if a.field "smer" .null == .str "zadny" then
          if (← statementAmount a "castka") != 0 then throw s!"{a.path}.castka: chybí směr platby"
        else items := items.push (← movement a "kontrakt" (← outgoing a))
      else
        let kind ← label a "druh"
        unless ["dividenda", "prodejAkcie"].contains kind do throw s!"{a.path}.druh: neznámá událost {kind}"
        let payment ← movement a kind false
        if payment.day.year.toInt != (year : Int) then throw s!"{a.path}.den: datum mimo zadaný rok"
        items := items.push payment
        items := items.push (← movement a "srazka" true owner "srazka")
        if a.fields.contains "nakup" then items := items.push (← movement (← a.object "nakup" costKeys) "nakupAkcie" true owner)
      for (fee, f) in ← records a (if contract then "nakladyKontraktu" else "poplatky") do
        ids := ids.insert fee
        items := items.push (← movement f "poplatek" true owner)
  let (extra, pending) ← additional b year ids
  return ((items.filter (fun m => m.day.year.toInt == (year : Int) && m.amount != 0)) ++ extra, pending)

private def discrepancy (path label : String) (value expected : Rat) : String :=
  s!"{path}: {label}, vypočteno {cashText value}, výpis {cashText expected}, rozdíl {cashText (value - expected)}"

private def selectedKinds (a : InputObj) : Except String (List String) := do
  if a.fields.contains "druh" == a.fields.contains "druhy" then
    throw s!"{a.path}: zadejte právě jedno z polí druh a druhy"
  if a.fields.contains "druh" then return [← label a "druh"]
  let .arr xs := a.field "druhy" .null | throw s!"{a.path}.druhy: očekávám seznam druhů"
  if xs.isEmpty then throw s!"{a.path}.druhy: očekávám neprázdný seznam druhů"
  xs.toList.zipIdx.mapM fun (value, i) => do
    let .str kind := value | throw s!"{a.path}.druhy[{i}]: očekávám název druhu"
    return kind

-- Spolecny mezisoucet vychazi ze stejnych plateb jako jednotlive druhy. Kazdy druh
-- lze za ucet a menu zahrnout jen jednou, i kdyz jeho soucet nebo pocet vychazi nulovy.
private def checkSubtotals (b : InputObj) (items : Array Movement) (accounts : Std.HashSet (String × String)) :
    Except String (Array Json × Array String) := do
  let entries ← records b "mezisoucty"
  if entries.isEmpty then return (#[], #[])
  let mut totals : Std.HashMap (String × String × String) (Rat × Nat) := {}
  for item in items do
    let key := (item.account, item.currency, item.kind)
    let (amount, count) := totals.getD key (0, 0)
    totals := totals.insert key (amount + item.amount, count + 1)
  let mut seen : Std.HashSet (String × String × String) := {}
  let mut rows := #[]
  let mut errors := #[]
  for (id, raw) in entries do
    let a ← inputObj raw.path (.obj raw.fields) ["ucet", "mena", "druh", "druhy", "castka"]
    let owner ← account a
    let currency ← currencyCode a
    let kinds ← selectedKinds a
    let grouped := a.fields.contains "druhy"
    unless accounts.contains (owner, currency) do throw s!"{a.path}: chybí zůstatek pro {owner} {currency}"
    let mut value : Rat := 0
    let mut count := 0
    for (kind, i) in kinds.zipIdx do
      let path := if grouped then s!"{a.path}.druhy[{i}]" else a.path ++ ".druh"
      unless subtotalKinds.contains kind do throw s!"{path}: neznámý druh mezisoučtu {repr kind}"
      let key := (owner, currency, kind)
      if seen.contains key then throw s!"{path}: opakovaný mezisoučet {owner} {currency} {kind}"
      seen := seen.insert key
      let (amount, n) := totals.getD key (0, 0)
      value := value + amount
      count := count + n
    let expected ← statementAmount a "castka" true
    let title := String.intercalate " + " kinds
    if value != expected then
      errors := errors.push (discrepancy (a.path ++ ".castka") s!"{owner} {currency} {title}" value expected)
    let selection := if grouped then ("druhy", toJson kinds) else ("druh", toJson title)
    rows := rows.push (Json.mkObj [("id", toJson id), ("ucet", toJson owner), ("mena", toJson currency),
      selection, ("castka", decimal expected), ("vypocteno", decimal value),
      ("rozdil", decimal (value - expected)), ("pocet", toJson count)])
  return (rows, errors)

/-- Nezavisle pocty a hrube obraty mohou zachytit i chyby se vzajemne opacnymi znamenky. -/
def auditCash (year : Nat) (b : InputObj) (through : Option Std.Time.PlainDate := none) : Except String CashAudit := do
  let required ← flag b "overitHotovost"
  if b.fields.contains "posouzeni" && !b.fields.contains "pohyby" then
    throw s!"{b.path}.posouzeni: chybí další pohyby"
  unless required || ["zustatky", "pohyby", "mezisoucty"].any b.fields.contains do return {}
  let states ← records b "zustatky"
  if states.isEmpty then throw s!"{b.path}.zustatky: doložte počáteční a konečné zůstatky za účet a měnu"
  let (items, pending) ← collect b year
  if let some day := through then
    for item in items do
      if item.day.toEpochDay.val > day.toEpochDay.val then
        throw s!"{item.field}: platba {item.day} je po konci výpisu {day}"
  let mut seen : Std.HashSet (String × String) := {}
  let mut rows := #[]
  let mut errors := #[]
  for (id, raw) in states do
    let a ← inputObj raw.path (.obj raw.fields) ["ucet", "mena", "pocatek", "konec", "prijmy", "vydaje", "pocet"]
    let owner ← account a
    let currency ← currencyCode a
    if seen.contains (owner, currency) then throw s!"{a.path}: opakovaný zůstatek {owner} {currency}"
    seen := seen.insert (owner, currency)
    let start ← statementAmount a "pocatek" true
    let finish ← statementAmount a "konec" true
    let payments := items.filter (fun m => m.account == owner && m.currency == currency)
    let income := payments.foldl (fun x m => x + max m.amount 0) (0 : Rat)
    let expenses := payments.foldl (fun x m => x + max (-m.amount) 0) (0 : Rat)
    let balance := start + income - expenses
    for (key, value) in [("konec", balance), ("prijmy", income), ("vydaje", expenses), ("pocet", (payments.size : Rat))] do
      unless a.fields.contains key do continue
      let expected ← if key == "pocet" then do pure ((← requiredAmount a key) : Rat)
        else if key == "konec" then pure finish else statementAmount a key
      if value != expected then
        errors := errors.push (discrepancy s!"{a.path}.{key}" s!"{owner} {currency}" value expected)
    let paths := payments.map fun m =>
      let detail := if b.fields.contains "mezisoucty" || !m.detail.isEmpty then ("druh", toJson m.kind) :: m.detail else []
      Json.mkObj ([("pole", toJson m.field), ("den", toJson (toString m.day)), ("castka", decimal m.amount)] ++ detail)
    rows := rows.push (Json.mkObj [("id", toJson id), ("ucet", toJson owner), ("mena", toJson currency),
      ("pocatek", decimal start), ("konec", decimal finish), ("vypocteno", decimal balance),
      ("rozdil", decimal (balance - finish)), ("prijmy", decimal income), ("vydaje", decimal expenses),
      ("pocet", toJson payments.size), ("pohyby", .arr paths)])
  let (subtotals, differences) ← checkSubtotals b items seen
  for item in items do
    unless seen.contains (item.account, item.currency) do
      errors := errors.push s!"{item.field}: chybí zůstatek pro {item.account} {item.currency}"
      seen := seen.insert (item.account, item.currency)
  errors := errors ++ differences
  return ⟨if errors.isEmpty then "souhlasi" else "nesouhlasi", rows, errors, pending, subtotals⟩

end CzTax.Broker
