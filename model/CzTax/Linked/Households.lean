import CzTax.Linked.Inputs

/-! Mesicni clenstvi a narok se posuzuji zvlast. Uroky maji jediny strop pro celou domacnost. -/

namespace CzTax.Linked
open Lean CzLaw.Zdp.Dpfo

abbrev Months := List (Fin 12)
def allMonths : Months := List.finRange 12
def monthNumbers (ms : Months) := toJson (allMonths.filter ms.contains |>.map (·.val + 1))

def monthMap (o : InputObj) (k : String) (allowed : List String) : Except String (List (String × Months)) := do
  let m ← o.object k allowed
  m.fields.toList.mapM fun (key, _) => do
    return (key, (← claimMonths m key false).getD [])

structure Loan where
  id : String
  amount : Int
  months : Months
  legacy : Bool
  priority : Int
  recipients : List String
  deriving Inhabited

private def loans (p : Plan) (id : String) (members : List String) : Except String (Fields × Fields) := do
  let mut items : List Loan := []
  for key in p.list "hypoteka" do
    let m ← p.get key
    let home ← label m "domacnost"
    unless (p.list "domacnost").contains home do throw s!"{m.path}.domacnost: neznámá domácnost"
    if home != id then continue
    let borrowers ← references m "dluznici" members
    if borrowers.isEmpty then throw s!"{m.path}.dluznici: chybí účastník smlouvy"
    let choice ← label m "uplatnuje"
    let split := choice == "rovnymDilem"
    unless split || borrowers.contains choice do throw s!"{m.path}.uplatnuje: vyberte dlužníka nebo rovnymDilem"
    let amount ← requiredAmount m "uroky"
    let date ← optionalDate m "obstaranoDne"
    if date.any (·.year.toInt > (p.year : Int)) then throw s!"{m.path}: budoucí obstarání bytové potřeby"
    let priority ← num m "poradi"
    if items.any (·.priority == priority) then throw s!"{m.path}.poradi: určete jednoznačné pořadí čerpání limitu"
    let months ← if has m "mesice" then do
        if has m "urokyMesicu" then throw s!"{m.path}: měsíce zadávejte jen jednou"
        pure ((← claimMonths m "mesice" false).getD [])
      else do
        let count ← monthsPaid m "urokyMesicu" (if amount > 0 then 12 else 0)
        pure (allMonths.take count)
    if amount > 0 && months.isEmpty then throw s!"{m.path}.mesice: chybí měsíce platby"
    items := { id := key, amount, months, priority, legacy := p.year == 2020 || date.any (legacyHousing ·.year.toInt),
               recipients := if split then borrowers else [choice] } :: items
  if items.isEmpty then return ([], [])
  if items.length > 1 then
    for loan in items do
      let m ← p.get loan.id
      if !has m "obstaranoDne" || loan.priority == 0 || (loan.months.length < 12 && !has m "mesice") then
        throw s!"{m.path}: u více úvěrů zadejte obstaranoDne, poradi a při části roku mesice"
  let sum (old : Bool) := ((items.filter (·.legacy == old)).map (·.amount)).sum
  let months (old : Bool) := ((items.filter (·.legacy == old)).flatMap (·.months)).eraseDups.length
  let fields := [("uroky", toJson (sum false)), ("urokyMesicu", toJson (months false)),
    ("urokyStare", toJson (sum true)), ("urokyStareMesicu", toJson (months true)),
    ("urokyDomacnostMesicu", toJson (items.flatMap (·.months)).eraseDups.length)]
  let d ← parseInterest ((Params.ofYear? p.year).getD p2026) (← inputObj id (Json.mkObj fields) (fields.map Prod.fst))
  let mut total := d.interest
  let mut old := { d with mortgageInterest := 0 }.interest
  let mut recent := { d with legacyInterest := 0 }.interest
  let mut allocations := []
  let mut shares : List (String × Int) := []
  for loan in items.mergeSort (·.priority ≤ ·.priority) do
    let amount := min total (min loan.amount (if loan.legacy then old else recent))
    total := total - amount
    if loan.legacy then old := old - amount else recent := recent - amount
    let part := amount / loan.recipients.length
    for who in loan.recipients do
      shares := (who, part + (shares.lookup who).getD 0) :: shares
    let row := Json.mkObj [("poLimitu", toJson amount), ("staryRezim", toJson loan.legacy),
      ("neuplatneno", toJson (amount - part * loan.recipients.length)),
      ("podily", Json.mkObj (loan.recipients.map (·, toJson part)))]
    allocations := (loan.id, row) :: allocations
  let personal := members.filterMap fun who => do
    return (who, Json.mkObj (("urokyPodilPoLimitu", toJson (← shares.lookup who)) :: fields))
  return (allocations, personal)

structure Family where
  id : String
  members : List String
  timeline : List (String × Months)
  children : Fields
  shared : Bool
  mortgages : Fields
  deductions : Fields
  spouses : List String
  cooperation : Option (String × String × Json)
  deriving Inhabited

def Family.present (h : Family) (who : String) (m : Fin 12) :=
  ((h.timeline.lookup who).getD []).contains m

private def buildFamily (p : Plan) (adults : List String) (id : String) : Except String Family := do
  let h ← p.get id
  let all ← references h "clenove" (p.list "osoba")
  let members := adults.filter all.contains
  if members.isEmpty then throw s!"{h.path}.clenove: chybí osoba s vlastním výpočtem"
  let partials ← monthMap h "clenstvi" all
  let timeline := ((p.list "osoba").filter all.contains).map fun who => (who, (partials.lookup who).getD allMonths)
  if timeline.any (·.2.isEmpty) then throw s!"{h.path}.clenstvi: člena bez měsíců vynechte"
  let spouses ← if has h "manzele" then references h "manzele" members else pure []
  if has h "manzele" && spouses.length != 2 then throw s!"{h.path}.manzele: uveďte oba manžele"
  let (mortgages, deductions) ← loans p id members
  let cooperation ← if has h "spoluprace" then do
      let keys := ["podilProcent", "jmenovatelPodilu", "mesicu", "umrti"]
      let a ← h.object "spoluprace" ("podnikatel" :: "manzel" :: keys)
      let src ← label a "podnikatel"
      let dst ← label a "manzel"
      unless spouses.contains src && (spouses.erase src).contains dst do
        throw s!"{a.path}: přiřaďte spolupráci dvěma různým manželům"
      pure (some (src, dst, only a keys))
    else pure none
  let f : Family := ⟨id, members, timeline, [], has h "deti", mortgages, deductions, spouses, cooperation⟩
  let mut children := []
  let mut seen := []
  for (child, data) in ← entries h "deti" do
    let c ← inputObj (h.path ++ ".deti." ++ child) data ["rodice", "poradi", "mesice", "ztpp", "uplatnuje"]
    unless all.contains child do throw s!"{c.path}: dítě musí být členem domácnosti"
    let parents ← references c "rodice" (members.erase child)
    let periods := (← claimMonths c "mesice" false).getD allMonths
    let claims ← match c.field "uplatnuje" .null with
      | .str name => pure [(name, periods)]
      | _ => monthMap c "uplatnuje" parents
    let order ← requiredAmount c "poradi"
    if order == 0 then throw s!"{c.path}.poradi musí být kladné"
    let _ ← flag c "ztpp"
    let mut used := []
    for (who, ms) in claims do
      unless parents.contains who do throw s!"{c.path}.uplatnuje: vyberte oprávněného rodiče"
      for m in ms do
        if used.contains m then throw s!"{c.path}.uplatnuje: překryv rodičů v měsíci {m.val + 1}"
        unless periods.contains m && f.present who m && f.present child m do
          throw s!"{c.path}.uplatnuje: chybí nárok nebo členství v měsíci {m.val + 1}"
        if seen.contains (order, m) then throw s!"{c.path}.poradi: stejné pořadí už má jiné dítě v měsíci {m.val + 1}"
        seen := (order, m) :: seen
        used := m :: used
      if !ms.isEmpty then
        let claim := only c ["poradi", "ztpp"]
        children := (who, if ms.length == 12 then claim else claim.setObjVal! "mesice" (monthNumbers ms)) :: children
    if used.length != periods.length then throw s!"{c.path}.uplatnuje: nepřiřazené měsíce nároku"
  return { f with children := children.reverse }

def families (p : Plan) (adults : List String) : Except String (List Family) := do
  let homes ← (p.list "domacnost").mapM (buildFamily p adults)
  if homes.isEmpty && !(p.list "hypoteka").isEmpty then throw s!"{p.data.path}: hypotéka vyžaduje domácnost"
  for who in p.list "osoba" do
    let ms := homes.flatMap fun h => (h.timeline.lookup who).getD []
    if ms.length != ms.eraseDups.length then throw s!"{p.data.path}.{who}: souběžné členství ve dvou domácnostech"
    if (homes.filter (fun h => h.members.contains who && !h.mortgages.isEmpty)).length > 1 then
      throw s!"{p.data.path}.{who}: ověřte společný limit úvěrů při stěhování"
    if (homes.filter (fun h => h.cooperation.any fun (a,b,_) => who == a || who == b)).length > 1 then
      throw s!"{p.data.path}.{who}: souběh spoluprací"
  return homes

def applyFamilies (homes : List Family) (id : String) (o : InputObj) (data : Json) : Except String Json := do
  let mut result := data
  let mine := homes.filter (·.members.contains id)
  let personal ← entries o "osobni"
  if mine.any (·.shared) then
    if (personal.lookup "deti").isSome then throw s!"{o.path}.osobni.deti: děti už zadává domácnost"
    let claims := ((mine.flatMap (·.children)).filter (·.1 == id)).map Prod.snd
    unless claims.isEmpty do
      result := mergePatch result (Json.mkObj [("osobni", Json.mkObj [("deti", toJson claims)])])
  if !mine.isEmpty && ["manzelSDitetemDo3", "manzel"].any (fun key => personal.lookup key == some (.bool true)) then
    let [h] := mine.filter (·.spouses.contains id) | throw s!"{o.path}.osobni: ověřte vazbu manželů"
    let some partner := (h.spouses.erase id).head? | throw s!"{o.path}: chybí manžel"
    let a ← o.object "osobni" (personal.map Prod.fst)
    let _ ← requiredAmount a "prijemManzela"
    for m in (← claimMonths a "mesiceManzela" false).getD allMonths do
      unless h.present id m && h.present partner m do throw s!"{a.path}.mesiceManzela: chybí společné členství"
  for h in mine do
    if !h.mortgages.isEmpty then
      for (key, _) in ← entries o "odpocty" do
        if key.startsWith "uroky" then throw s!"{o.path}.odpocty.{key}: úroky už zadává domácnost"
      if let some d := h.deductions.lookup id then
        result := mergePatch result (Json.mkObj [("odpocty", d)])
  return result

end CzTax.Linked
