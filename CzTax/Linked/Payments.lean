import CzTax.Linked.Inputs
import CzTax.Company

/-! Jediny rozpis pro platce i prijemce, bez implicitnich navazujicich vyplat. -/

namespace CzTax.Linked
open Lean Std.Time CzLaw.Zdp.Dppo

structure Transfer where
  payer : String
  event : String
  recipient : String
  gross : Int
  withheld : Option Int
  mode : String
  details : Fields := []
  unresolved : Bool := false
  deriving Inhabited

def Transfer.json (t : Transfer) : Json := Json.mkObj ([
    ("platce", toJson t.payer), ("id", toJson t.event), ("prijemce", toJson t.recipient),
    ("hrube", toJson t.gross), ("srazka", toJson t.withheld), ("rezim", toJson t.mode),
    ("ciste", toJson (t.withheld.map (t.gross - ·))), ("kPosouzeni", toJson t.unresolved)] ++ t.details)

def receipts (payments : List Transfer) (id : String) : List Transfer := payments.filter (·.recipient == id)

def cash (ts : List Transfer) : Fields :=
  let gross := (ts.map (·.gross)).sum
  let tax := (ts.mapM Transfer.withheld).map List.sum
  [("hrubePodily", toJson gross), ("srazka", toJson tax), ("vyplaty", toJson (tax.map (gross - ·)))]

def dateInYear (o : InputObj) (k : String) (year : Nat) : Except String (Option PlainDate) := do
  let d ← optionalDate o k
  if d.any (·.year.toInt != (year : Int)) then throw s!"{o.path}.{k} musí patřit do roku plánu"
  return d

def participationKeys := ["podilNaZisku", "podilNaKapitalu", "drzbaOd", "podminkyOsvobozeni",
  "uplatnitPredem", "drzbaSplnena", "dodatecneSrazeno"]

def percent (o : InputObj) (k : String) : Except String Int := do
  let n ← requiredAmount o k
  if n == 0 || n > 100 then throw s!"{o.path}.{k}: uveďte 1 až 100 celých procent"
  return n

private def optionalFlag (o : InputObj) (key : String) : Except String (Option Bool) :=
  if has o key then some <$> flag o key else pure none

private def parentPayment (a : InputObj) (capital : Option Int) (day : Option PlainDate)
    (gross : Int) : Except String (String × Option Int × Fields) := do
  let start ← optionalDate a "drzbaOd"
  if day.any (fun d => start.any (·.toEpochDay.val > d.toEpochDay.val)) then
    throw s!"{a.path}.drzbaOd: účast vznikla až po rozhodném dni"
  let eligible ← optionalFlag a "podminkyOsvobozeni"
  let early ← flag a "uplatnitPredem"
  let completed ← optionalFlag a "drzbaSplnena"
  let extra ← optionalFlag a "dodatecneSrazeno"
  let status := parentRelief capital start day eligible early completed
  if completed.isSome && (!early || parentRelief capital start day eligible early none != .conditional) then
    throw s!"{a.path}.drzbaSplnena patří pouze k předčasnému uplatnění osvobození"
  if extra.isSome && status != .breached then
    throw s!"{a.path}.dodatecneSrazeno patří jen k porušení podmínky držby"
  if gross == 0 then return ("bezVyplaty", some 0, [])
  let check := [("overitDne", toJson (start.map fun d => toString (holdingAnniversary d)))]
  return match status with
    | .exempt => ("osvobozeno", some 0, [])
    | .conditional => ("podminene", some 0, check)
    | .taxable => ("srazka", some (dividendWithholding gross), [])
    | .unknown => ("chybiPodklady", none, [])
    | .breached => if extra == some true then ("dodatecnaSrazka", some (dividendWithholding gross), check)
      else ("poruseniDrzby", none, ("postup", .str "Ověřte dodatečnou srážku u plátce a postup podle § 38s.") :: check)

-- Hledame pouze cykly ucasti. Pracovni pomer ani prohlaseni u zamestnavatele nejsou ucasti.
private partial def visit (edges : List (String × String)) (trail done : List String) (id : String) :
    Except String (List String) := do
  if done.contains id then return done
  if trail.contains id then throw ("cyklus účastí " ++ String.intercalate " → " (trail ++ [id]))
  let mut seen := done
  for (payer, parent) in edges do
    if payer == id then seen ← visit edges (trail ++ [id]) seen parent
  return id :: seen

structure Distribution where
  id : String
  amount : Int
  retained : Int
  others : Int
  payments : List Transfer
  deriving Inhabited

def distributions (p : Plan) (adults : List String) : Except String (List Distribution) := do
  let mut out := []
  let mut edges := []
  for id in p.list "firma" do
    let o ← p.get id
    let total ← requiredAmount o "vyplataZisku"
    let available ← requiredAmount o "starsiZisk"
    if total > available then throw s!"{o.path}.vyplataZisku přesahuje starsiZisk"
    let vote ← dateInYear o "rozhodnutoDne" p.year
    let pay ← dateInYear o "vyplacenoDne" p.year
    let approved ← optionalDate o "zaverkaDne"
    let recordDay ← optionalDate o "rozhodnyDen"
    if vote.isSome != pay.isSome || (vote.isNone && (approved.isSome || recordDay.isSome)) then
      throw s!"{o.path}.rozhodnutoDne: zadejte rozhodnutí a výplatu společně"
    if let some d := vote then
      if pay.any (·.toEpochDay.val < d.toEpochDay.val) || approved.any (·.toEpochDay.val > d.toEpochDay.val) ||
          recordDay.any (·.toEpochDay.val > d.toEpochDay.val) then
        throw s!"{o.path}.rozhodnutoDne: ověřte pořadí závěrky, rozhodnutí a výplaty"
    let day := recordDay.orElse (fun _ => vote)
    let withheldDay : Option PlainDate := do return withholdingDay (← approved) (← vote) (← pay)
    let mut capital := 0
    let mut shares := 0
    let mut others := total
    let mut transfers := []
    for (who, stake) in ← entries o "ucast" do
      let path := o.path ++ ".ucast." ++ who
      let person := adults.contains who
      unless person || (p.list "firma").contains who || (p.list "sverenskyFond").contains who do
        throw s!"{path}: příjemce musí být osoba s výpočtem, firma nebo fond"
      let a ← inputObj path stake (if person then participationKeys.take 3 else participationKeys)
      let share ← percent a "podilNaZisku"
      let pct ← if has a "podilNaKapitalu" then some <$> percent a "podilNaKapitalu" else pure none
      shares := shares + share
      capital := capital + pct.getD 0
      if shares > 100 then throw s!"{path}.podilNaZisku: součet přesahuje 100 %"
      if capital > 100 then throw s!"{path}.podilNaKapitalu: součet přesahuje 100 %"
      if total * share % 100 != 0 then throw s!"{o.path}.vyplataZisku: každý podíl musí vyjít na celé Kč"
      let gross := total * share / 100
      others := others - gross
      let (mode, tax, info) ← if person then do
          let since ← optionalDate a "drzbaOd"
          if day.any (fun d => since.any (·.toEpochDay.val > d.toEpochDay.val)) then
            throw s!"{a.path}.drzbaOd: účast vznikla až po rozhodném dni"
          pure ("srazka", some (dividendWithholding gross), [])
        else parentPayment a pct day gross
      if !person then edges := (id, who) :: edges
      let details := [("rozhodnyDen", toJson (day.map toString)), ("vyplacenoDne", toJson (pay.map toString)),
        ("srazkaDne", toJson (if mode == "srazka" && gross > 0 then withheldDay.map toString else none))]
      let transfer : Transfer := {
        payer := id, event := s!"{id}.{p.year}.podil", recipient := who, gross, withheld := tax
        mode, details := details ++ info, unresolved := tax.isNone }
      transfers := transfer :: transfers
    out := ({ id, amount := total, retained := available - total, others, payments := transfers.reverse } :
      Distribution) :: out
  let mut done := []
  for id in p.list "firma" do
    done ← (visit edges [] done id).mapError fun e => s!"{p.data.path}.{id}.ucast: {e}"
  return out.reverse

def performance (o : InputObj) (incoming : List Transfer) (cost : Int) : Except String Fields := do
  let included ← optionalFlag o "vynosyZahrnuty"
  let direct ← optionalAmount o "primeNaklady"
  let proven ← optionalAmount o "prokazanaRezie"
  let profit ← if has o "vysledekPredMzdou" then some <$> signedAmount o "vysledekPredMzdou" else pure none
  let missing := [("dan", Json.null), ("poDani", Json.null)]
  if incoming.isEmpty && (included.isSome || direct.isSome || proven.isSome) then
    throw s!"{o.path}: úpravy držby vyžadují účast v dceři"
  let some gross := profit | return ("duvod", .str "Chybí výsledek před mzdou.") :: missing
  let nonzero := incoming.filter (·.gross != 0)
  if !incoming.isEmpty && (direct.isNone || (!nonzero.isEmpty && (included != some true ||
      nonzero.any (fun t => !["osvobozeno", "podminene"].contains t.mode)))) then
    return ("duvod", .str "Pro DPPO matky doložte osvobození, zahrnutí výnosů a přímé náklady.") :: missing
  let income := (incoming.map (·.gross)).sum
  let adjustment := holdingCosts income (direct.getD 0) proven
  let result := assess (gross - cost) { adjustment := adjustment - income }
  return [("vysledek", toJson (gross - cost)), ("osvobozeno", toJson income), ("souvisejici", exactNumber adjustment),
    ("zaklad", exactNumber result.base), ("zaokrouhleno", toJson result.rounded),
    ("dan", toJson result.tax), ("poDani", toJson (gross - cost - result.tax))]

def trusts (p : Plan) (adults : List String) (payments : List Transfer) : Except String (Fields × List Transfer) := do
  let mut funds := []
  let mut paid := []
  for id in p.list "sverenskyFond" do
    let f ← p.get id
    let people := p.list "osoba"
    let founder ← label f "zakladatel"
    unless people.contains founder do throw s!"{f.path}.zakladatel: neznámá osoba"
    let managers ← references f "spravci" people
    let recipients ← references f "obmysleni" adults
    if managers.isEmpty || !validManagers founder recipients managers (← flag f "jednajiSpolecne") then
      throw s!"{f.path}.spravci: ověřte nezávislého správce a společné jednání podle § 1454"
    let mut profit := (← requiredAmount f "ziskKPlneni").toNat
    let [(source, money)] ← entries f "majetek" | throw s!"{f.path}.majetek: doložte právě jeden zdroj"
    let asset ← inputObj (f.path ++ ".majetek." ++ source) money ["vyclenil", "zustatek"]
    let owner ← if has asset "vyclenil" then some <$> label asset "vyclenil" else pure none
    if owner.any (!people.contains ·) then throw s!"{asset.path}.vyclenil: neznámá osoba"
    let mut balance ← requiredAmount asset "zustatek"
    let events ← (← entries f "plneni").mapM fun (event, data) => do
      let a ← inputObj (f.path ++ ".plneni." ++ event) data ["den", "prijemce", "castka"]
      let some d ← dateInYear a "den" p.year | throw s!"{a.path}.den je povinný"
      return (d, event, a)
    let received := receipts payments id
    if !events.isEmpty && received.any (·.gross > 0) then
      throw s!"{f.path}.plneni: plnění a nové podíly v témže roce vyžadují průběžnou evidenci zisku"
    let mut previous := none
    let mut total := 0
    for (date, event, a) in events.mergeSort (fun a b => a.1.toEpochDay.val ≤ b.1.toEpochDay.val) do
      if previous == some date then throw s!"{a.path}.den: pořadí více plnění v jeden den není určeno"
      previous := some date
      let who ← label a "prijemce"
      unless recipients.contains who do throw s!"{a.path}.prijemce: příjemce není obmyšlený"
      let amount ← requiredAmount a "castka"
      let part := trustProfit profit amount.toNat
      let rest := amount - part
      if rest > balance then throw s!"{a.path}.castka: nestačí zůstatek fondu"
      let free ← match owner with
        | some name => pure (trustFree name who (← p.parents who) (← p.parents name))
        | none => pure false
      let info := [("den", toJson (toString date)), ("zeZisku", toJson part), ("zMajetku", toJson rest),
        ("zdroj", toJson source), ("osvobozenyMajetek", toJson (if free then some rest else none))]
      let transfer : Transfer := {
        payer := id, event, recipient := who, gross := amount, withheld := some (trustWithholding part)
        mode := "plneniFondu", details := info, unresolved := rest > 0 && !free }
      paid := transfer :: paid
      profit := profit - part
      balance := balance - rest
      total := total + amount
    funds := (id, Json.mkObj (cash received ++ [("zbyvaZisk", toJson profit), ("zbyvaMajetek", toJson balance),
      ("vyplaceno", toJson total)])) :: funds
  return (funds, paid.reverse)

end CzTax.Linked
