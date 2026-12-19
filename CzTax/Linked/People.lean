import CzTax.Linked.Payments
import CzTax.Data

/-! Osobni vstup obsahuje vsechny zamestnavatele a zustava rozlisitelny od toku po srazkach. -/

namespace CzTax.Linked
open Lean CzLaw.Zdp.Dpfo

structure Job where
  person : String
  company : String
  payer : Nat
  first : Nat
  second : Nat

def jobs (p : Plan) (people : List String) : Except String (List Job) := do
  let mut result := []
  for (id, index) in (p.list "firma").zipIdx do
    let o ← p.get id
    let wages ← entries o "mzda"
    if wages.length > 1 then throw s!"{o.path}.mzda: zatím lze zadat jednoho zaměstnance na firmu"
    for (who, v) in wages do
      let path := s!"{o.path}.mzda.{who}"
      unless people.contains who do throw s!"{path}: očekávám osobu s vlastním výpočtem"
      let (a, b) := match v with
        | .arr #[a, b] => (a, b)
        | _ => (v, v)
      let some first := natValue a | throw s!"{path}: očekávám mzdu nebo dvě mzdy za pololetí v celých Kč"
      let some second := natValue b | throw s!"{path}: očekávám druhou mzdu v celých Kč"
      result := (⟨who, id, index + 1, first, second⟩ : Job) :: result
  return result.reverse

private def contracts (person : Nat) (o : InputObj) (work : List Job) : Except String Json := do
  let signed ← label o "prohlaseniU"
  unless work.any (fun w => w.company == signed && w.first > 0 && w.second > 0) do
    throw s!"{o.path}.prohlaseniU: zvolte jednoho celoročního zaměstnavatele"
  for key in ["zamestnani", "dpp", "mzdyPoMesicich", "prace"] do
    if has o key then throw s!"{o.path}.{key}: mzdy již zadávají firmy"
  let mut items := #[]
  for job in work do
    for m in [1:13] do
      let wage := if m ≤ 6 then job.first else job.second
      if wage == 0 then continue
      items := items.push (Json.mkObj [("platce", toJson job.payer), ("vztah", toJson 1), ("mesic", toJson m),
        ("druh", .str "pomer"), ("sjednano", toJson wage), ("castka", toJson wage),
        ("prohlaseni", toJson (job.company == signed)), ("slevy", toJson (job.company == signed))])
  return Json.mkObj [("osoba", toJson person), ("vztahy", .arr items)]

private def foreignDividend (o : InputObj) (data : Json) : Except String (Json × Option Int) := do
  unless has o "zahranicniDividenda" do return (data, none)
  if has o "samostatnyZaklad" || has o "zapocetZahranicniDane" then
    throw s!"{o.path}.zahranicniDividenda: zahraniční příjem zadejte jen jednou"
  let keys := ["stat", "prijem", "dan", "sazbaSmlouvy"]
  let a ← o.object "zahranicniDividenda" ("zahrnout" :: keys)
  let income ← requiredAmount a "prijem"
  let tax ← requiredAmount a "dan"
  if tax > income then throw s!"{a.path}.dan přesahuje příjem"
  let source := (only a keys).setObjVal! "zaklad" (.str "samostatny")
  let patch := Json.mkObj [("samostatnyZaklad", Json.mkObj [("zahranicniDividendy", toJson income)]),
    ("zapocetZahranicniDane", .arr #[source])]
  let _ ← parseForeign (← inputObj a.path patch variantKeys)
  unless ← requiredFlag a "zahrnout" do return (data, none)
  return (mergePatch data patch, some (income - tax))

-- Klic je cely vstup v jedinem behu pro pevny rok a volbu korekci. Tuzemske podily DPFO nemeni.
structure Cache where
  indices : Std.TreeMap String Nat := {}
  assessed : Array Assessment := #[]
  inputs : Array Json := #[]

def Cache.add (cache : Cache) (params : Params) (forms : Bool) (path id : String) (data : Json) :
    Except String (Cache × Nat × Assessment) := do
  let key := id ++ "." ++ data.compress
  if let some i := cache.indices.get? key then
    if let some r := cache.assessed[i]? then return (cache, i, r)
  let j ← inputObj path data variantKeys
  let [v] ← parseColumns params forms j id | throw s!"{path}: očekávám jediného poplatníka"
  let r ← (v.assess params).mapError fun e => s!"{path}.pojistne: {e}"
  let i := cache.assessed.size
  return (⟨cache.indices.insert key i, cache.assessed.push r, cache.inputs.push data⟩, i, r)

def intField (row : Json) (key : String) : Option Int := (row.getObjVal? key >>= Json.getInt?).toOption

def personalKeys := ["danPoBonusu", "danCelkem", "odvody", "tokPoOdvodech", "hrubePodily", "vyplaty", "srazka",
  "hrubaMzda", "zahraniciPoSrazce", "zdravotni", "duchodove", "socialniZamestnance", "zdravotniZamestnance",
  "doplatekDane"]

private def incomplete (params : Params) (o : InputObj) (r : Assessment) : Option String := Id.run do
  if (natValue (o.field "zamestnani" .null)).any (· > 0) then
    return some "Roční mzda nezahrnuje pojistné. Zadejte měsíční mzdy nebo pracovní vztahy."
  if has o "osvc" || has o "pausalniRezim" then
    if (intField r.amounts "zdravotni").isNone || (intField r.amounts "duchodove").isNone then
      return some "Doplňte zdravotní a důchodové pojistné OSVČ."
  if has o "dpp" && r.variant.agreements.any (·.insured params) then
    return some "Ověřte pojistné a minimum u DPP přes prace."
  return none

structure Person where
  row : Json
  costs : List (String × Int)

def person (p : Plan) (params : Params) (forms : Bool) (f : Family) (id : String) (index : Nat)
    (work : List Job) (income : List Transfer) (cache : Cache) : Except String (Cache × Person) := do
  let o ← p.get id
  let basic := only o variantKeys
  let mut data ← f.apply id o basic
  if !work.isEmpty then data := data.setObjVal! "prace" (← contracts index o work)
  else if has o "prohlaseniU" then throw s!"{o.path}.prohlaseniU: firma nevyplácí mzdu"
  let (annual, abroad) ← foreignDividend o data
  let auto := !work.isEmpty || !income.isEmpty || abroad.isSome
  if auto && has o "tok" then throw s!"{o.path}.tok: další platby patří do dalsiTok"
  if !auto && has o "dalsiTok" then throw s!"{o.path}.dalsiTok: bez automatických příjmů použijte tok"
  let extra ← o.object "dalsiTok" ["prijato", "zaplaceno"]
  let other ← if has o "dalsiTok" then do
      let got ← requiredAmount extra "prijato"
      pure (got - (← requiredAmount extra "zaplaceno"))
    else pure 0
  let pay := cash income
  let unresolved := income.any (·.unresolved)
  let mut reasons := []
  if unresolved then reasons := ["Ověřte zdroj ostatního majetku fondu a zdanění příjemce."]
  if annual == Json.mkObj [] then
    let missing := (personalKeys.filter (fun k => (pay.lookup k).isNone)).map (·, Json.null)
    let row := Json.mkObj (pay ++ missing ++ [("doklad", .null),
      ("upozorneni", toJson ("Chybí údaje pro roční daň osoby." :: reasons))])
    return (cache, ⟨row, []⟩)
  let (next, i, r) ← cache.add params forms o.path id annual
  let costs := work.map fun job =>
    let rows := r.variant.insurance.filter (·.payer == some job.payer)
    (job.company, (rows.map (·.cost)).sum)
  let amounts := r.amounts
  let tax := intField amounts "danPoBonusu"
  let withheld := (income.filterMap (·.withheld)).sum
  let net := (income.map (·.gross)).sum - withheld
  let salary := (← num o "zamestnani") + (r.variant.insurance.map (·.cash)).sum
  let limited := incomplete params o r
  let needsFlow := ["osvc", "kapital", "najem", "ostatni", "pausalniRezim", "samostatnyZaklad",
                    "prace", "dpp", "mzdyPoMesicich"].any (has o)
  let (dues, flow) := r.totals
  let total := dues + withheld
  let mut after := flow
  if auto then
    if needsFlow && !has o "dalsiTok" then
      reasons := "Doplňte dalsiTok.prijato a dalsiTok.zaplaceno mimo automatické příjmy." :: reasons
    else
      after := some ((if work.isEmpty then 0 else salary) + abroad.getD 0 + net + other - dues + r.variant.employment.refunded)
  if let some why := limited then reasons := why :: reasons
  let known := !unresolved && limited.isNone
  let info := [("doklad", toJson i), ("upozorneni", toJson reasons), ("hrubaMzda", toJson salary),
    ("zahraniciPoSrazce", toJson (abroad.getD 0)), ("zapocet", exactNumber ((r.credit.map (·.2.1)).getD 0)),
    ("platci", Json.mkObj (work.map fun job => (job.company, toJson job.payer))),
    ("danPoBonusu", if unresolved then .null else toJson tax),
    ("danCelkem", if unresolved then .null else toJson (tax.map (· + r.outsideTax + withheld))),
    ("odvody", if known then toJson total else .null), ("tokPoOdvodech", if known then toJson after else .null),
    ("doplatekDane", if unresolved then .null else toJson (intField (r.paymentAmounts params) "doplatekDane"))]
  let insurance := ["zdravotni", "duchodove", "socialniZamestnance", "zdravotniZamestnance"]
  return (next, ⟨Json.mkObj (info ++ pay ++ insurance.map fun k => (k, toJson (intField amounts k))), costs⟩)

def familyRow (f : Family) (people : Fields) : Fields := Id.run do
  if f.id.isEmpty then return []
  let rows := f.members.filterMap (fun id => people.lookup id)
  let sums := personalKeys.map fun k =>
    let values := rows.mapM fun row => intField row k
    (k, toJson (values.map List.sum))
  return [(f.id, Json.mkObj (("clenove", toJson f.members) :: sums))]

end CzTax.Linked
