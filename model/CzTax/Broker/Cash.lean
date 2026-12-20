import CzTax.Broker.Money

/-! Kontrola puvodnich pohybu je nezavisla na kurzu, uzavreni pozice a volbe vykladu. -/

namespace CzTax.Broker
open Lean

structure CashAudit where
  status : String := "neovereno"
  rows : Array Json := #[]
  errors : Array String := #[]
  pending : Array String := #[]

def CashAudit.json (c : CashAudit) : Json :=
  Json.mkObj [("stav", toJson c.status), ("ucty", .arr c.rows),
    ("chyby", toJson c.errors), ("kPosouzeni", toJson c.pending)]

def CashAudit.requireComplete (c : CashAudit) : Except String Unit := do
  let issues := c.errors ++ c.pending
  unless issues.isEmpty do throw (String.intercalate "\n" issues.toList)

private structure Movement where
  account : String
  currency : String
  day : Std.Time.PlainDate
  amount : Rat
  field : String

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

private def movement (a : InputObj) (outgoing : Bool) (owner := "hlavni") (key := "castka") :
    Except String Movement := do
  let value ← statementAmount a key
  return ⟨← account a owner, ← currencyCode a, ← requiredDate a "den",
    if outgoing then -value else value, a.path ++ "." ++ key⟩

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

-- Prochazime i radky pozic, ktere jeste nemaji dolozeny zpusob uzavreni.
private def collect (b : InputObj) (year : Nat) : Except String (Array Movement × Array String) := do
  let mut items := #[]
  let mut pending := #[]
  let mut ids : Std.HashSet String := {}
  for table in ["udalosti", "kontrakty"] do
    for (id, a) in ← records b table do
      ids := ids.insert id
      let contract := table == "kontrakty"
      let owner ← account a
      if contract then
        if a.field "smer" .null == .str "zadny" then
          if (← statementAmount a "castka") != 0 then throw s!"{a.path}.castka: chybí směr platby"
        else items := items.push (← movement a (← outgoing a))
      else
        items := items.push (← movement a false)
        items := items.push (← movement a true owner "srazka")
        if a.fields.contains "nakup" then items := items.push (← movement (← a.object "nakup" costKeys) true owner)
      for (fee, f) in ← records a (if contract then "nakladyKontraktu" else "poplatky") do
        ids := ids.insert fee
        items := items.push (← movement f true owner)
  let mut exchanges : Std.TreeMap String (List Movement) := {}
  for (id, raw) in ← records b "pohyby" do
    let a ← inputObj raw.path (.obj raw.fields) ["ucet", "den", "mena", "castka", "smer", "druh", "doklad", "par", "posouzeni"]
    if ids.contains id then throw s!"{a.path}: ID se opakuje u události nebo poplatku"
    let _ ← label a "doklad"
    let item ← movement a (← outgoing a)
    if item.day.year.toInt != (year : Int) then throw s!"{a.path}.den: datum mimo zadaný rok"
    if item.amount == 0 then throw s!"{a.path}.castka: očekávám nenulový pohyb"
    let kind ← label a "druh"
    if kind != "smena" && a.fields.contains "par" then throw s!"{a.path}.par: patří ke směně"
    if kind != "ostatni" && a.fields.contains "posouzeni" then throw s!"{a.path}.posouzeni: patří k ostatnímu pohybu"
    match kind with
    | "vklad" | "vyber" =>
      if (kind == "vklad") != decide (item.amount > 0) then throw s!"{a.path}.smer: nesouhlasí s druhem pohybu"
    | "smena" =>
      let key ← label a "par"
      checkId (a.path ++ ".par") key
      exchanges := exchanges.insert key (item :: exchanges.getD key [])
    | "ostatni" =>
      if a.fields.contains "posouzeni" then
        let _ ← label a "posouzeni"
      else pending := pending.push s!"{a.path}.posouzeni: doložte daňové posouzení pohybu mimo výpočet"
    | _ => throw s!"{a.path}.druh: očekávám vklad, vyber, smena nebo ostatni"
    items := items.push item
  for (key, legs) in exchanges.toList do
    let [x, y] := legs | throw s!"{b.path}.pohyby: u směny {key} doložte oba pohyby"
    if x.currency == y.currency || x.amount * y.amount >= 0 then
      throw s!"{b.path}.pohyby: směna {key} vyžaduje dvě různé měny a opačné směry"
  return (items.filter (fun m => m.day.year.toInt == (year : Int) && m.amount != 0), pending)

/-- Nezavisle pocty a hrube obraty mohou zachytit i chyby se vzajemne opacnymi znamenky. -/
def auditCash (year : Nat) (b : InputObj) : Except String CashAudit := do
  let required ← flag b "overitHotovost"
  unless b.fields.contains "zustatky" || required || b.fields.contains "pohyby" do return {}
  let states ← records b "zustatky"
  if states.isEmpty then throw s!"{b.path}.zustatky: doložte počáteční a konečné zůstatky za účet a měnu"
  let (items, pending) ← collect b year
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
        errors := errors.push (s!"{a.path}.{key}: {owner} {currency}, vypočteno {cashText value}, " ++
          s!"výpis {cashText expected}, rozdíl {cashText (value - expected)}")
    let paths := payments.map fun m => Json.mkObj [("pole", toJson m.field), ("den", toJson (toString m.day)),
      ("castka", decimal m.amount)]
    rows := rows.push (Json.mkObj [("id", toJson id), ("ucet", toJson owner), ("mena", toJson currency),
      ("pocatek", decimal start), ("konec", decimal finish), ("vypocteno", decimal balance),
      ("rozdil", decimal (balance - finish)), ("prijmy", decimal income), ("vydaje", decimal expenses),
      ("pocet", toJson payments.size), ("pohyby", .arr paths)])
  for item in items do
    unless seen.contains (item.account, item.currency) do
      errors := errors.push s!"{item.field}: chybí zůstatek pro {item.account} {item.currency}"
      seen := seen.insert (item.account, item.currency)
  return ⟨if errors.isEmpty then "souhlasi" else "nesouhlasi", rows, errors, pending⟩

end CzTax.Broker
