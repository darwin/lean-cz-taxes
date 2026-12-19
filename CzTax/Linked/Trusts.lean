import CzTax.Linked.Payments

/-! Zisk, ostatni majetek a role k datu jednotliveho plneni fondu. -/

namespace CzTax.Linked
open Lean Std.Time CzLaw.Zdp.Dppo

private structure Asset where
  id : String
  owner : Option String
  method : String
  acquired : Option PlainDate
  relationships : Fields
  balance : Int

private def assets (p : Plan) (f : InputObj) (recipients : List String) : Except String (List Asset) := do
  let sources ← entries f "majetek"
  sources.mapM fun (key, data) => do
    let a ← inputObj (f.path ++ ".majetek." ++ key) data ["vyclenil", "zustatek", "zpusob", "nabytoDne", "vztah"]
    let owner ← if has a "vyclenil" then some <$> label a "vyclenil" else pure none
    if owner.any (!(p.list "osoba").contains ·) then throw s!"{a.path}.vyclenil: neznámá osoba"
    let method ← if has a "zpusob" then label a "zpusob" else pure "zaZivota"
    unless ["zaZivota", "proPripadSmrti", "neznamy"].contains method do throw s!"{a.path}.zpusob: neznámé nabytí"
    let acquired ← optionalDate a "nabytoDne"
    if (sources.length > 1 || method == "proPripadSmrti") && (acquired.isNone || !has a "zpusob") then
      throw s!"{a.path}: doložte zpusob a nabytoDne"
    if acquired.any (·.year.toInt > (p.year : Int)) then throw s!"{a.path}: majetek z budoucího roku"
    let relationships ← entries a "vztah"
    for (who, rel) in relationships do
      unless recipients.contains who && [Json.str "pribuzny", .str "domacnost"].contains rel do
        throw s!"{a.path}.vztah: obmyšlený a doložený vztah podle § 10 odst. 3 písm. c)"
    return ⟨key, owner, method, acquired, relationships, ← requiredAmount a "zustatek"⟩

private def active (limits : InputObj) (role : String) (people : List String) (day : PlainDate) :
    Except String (List String) := do
  let roles ← limits.object role people
  people.filterM fun who => do
    let r ← roles.object who ["od", "do"]
    let first ← optionalDate r "od"
    let last ← optionalDate r "do"
    if first.any (fun d => last.any (·.toEpochDay.val < d.toEpochDay.val)) then
      throw s!"{r.path}: neplatné období role"
    return first.all (·.toEpochDay.val ≤ day.toEpochDay.val) && last.all (·.toEpochDay.val ≥ day.toEpochDay.val)

private def withdraw (p : Plan) (a : InputObj) (day : PlainDate) (who : String) (money : List Asset)
    (amount : Int) : Except String (List Asset × Fields × Int) := do
  let breakdown ← a.object "cerpani" (money.map (·.id))
  let mut parts := []
  let mut next := []
  let mut total := 0
  let mut unknown := 0
  for x in money do
    let take ← if money.length == 1 && !has a "cerpani" then pure amount else num breakdown x.id
    if take > x.balance then throw s!"{a.path}.cerpani.{x.id}: nestačí zůstatek fondu"
    next := { x with balance := x.balance - take } :: next
    if take == 0 then continue
    if x.acquired.any (·.toEpochDay.val > day.toEpochDay.val) then throw s!"{a.path}: zdroj dosud nebyl nabyt"
    let relation := x.relationships.lookup who
    let free ← match x.owner with
      | some owner => do
        let parents ← p.parents who
        let ofOwner ← p.parents owner
        pure (x.method != "neznamy" && trustFree owner who parents ofOwner (x.method == "proPripadSmrti")
          (relation == some (.str "pribuzny")) (relation == some (.str "domacnost")))
      | none => pure false
    if !free then unknown := unknown + take
    total := total + take
    parts := (x.id, Json.mkObj [("castka", toJson take), ("vyclenil", toJson x.owner), ("zpusob", toJson x.method),
      ("osvobozeno", if free then .bool true else .null), ("zustatek", toJson (x.balance - take))]) :: parts
  if total != amount then throw s!"{a.path}.cerpani: rozpis zdrojů musí pokrýt {amount} Kč po vyčerpání zisku"
  return (next.reverse, parts, unknown)

def trusts (p : Plan) (adults : List String) (payments accrued : List Transfer) :
    Except String (Fields × List Transfer) := do
  let mut funds := []
  let mut paid := []
  for id in p.list "sverenskyFond" do
    let f ← p.get id
    let people := p.list "osoba"
    let founder ← label f "zakladatel"
    unless people.contains founder do throw s!"{f.path}.zakladatel: neznámá osoba"
    let managers ← references f "spravci" people
    let recipients ← references f "obmysleni" adults
    let limits ← f.object "platnost" ["spravci", "obmysleni"]
    let joint ← flag f "jednajiSpolecne"
    let mut profit := (← requiredAmount f "ziskKPlneni").toNat
    let mut money ← assets p f recipients
    let events ← (← entries f "plneni").mapM fun (event, data) => do
      let a ← inputObj (f.path ++ ".plneni." ++ event) data ["den", "prijemce", "castka", "poradi", "cerpani", "ziskPred"]
      let some d ← dateInYear a "den" p.year | throw s!"{a.path}.den je povinný"
      return ((d.toEpochDay.val, ← num a "poradi"), d, event, a)
    let received := receipts payments id
    let booked := receipts accrued id
    let details ← performance p.year f booked 0 true
    let validate (ms rs : List String) : Except String Unit := do
      if ms.isEmpty || !validManagers founder rs ms joint then
        throw s!"{f.path}.spravci: ověřte nezávislého správce a společné jednání podle § 1454"
    if events.isEmpty then validate managers recipients
    let mut known := true
    let mut previous : Option (Int × Int) := none
    let mut total := 0
    for (key, day, event, a) in events.mergeSort (fun a b => if a.1.1 == b.1.1 then a.1.2 ≤ b.1.2 else a.1.1 < b.1.1) do
      if previous.any (fun v => v.1 == key.1 && (v == key || v.2 == 0)) then
        throw s!"{a.path}.poradi: pořadí více plnění v jeden den není určeno"
      previous := some key
      let who ← label a "prijemce"
      let activeRecipients ← active limits "obmysleni" recipients day
      validate (← active limits "spravci" managers day) activeRecipients
      unless activeRecipients.contains who do throw s!"{a.path}.prijemce: příjemce není obmyšlený k datu plnění"
      let amount ← requiredAmount a "castka"
      total := total + amount
      let confirmation ← optionalAmount a "ziskPred"
      let required := (received ++ booked).any (·.gross > 0) || has f "vynosy"
      if !known || (required && confirmation.isNone) then
        known := false
        let info := [("den", toJson (toString day)), ("zeZisku", .null), ("zMajetku", .null),
          ("rozpis", Json.mkObj []), ("postup", .str "Doložte ziskPred u každého plnění od prvního chybějícího stavu.")]
        paid := ({ payer := id, event, recipient := who, gross := amount, withheld := none
                   mode := "plneniFondu", details := info, unresolved := true } : Transfer) :: paid
        continue
      let before := (confirmation.map Int.toNat).getD profit
      let part := trustProfit before amount.toNat
      let rest := amount - part
      let (next, parts, unknown) ← withdraw p a day who money rest
      money := next
      let info := [("den", toJson (toString day)), ("poradi", toJson key.2), ("ziskPred", toJson before),
        ("zmenaZisku", toJson ((before : Int) - profit)), ("ziskPo", toJson (before - part)),
        ("zeZisku", toJson part), ("zMajetku", toJson rest), ("rozpis", Json.mkObj parts),
        ("zdroj", toJson (money.head?.map (·.id) |>.filter fun _ => money.length == 1)),
        ("osvobozenyMajetek", toJson (rest - unknown)), ("majetekKPosouzeni", toJson unknown)]
      paid := ({ payer := id, event, recipient := who, gross := amount, withheld := some (trustWithholding part)
                 mode := "plneniFondu", details := info, unresolved := unknown > 0 } : Transfer) :: paid
      profit := before - part
    let balances := Json.mkObj (money.map fun x => (x.id, toJson x.balance))
    funds := (id, Json.mkObj (cash received ++ details ++ [("zbyvaZisk", if known then toJson profit else .null),
      ("zbyvaMajetek", if known then toJson (money.map (·.balance)).sum else .null),
      ("zustatky", if known then balances else .null), ("vyplaceno", toJson total),
      ("vynosy", f.field "vynosy" .null), ("naklady", f.field "naklady" .null)])) :: funds
  return (funds, paid.reverse)

end CzTax.Linked
