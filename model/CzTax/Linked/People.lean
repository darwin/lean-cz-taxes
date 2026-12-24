import CzTax.Linked.Households
import CzTax.Linked.Payments
import CzTax.Data

/-! Osobni vstup obsahuje vsechny zamestnavatele a zustava rozlisitelny od toku po srazkach. -/

namespace CzTax.Linked
open Lean CzLaw.Zdp.Dpfo

structure Job where
  person : String
  company : String
  payer : Nat
  months : List (Nat × Json)

private def salary (path : String) (year m : Nat) (v : Json) : Except String (Option (Nat × Json)) := do
  if let some n := natValue v then
    if n == 0 then return none
    return some (m, Json.mkObj [("castka", v), ("sjednano", v)])
  let w ← inputObj s!"{path}[{m-1}]" v ["od", "do", "castka", "sjednano", "hodiny", "narocnaPrace", "rizikoveSmeny"]
  discard <| requiredAmount w "castka"
  discard <| interval w (daysIn year m)
  return some (m, v.setObjVal! "sjednano" (w.field "sjednano" (w.field "castka" .null)))

def jobs (p : Plan) (people : List String) : Except String (List Job) := do
  let mut result := []
  for (id, index) in (p.list "firma").zipIdx do
    let o ← p.get id
    for (who, v) in ← entries o "mzda" do
      let path := s!"{o.path}.mzda.{who}"
      unless people.contains who do throw s!"{path}: očekávám osobu s vlastním výpočtem"
      let values ← match v with
        | .arr #[a, b] => pure (List.replicate 6 a ++ List.replicate 6 b)
        | .arr a => do
          if a.size != 12 then throw s!"{path}: uveďte dvě pololetí nebo dvanáct měsíců"
          pure a.toList
        | _ => pure (List.replicate 12 v)
      let months ← values.zipIdx.filterMapM fun (value, i) => salary path p.year (i+1) value
      result := (⟨who, id, index + 1, months⟩ : Job) :: result
  return result.reverse

/-- Deti s narokem v danem mesici ve tvaru pro mesicni vypocet zalohy. -/
private def monthlyChildren (data : Json) (m : Nat) : List Json := Id.run do
  let children := (data.getObjVal? "osobni" >>= (·.getObjVal? "deti") >>= (·.getArr?)).toOption.getD #[]
  return children.toList.zipIdx.filterMap fun (child, i) => match child with
    | .bool ztpp => some (Json.mkObj [("poradi", toJson (i + 1)), ("ztpp", toJson ztpp)])
    | .obj fields =>
      let covered := match fields.get? "mesice" with
        | some (.arr ms) => ms.contains (toJson m)
        | _ => true
      if covered then some (Json.mkObj (fields.toList.filter (·.1 != "mesice"))) else none
    | _ => some child

private def contracts (person : Nat) (o : InputObj) (data : Json) (work : List Job) : Except String Json := do
  let declarations ← match o.field "prohlaseniU" .null with
    | .str text => pure [(text, allMonths)]
    | .obj _ => monthMap o "prohlaseniU" (work.map (·.company))
    | _ => throw s!"{o.path}.prohlaseniU: uveďte plátce nebo seznamy měsíců podle ID"
  let mut signed := []
  for (company, months) in declarations do
    for m in months do
      if signed.contains m then throw s!"{o.path}.prohlaseniU: souběžné prohlášení v měsíci {m.val+1}"
      unless work.any (fun w => w.company == company && (w.months.lookup (m.val+1)).isSome) do
        throw s!"{o.path}.prohlaseniU: u plátce {company} chybí vztah v měsíci {m.val+1}"
      signed := m :: signed
  for key in ["zamestnani", "dpp", "mzdyPoMesicich", "prace"] do
    if has o key then throw s!"{o.path}.{key}: mzdy již zadávají firmy"
  let mut items := #[]
  let withChildren ← flag o "detiUPlatce"
  for job in work do
    for (m, wage) in job.months do
      let claim := ((declarations.lookup job.company).getD []).any (·.val + 1 == m)
      let children := if withChildren && claim then monthlyChildren data m else []
      let personal := if children.isEmpty then [] else [("osobni", Json.mkObj [("deti", toJson children)])]
      let item := Json.mkObj [("platce", toJson job.payer), ("vztah", toJson 1), ("mesic", toJson m),
        ("druh", .str "pomer"), ("prohlaseni", toJson claim), ("slevy", toJson claim)] |>.mergeObj (Json.mkObj personal)
      items := items.push (mergePatch wage item)
  let employerOf (x : InputObj) : Except String Job := do
    let company ← requiredText x "platce"
    let some job := work.find? (·.company == company) | throw s!"{x.path}.platce: firma {company} osobě nevyplácí mzdu"
    return job
  let claims ← (← o.entries "slevyPojistneho" ["druh", "platce", "duvod", "od", "do", "oznameno", "zadost"]).mapM fun x => do
    let job ← employerOf x
    let employer := x.field "druh" .null == .str "zaZamestnance"
    let claim := (Json.mkObj x.fields.toList).setObjVal! "platce" (toJson job.payer)
    return if employer then claim.setObjVal! "vztah" (toJson 1) else claim
  let discounts := if claims.isEmpty then [] else [("slevyPojistneho", toJson claims)]
  let savings ← (← o.entries "prispevekNaSporeni" ["platce", "uplatneno", "produkt", "zaProsinec"]).mapM fun x => do
    return (Json.mkObj x.fields.toList).setObjVal! "platce" (toJson (← employerOf x).payer)
  let contributions := if savings.isEmpty then [] else [("prispevekNaSporeni", toJson savings)]
  return Json.mkObj ([("osoba", toJson person), ("vztahy", .arr items)] ++ discounts ++ contributions)

structure Pay where
  firm : String
  employee : String
  insurance : WageInsurance
  advance : Int
  bonus : Int
  withholding : Int

/-- Zdravotni pojistovny, kterym zamestnavatel odvadi pojistne. -/
def insurers : List String := ["vzp", "vozp", "cpzp", "ozp", "zpskoda", "zpmv", "rbp"]

def unknownInsurer (path : String) : String :=
  s!"{path}.pojistovna: očekávám {", ".intercalate insurers.dropLast} nebo {insurers.getLast!}"

/-- Jedna pojistovna pro cely rok nebo seznamy mesicu. Tentyz mesic muze patrit jen jedne. -/
def insurerMonths (o : InputObj) : Except String (List (String × Months)) := do
  match o.field "pojistovna" .null with
  | .null => return []
  | .str name =>
    unless insurers.contains name do throw (unknownInsurer o.path)
    return [(name, allMonths)]
  | .obj _ =>
    let parts ← monthMap o "pojistovna" insurers
    for m in allMonths do
      if (parts.filter (·.2.contains m)).length > 1 then throw s!"{o.path}.pojistovna: dvě pojišťovny v měsíci {m.val+1}"
    return parts
  | _ => throw s!"{o.path}.pojistovna: uveďte pojišťovnu nebo seznamy měsíců podle pojišťoven"

/-- Rocni naklad na mzdy vcetne pojisteni odpovednosti `accident`, ktere se do mesicu nerozpada. -/
def payroll (params : Params) (o : InputObj) (rows : List Pay) (accident : Int) : Except String (Int × Int × Fields) := do
  let mut months := #[]
  let mut cost := accident
  for m in [1:13] do
    let payments := rows.filter (·.insurance.month == m)
    if payments.isEmpty then continue
    let wages := payments.map (·.insurance)
    let gross := (wages.map (·.value)).sum
    -- § 5a odst. 1 a § 7b odst. 1: pojistne i sleva se pocitaji jednou z uhrnu za vsechny zamestnance.
    let discount := CzLaw.SocialniPojistne.Zamestnanec.employerDiscount (wages.map (·.employerDiscountBase))
    let social := CzLaw.SocialniPojistne.Zamestnanec.employerPremium params.year (wages.map (·.bases)) - discount
    let health := (wages.map (·.health.employer)).sum
    let savings := (wages.map (·.savingsDue)).sum
    let amount := gross + social + health + savings
    cost := cost + amount
    let discounts := (if discount == 0 then [] else [("slevaFirmy", toJson discount)]) ++
      (if savings == 0 then [] else [("prispevkyNaSporeni", toJson savings)])
    months := months.push <| Json.mkObj <| discounts ++ [("mesic", toJson m), ("hrube", toJson gross), ("naklad", toJson amount),
      ("socialniFirmy", toJson social), ("zdravotniFirmy", toJson health),
      ("socialniLidi", toJson (wages.map (·.employeeSocial)).sum),
      ("zdravotniLidi", toJson (wages.map (·.health.employee)).sum),
      ("zalohy", toJson (payments.map (·.advance)).sum), ("srazky", toJson (payments.map (·.withholding)).sum),
      ("mzdy", Json.mkObj (payments.map fun a => (a.employee, toJson a.insurance.value)))]
  let booked ← num o "zauctovaneMzdy"
  if booked > 0 && !has o "vysledekPredMzdou" then throw s!"{o.path}: k zaúčtovaným mzdám doložte výsledek"
  return (cost, cost - booked, [("mzdoveMesice", .arr months), ("zauctovaneMzdy", toJson booked),
    ("zmenaNakladu", toJson (cost - booked))])

private def foreignDividend (year : Nat) (o : InputObj) (data : Json) : Except String (Json × Option Int) := do
  unless has o "zahranicniDividenda" do return (data, none)
  if has o "samostatnyZaklad" || has o "zapocetZahranicniDane" then
    throw s!"{o.path}.zahranicniDividenda: zahraniční příjem zadejte jen jednou"
  let keys := ["stat", "prijem", "dan", "sazbaSmlouvy"]
  let a ← o.object "zahranicniDividenda" ("zahrnout" :: keys)
  let income ← requiredAmount a "prijem"
  let tax ← requiredAmount a "dan"
  if tax > income then throw s!"{a.path}.dan přesahuje příjem"
  let patch ← dividendPatch year data income [only a keys]
  let _ ← parseForeign (← inputObj a.path patch variantKeys)
  unless ← requiredFlag a "zahrnout" do return (data, none)
  return (mergePatch data patch, some (income - tax))

-- Tuzemske podily nemeni DPFO. Vstupy investora vcetne puvodnich skupin zustavaji soucasti klice. Tuzemske podily DPFO nemeni.
structure Cache where
  indices : Std.TreeMap String Nat := {}
  assessed : Array Assessment := #[]
  inputs : Array Json := #[]

structure Annual where
  id : String
  data : Json
  abroad : Option Int
  work : List Job
  input : InputObj
  broker : Option Broker.Prepared

def prepare (p : Plan) (homes : List Family) (id : String) (index : Nat) (work : List Job)
    (mode : ViewInput.Mode) : Except String Annual := do
  let o ← p.get id
  let mut data ← applyFamilies homes id o (only o ("broker" :: "volbaVykladu" :: variantKeys))
  if !work.isEmpty then data := data.setObjVal! "prace" (← contracts index o data work)
  else for key in ["prohlaseniU", "slevyPojistneho", "prispevekNaSporeni", "pojistovna", "detiUPlatce"] do
    if has o key then throw s!"{o.path}.{key}: firma nevyplácí mzdu"
  let _ ← insurerMonths o
  let (raw, broker) ← expandBroker p.year o.path data mode
  if has o "zahranicniDividenda" && broker.any (fun b => (b.patch.getObjVal? "zapocetZahranicniDane").isOk) then
    throw s!"{o.path}.zahranicniDividenda: dividendy už vyplývají z výpisu"
  if mode.credit?.isSome && homes.any (fun h => h.cooperation.any fun (src, dst, _) => id == src || id == dst) then
    throw s!"{o.path}.zapocetZahranicniDane: výklady zatím nelze spojit se spoluprací manželů"
  if (data.getObjVal? "ostatni" >>= (·.getObjVal? "skupinyDerivatu")).isOk &&
      homes.any (fun h => h.cooperation.any fun (src, dst, _) => id == src || id == dst) then
    throw s!"{o.path}.ostatni.skupinyDerivatu: výklady zatím nelze spojit se spoluprací manželů"
  if broker.isSome && homes.any (fun h => h.cooperation.any fun (src, dst, _) => id == src || id == dst) then
    throw s!"{o.path}.broker: výpis zatím nelze spojit se spoluprací manželů"
  let (annual, abroad) ← foreignDividend p.year o raw
  return ⟨id, annual, abroad, work, o, broker⟩

def Cache.add (cache : Cache) (params : Params) (forms : Bool) (a : Annual)
    (pair : Option (Json × Nat)) (mode : ViewInput.Mode) : Except String (Cache × Nat × Assessment) := do
  let ⟨id, data, _, _, o, broker⟩ := a
  let path := o.path
  let (source, column) := pair.getD (data, 0)
  -- Stejne rocni soucty mohou pochazet z ruznych radku vypisu.
  let original := if broker.isSome then source.setObjVal! "broker" (o.field "broker" .null) else source
  let j ← inputObj path source annualVariantKeys
  let view ← ViewInput.read params.year j mode
  let applied := view.map fun v => (v.grouping.spec.id, v.grouping.spec.revision)
  let contract := (broker.bind (·.projection)).map fun s => (s.policy.spec.id, s.policy.spec.revision, s.saved)
  let key := (toJson (params.year, forms, id, column, applied, contract, original)).compress
  if let some i := cache.indices.get? key then
    if let some r := cache.assessed[i]? then return (cache, i, r)
  let columns ← parseAnnualColumns params forms j id broker mode
  let some item := columns[column]? | throw s!"{path}: chybí poplatník"
  let audit := broker.map fun b => b.audit.setObjVal! "tokPodleVypisu" b.flow.json
  let v := { item with name := id, broker := audit }
  let r ← (v.assess params).mapError fun e => s!"{path}.{e}"
  let i := cache.assessed.size
  return (⟨cache.indices.insert key i, cache.assessed.push r, cache.inputs.push data⟩, i, r)

def intField (row : Json) (key : String) : Option Int := (row.getObjVal? key >>= Json.getInt?).toOption

def moneyField (row : Json) (key : String) : Option Rat := do
  let .num n ← (row.getObjVal? key).toOption | none
  let cents ← wholeValue (n.mantissa * 100) n.exponent
  return (cents : Rat) / 100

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

private def cashBalance (o : InputObj) (field : String) : Except String Rat := do
  let a ← o.object field ["prijato", "zaplaceno"]
  for k in ["prijato", "zaplaceno"] do
    unless has a k do throw s!"{a.path}.{k}: chybí skutečná částka"
  return (← centAmount a "prijato") - (← centAmount a "zaplaceno")

/-- Danovy kurz ani datum obchodu samy nepotvrzuji pohyb na uctu. -/
private def brokerCash (o : InputObj) (broker : Option Broker.Prepared) : Except String (Option Rat) := do
  let some b := broker | do
    if has o "tokBrokera" then throw s!"{o.path}.tokBrokera: chybí výpis brokera"
    return some 0
  unless has o "tokBrokera" do return none
  match o.field "tokBrokera" .null with
  | .str "podleVypisu" =>
    if (b.audit.getObjVal? "podklady" >>= (·.getObjVal? "pohyby")).isOk then
      throw s!"{o.path}.tokBrokera: s dalšími pohyby zadejte skutečné částky prijato a zaplaceno"
    return some b.flow.net
  | .obj _ => return some (← cashBalance o "tokBrokera")
  | _ => throw s!"{o.path}.tokBrokera: potvrďte podleVypisu nebo zadejte prijato a zaplaceno"

structure Person where
  row : Json
  costs : List Pay

def person (params : Params) (forms : Bool) (homes : List Family) (prepared : List Annual)
    (a : Annual) (income : List Transfer) (cache : Cache) (mode : ViewInput.Mode) : Except String (Cache × Person) := do
  let ⟨id, annual, abroad, work, o, broker⟩ := a
  let mut pair := none
  for (src, dst, spec) in homes.filterMap (·.cooperation) do
    if id != src && id != dst then continue
    let some owner := prepared.find? (·.id == src) | throw s!"{o.path}: chybí podnikatel"
    let some partner := prepared.find? (·.id == dst) | throw s!"{o.path}: chybí manžel"
    let source := owner.data.setObjVal! "spoluprace" (spec.setObjVal! "manzel" partner.data)
    pair := some (source, if id == src then 0 else 1)
  let portfolio ← brokerCash o broker
  let auto := !work.isEmpty || !income.isEmpty || abroad.isSome || broker.isSome
  if auto && has o "tok" then throw s!"{o.path}.tok: další platby patří do dalsiTok"
  if !auto && has o "dalsiTok" then throw s!"{o.path}.dalsiTok: bez automatických příjmů použijte tok"
  let other ← if has o "dalsiTok" then cashBalance o "dalsiTok" else pure 0
  let pay := cash income
  let unresolved := income.any (·.unresolved)
  let mut reasons := []
  if unresolved then reasons := ["Doložte původ plnění a zdanění příjemce."]
  if annual == Json.mkObj [] && pair.isNone && broker.isNone then
    let missing := (personalKeys.filter (fun k => (pay.lookup k).isNone)).map (·, Json.null)
    let row := Json.mkObj (pay ++ missing ++ [("doklad", .null),
      ("upozorneni", toJson ("Chybí údaje pro roční daň osoby." :: reasons))])
    return (cache, ⟨row, []⟩)
  let (next, i, r) ← cache.add params forms a pair mode
  let costs : List Pay := work.flatMap fun job =>
    let rows := r.variant.insurance.filter (·.payer == some job.payer)
    rows.map fun i =>
      let wage := r.variant.wages.find? fun w => w.payer == some job.payer && w.month == i.month
      let slip := wage.map (·.slip params [])
      ⟨job.company, id, i, (slip.map (·.advance)).getD 0, (slip.map (·.bonus)).getD 0, (wage.map (·.withheld params)).getD 0⟩
  let amounts := r.amounts
  let tax := intField amounts "danPoBonusu"
  let withheld := (income.filterMap (·.withheld)).sum
  let net := (income.map (·.gross)).sum - withheld
  let domestic := ((income.filter (·.foreign.isNone)).filterMap (·.withheld)).sum
  let salary := (← num o "zamestnani") + (r.variant.insurance.map (·.cash)).sum
  let limited := incomplete params o r
  let needsFlow := ["osvc", "kapital", "najem", "ostatni", "pausalniRezim", "samostatnyZaklad",
                    "prace", "dpp", "mzdyPoMesicich"].any (has o) ||
    broker.any (fun b => b.projection.any fun x => x.entries.any (·.event == ""))
  let (dues, flow) := r.totals
  let total := dues + domestic
  let mut after := flow.map fun n => (n : Rat)
  if auto then
    if portfolio.isNone then
      reasons := "Potvrďte tokZVypisu = podleVypisu nebo zadejte tokZVypisu.prijato a tokZVypisu.zaplaceno." :: reasons
    if needsFlow && !has o "dalsiTok" then
      reasons := "Doplňte dalsiTok.prijato a dalsiTok.zaplaceno mimo automatické příjmy." :: reasons
    else
      let base := (if work.isEmpty then 0 else salary) + abroad.getD 0 + net - dues + r.variant.employment.refunded
      after := portfolio.map fun amount => base + other + amount
  if let some why := limited then reasons := why :: reasons
  let known := !unresolved && limited.isNone
  let flowInfo := broker.toList.map fun _ => ("tokBrokera", toJson (portfolio.map amountJson))
  let info := flowInfo ++ [("spoluprace", toJson pair.isSome), ("doklad", toJson i),
    ("upozorneni", toJson reasons), ("hrubaMzda", toJson salary),
    ("zahraniciPoSrazce", toJson (abroad.getD 0)), ("zapocet", exactNumber ((r.credit.map fun c => c.1 + c.2.1).getD 0)),
    ("platci", Json.mkObj (work.map fun job => (job.company, toJson job.payer))),
    ("danPoBonusu", if unresolved then .null else toJson tax),
    ("danCelkem", if unresolved then .null else toJson (tax.map (· + r.outsideTax + domestic))),
    ("odvody", if known then toJson total else .null), ("tokPoOdvodech", if known then toJson (after.map amountJson) else .null),
    ("doplatekDane", if unresolved then .null else toJson (intField (r.paymentAmounts params) "doplatekDane"))]
  let insurance := ["zdravotni", "duchodove", "socialniZamestnance", "zdravotniZamestnance"]
  return (next, ⟨Json.mkObj (info ++ pay ++ insurance.map fun k => (k, toJson (intField amounts k))), costs⟩)

def familyRow (f : Family) (people : Fields) : Fields := Id.run do
  if f.id.isEmpty then return []
  let rows := f.members.filterMap (fun id => people.lookup id)
  let complete := f.timeline.all fun (who, ms) => !f.members.contains who || ms.length == 12
  let sums := personalKeys.map fun k =>
    let values := rows.mapM fun row => moneyField row k
    (k, if complete then toJson (values.map fun vs => amountJson vs.sum) else .null)
  let details := [("clenove", toJson f.members), ("clenstvi", Json.mkObj (f.timeline.map fun (who, ms) =>
    (who, monthNumbers ms))), ("manzele", toJson f.spouses)]
  let reason := if complete then [] else [("duvod", .str "Členství poplatníků trvá jen část roku.")]
  return [(f.id, Json.mkObj (details ++ reason ++ sums))]

end CzTax.Linked
