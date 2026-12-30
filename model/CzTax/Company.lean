import CzTax.Input

namespace CzTax.Company

open Lean (Json toJson)
open Std.Time CzLaw.Zdp.Dppo CzLaw.Zdp.Odpisy CzLaw.DanovyRad.Deadlines

def term (a : InputObj) : Except String Term := do
  let t : Term := ⟨← requiredDate a "od", ← requiredDate a "do"⟩
  if t.start.day.val != 1 || (t.finish.addDays 1).day.val != 1 || t.months < 1 || t.months > 12 then
    throw s!"{a.path}: očekávám souvislé období jednoho až dvanácti celých měsíců"
  return t

def periodJson (t : Term) : Json := Json.mkObj [
  ("od", toJson (toString t.start)), ("do", toJson (toString t.finish)), ("mesicu", toJson t.months),
  ("druh", toJson (match termKind t with | .calendar => "kalendarni" | .fiscal => "hospodarsky" | .transition => "zkracene"))]

def inTerm (t : Term) (d : PlainDate) : Bool :=
  t.start.toEpochDay.val ≤ d.toEpochDay.val && d.toEpochDay.val ≤ t.finish.toEpochDay.val

def assetKeys := ["id", "druh", "zarazeno", "skupina", "zatrideni", "metoda", "cena", "vedlejsi",
  "nadRok", "zhodnoceni", "odepsano", "let", "zvysenaCena", "prerusit", "uznano", "vyrazeni",
  "ucetniOdpis", "ucetniZustatek", "prvniOdpisovatel", "bezemisni", "cenaVozidla"]

def asset (t : Term) (a : InputObj) : Except String (Entry × Json) := do
  let id ← requiredText a "id"
  let date ← requiredDate a "zarazeno"
  let opening := date.toEpochDay.val < t.start.toEpochDay.val
  let sold ← optionalDate a "vyrazeni"
  if date.toEpochDay.val > t.finish.toEpochDay.val ||
      sold.any (fun d => !inTerm t d || d.toEpochDay.val < date.toEpochDay.val) then
    throw s!"{a.path}: nesouhlasí datum zařazení nebo vyřazení"
  let kind ← requiredText a "druh"
  unless ["vec", "stavba", "m1"].contains kind do throw s!"{a.path}.druh: čekám vec, stavba nebo m1"
  let vehicle := kind == "m1"
  let firstLimited := dayOf 2024 t.start.month 1
  let limitedVehicle := vehicle && date.toEpochDay.val ≥ firstLimited.toEpochDay.val
  let code ← requiredText a "zatrideni"
  let n := (← requiredAmount a "skupina").toNat
  let some schedule := schedules[n - 1]? | throw s!"{a.path}.skupina musí být 1 až 6"
  if n == 0 || (vehicle && n != 2) then throw s!"{a.path}.skupina neodpovídá druhu"
  let method ← match ← requiredText a "metoda" with
    | "rovnomerna" => pure Method.linear
    | "zrychlena" => pure .accelerated
    | "mimoradna" => pure (if date.year.toInt < 2024 && n == 1 then .extraordinaryFirst else .extraordinary)
    | _ => throw s!"{a.path}.metoda: neznámý způsob odpisování"
  let improvement ← num a "zhodnoceni"
  let suspended ← flag a "prerusit"
  let improved ← flag a "zvysenaCena"
  let prev ← if opening then requiredAmount a "odepsano" else num a "odepsano"
  let years ← if opening then requiredAmount a "let" else num a "let"
  let prior : Rat ← match a.fields.get? "uznano" with
    | some (.obj _) => do
      let f ← a.object "uznano" ["citatel", "jmenovatel"]
      let d ← requiredAmount f "jmenovatel"
      if d == 0 then throw s!"{f.path}: nulový jmenovatel"
      pure ((← requiredAmount f "citatel" : Int) / (d : Rat))
    | _ => do
      if opening && limitedVehicle && (a.fields.get? "uznano").isNone then throw s!"{a.path}.uznano je povinné"
      pure (((← optionalAmount a "uznano").getD prev : Int) : Rat)
  let price ← requiredAmount a "cena"
  let costs ← num a "vedlejsi"
  if (!opening && (prev != 0 || years != 0 || improved)) || prev > price + costs || prior > prev ||
      (limitedVehicle && (prior > vehicleLimit || suspended)) then
    throw s!"{a.path}: neplatný počáteční stav odpisů nebo nepodporované přerušení M1"
  if [Method.extraordinaryFirst, .extraordinary].contains method then
    if !(← requiredFlag a "prvniOdpisovatel") || kind == "stavba" || suspended || improvement > 0 || improved then
      throw s!"{a.path}: mimořádný odpis vyžaduje prvního odpisovatele bez přerušení, zhodnocení patří zvlášť"
    if date.year.toInt < 2024 then
      if date.year.toInt < 2020 || n > 2 then
        throw s!"{a.path}: v letech 2020 až 2023 lze mimořádně odepsat jen skupinu 1 nebo 2"
    else if !(← requiredFlag a "bezemisni") then
      throw s!"{a.path}: od roku 2024 vyžaduje mimořádný odpis bezemisní vozidlo"
  let improvedVehicle ← optionalAmount a "cenaVozidla"
  if improvedVehicle.any (· == 0) || (improvedVehicle.isSome &&
      (!limitedVehicle || improvement > 0 || improved || [Method.extraordinaryFirst, .extraordinary].contains method)) then
    throw s!"{a.path}.cenaVozidla: samostatná karta jediného zhodnocení M1 s limitem a běžnými odpisy vyžaduje kladnou cenu"
  let last := sold.getD t.finish
  let c : Card := {
    schedule, method, building := kind == "stavba", longLife := ← requiredFlag a "nadRok", limitedVehicle,
    improvedVehicle,
    price, costs, improvement, depreciated := prev, years := years.toNat, improved, suspended,
    allowedBefore := prior, sale := sold.isSome, opening, short := t.months < 12,
    monthsBefore := (monthIndex t.start - monthIndex date - 1).toNat
    months := (monthIndex last - max (monthIndex t.start - 1) (monthIndex date)).toNat }
  -- MODEL: [asset.improved-small] odpis z ceny po § 29 odst. 1 pism. f) snizeny o drivejsi ucetni odpisy nepocitame.
  if !eligible c && eligible { c with price := c.price + improvement } then
    throw s!"{a.path}.zhodnoceni: věc do 80 000 Kč se zhodnocením začne odpisovat (§ 29 odst. 1 písm. f)), to model nepočítá"
  let r := charge c
  let book ← requiredAmount a "ucetniOdpis"
  let bookRest ← num a "ucetniZustatek"
  if sold.isNone && bookRest != 0 then throw s!"{a.path}.ucetniZustatek vyžaduje vyřazení"
  let expense := if eligible c then r.allowed + r.deductibleResidual else (book + bookRest : Int) |> Int.cast
  let e : Entry := { id, reason := .depreciation, amount := (book + bookRest : Int), origin := t.finish, deductible := expense }
  let whole := if sold.isSome && 0 < r.deductibleResidual then supposed "vyrazeni" ("Zůstatkovou cenu uznáváme celou. " ++
      (if c.building then "Po stavbě odstraněné kvůli nové výstavbě nebo technickému zhodnocení ji uplatnit nelze (§ 24 odst. 2 písm. b)). "
        else "") ++ "Při škodě ji omezují náhrady (§ 24 odst. 2 písm. c)).")
    else []
  return (e, Json.mkObj ([
    ("id", toJson id), ("zatrideni", toJson code), ("zpusobile", toJson (eligible c)), ("doba", toJson schedule.years),
    ("vstupniCena", toJson r.price), ("odpis", toJson r.amount), ("uznanyOdpis", exactNumber r.allowed),
    ("zustatek", toJson r.residual), ("uznanyZustatek", toJson r.deductibleResidual),
    ("dalsi", if sold.isSome then .null else
      let next := following c
      Json.mkObj [
        ("cena", toJson next.price), ("odepsano", toJson next.depreciated), ("let", toJson next.years),
        ("uznano", exactNumber next.allowedBefore), ("zvysenaCena", toJson next.improved)])] ++ whole))

def entry (t : Term) (a : InputObj) : Except String Entry := do
  let id ← requiredText a "id"
  let reason ← match ← requiredText a "duvod" with
    | "vynos" => pure Reason.taxable
    | "mimoPredmet" => pure .outside
    | "osvobozeno" => pure .exempt
    | "samostatnyZaklad" => pure .separate
    | "srazka" => pure .finalTax
    | "naklad" => pure .allowable
    | "souvisejici" => pure .related
    | "reprezentace" => pure .hospitality
    | "pokuta" => pure .fine
    | "smluvniPokuta" => pure .penalty
    | "pojistneFirmy" => pure .insurance
    | "pojistneSrazene" => pure .withheld
    | _ => throw s!"{a.path}.duvod: neznámá úprava"
  let linked ← if reason == .related then some <$> requiredText a "vynos" else pure none
  let origin := (← optionalDate a "puvodniKonec").getD t.finish
  let paid ← optionalDate a "zaplaceno"
  let temporary := [Reason.insurance, .withheld, .penalty].contains reason
  if (!temporary && (paid.isSome || origin != t.finish)) ||
      (origin != t.finish && origin.toEpochDay.val ≥ t.start.toEpochDay.val) || (origin.addDays 1).day.val != 1 then
    throw s!"{a.path}: kontrolujte období dočasné úpravy"
  if temporary && (a.fields.get? "zaplaceno").isNone && !(← flag a "neuhrazeno") then
    throw s!"{a.path}: chybí datum platby nebo potvrzení neuhrazeno"
  if (← flag a "neuhrazeno") && (paid.isSome || !temporary) then throw s!"{a.path}: rozporné neuhrazeno"
  return { id, reason, amount := (← requiredAmount a "castka" : Int), origin, paid, linked }

def changed (a : InputObj) : Except String Bool := do
  let x ← a.object "zmena" ["kapital", "hlasy", "ovladnuti", "stejnaCinnost"]
  let capital ← percentage x "kapital"
  let votes ← percentage x "hlasy"
  let same ← if (x.fields.get? "stejnaCinnost").isSome then some <$> percentage x "stejnaCinnost" else pure none
  return continuity ⟨capital, votes, ← flag x "ovladnuti", same⟩

def lossKeys := ["od", "do", "poradi", "pozadovano", "zmena"]

private def origin (t : Term) (x : InputObj) : Except String (Term × Nat) := do
  let previous ← term x
  let n := (← requiredAmount x "poradi").toNat
  if n == 0 || previous.finish.toEpochDay.val ≥ t.start.toEpochDay.val then
    throw s!"{x.path}: požaduji dřívější období a pořadí od jedné"
  let gap := monthIndex t.start - monthIndex previous.finish - 1
  if gap < 12 * ((n : Int) - 1) || gap >= 12 * (n : Int) then
    throw s!"{x.path}.poradi: nesouhlasí s počtem celých let mezi obdobími"
  return (previous, n)

def policyKeys := ["polozky", "majetek", "ztraty", "kRozdeleni", "vyplatitNejvyse"]

structure Detail where
  policy : Policy
  entries : List Json
  assets : List Json

def policy (t : Term) (a : InputObj) : Except String Detail := do
  let items ← a.entries "polozky" ["id", "duvod", "castka", "vynos", "puvodniKonec", "zaplaceno", "neuhrazeno"]
  let es : List Entry ← items.mapM (entry t)
  let assets ← (← a.entries "majetek" assetKeys).mapM (asset t)
  let entries := es ++ assets.map Prod.fst
  uniqueIds a.path (entries.map (·.id))
  for e in es do
    if let some id := e.linked then
      unless es.any (fun x => x.id == id && [Reason.outside, .exempt, .separate, .finalTax].contains x.reason) do
        throw s!"{a.path}: k nákladu {e.id} chybí nezahrnutý výnos {id}"
  let losses ← (← a.entries "ztraty" (lossKeys ++ ["stanovena", "pouzito", "vzdani"])).mapM fun x => do
    let (period, distance) ← origin t x
    let assessed ← requiredAmount x "stanovena"
    let spent ← num x "pouzito"
    if spent > assessed then throw s!"{x.path}: použitá ztráta převyšuje stanovenou"
    return (⟨period, distance, assessed, spent, ← requiredAmount x "pozadovano", ← flag x "vzdani", ← changed x⟩ : Loss)
  uniqueIds a.path (losses.map fun l => toString l.term.finish)
  uniqueIds a.path (losses.map fun l => toString l.distance)
  let separate := ((es.filter (fun (e : Entry) => e.reason == Reason.separate)).map Entry.amount).sum.floor
  let options : Policy := {
    adjustment := adjustments t entries, separate, losses, distributable := ← optionalAmount a "kRozdeleni",
    payment := ← optionalAmount a "vyplatitNejvyse" }
  let rows := (entries.zipIdx).map fun (e, i) => Json.mkObj [
    ("id", toJson e.id), ("duvod", (items[i]?.map (·.field "duvod" .null)).getD (.str "odpisy")),
    ("vynos", toJson e.linked), ("puvodniKonec", toJson (toString e.origin)), ("obdobi", periodJson t),
    ("castka", exactNumber e.amount), ("uprava", exactNumber (adjustment t e))]
  return ⟨options, rows, assets.map Prod.snd⟩

def calendarTerm (year : Nat) : Term := ⟨dayOf year 1 1, dayOf year 12 31⟩

private def filingMode (a : InputObj) (key : String) (fallback : Filing) : Except String Filing :=
  match a.fields.get? key with
  | none => pure fallback
  | some (.str "radne") => pure .ordinary
  | some (.str "elektronicky") => pure .electronic
  | some (.str "poradce") => pure .advisor
  | some (.str "audit") => pure .audit
  | _ => throw s!"{a.path}.{key}: čekám radne, elektronicky, poradce nebo audit"

def settlement (t : Term) (a : InputObj) (r : Assessment) : Except String Json := do
  let mode ← filingMode a "podani" .ordinary
  let submitted ← optionalDate a "podano"
  if submitted.any (·.toEpochDay.val ≤ t.finish.toEpochDay.val) then throw s!"{a.path}.podano musí být po konci období"
  let deadline := filing t mode submitted
  let nextStart := t.finish.addDays 1
  let following : Term := ⟨nextStart, (nextStart.addMonthsClip 12).addDays (-1)⟩
  let next := filing following (← filingMode a "dalsiPodani" mode) none
  let changedOn := if submitted.any (·.toEpochDay.val > deadline.last.toEpochDay.val) then
    submitted.getD deadline.last else deadline.last
  let old ← num a "predchoziDan"
  let months := ((← optionalAmount a "mesicuPrijmu").getD t.months).toNat
  if months < 1 || months > t.months then
    throw s!"{a.path}.mesicuPrijmu: očekávám 1 až {t.months} měsíců, kterých se daň týkala"
  let known := knownTax r.ordinary months
  let dues := installments t changedOn next.last old known
  let paid ← (← a.entries "zalohy" ["splatnost", "zaplaceno", "castka"]).mapM fun x => do
    return (⟨← requiredDate x "splatnost", ← requiredDate x "zaplaceno", ← requiredAmount x "castka"⟩ : Payment)
  let valid := credited t deadline.last paid
  let withheld ← num a "zapoctenaSrazka"
  let balance := r.tax - withheld - valid
  return Json.mkObj [
    ("podat", toJson true), ("lhuta", deadlineJson deadline ``filing "§ 38m a § 38ma ZDP, § 136 a § 135 odst. 3 DŘ"),
    ("zaplaceneZalohy", toJson (paid.map (·.amount)).sum), ("zapocteneZalohy", toJson valid),
    ("zapoctenaSrazka", toJson withheld), ("saldo", toJson balance),
    ("doplatek", toJson (CzLaw.pos balance)), ("preplatek", toJson (CzLaw.pos (-balance))),
    ("posledniZnamaDan", exactNumber known), ("ucinnaOd", toJson (toString (changedOn.addDays 1))),
    ("zalohy", toJson (dues.map fun (d, amount, current) =>
      deadlineJson d ``installments "§ 38a ZDP" [("castka", toJson amount), ("nova", toJson current)]))]

def lossesJson (t : Term) (a : InputObj) (options : Policy) (r : Assessment) : Except String Json := do
  let used := forward (max r.adjusted 0) options.losses
  let assessed ← optionalAmount a "stanovenaZtrata"
  if assessed.any (· > r.loss.ceil) then throw s!"{a.path}.stanovenaZtrata přesahuje vzniklou ztrátu"
  let waived ← flag a "vzdani"
  let previous ← (← a.entries "zpet" (lossKeys ++ ["zaklad"])).mapM fun x => do
    let (period, distance) ← origin t x
    if period.start.year.toInt < 2020 || period.months != 12 then
      throw s!"{x.path}: zpětný přepočet vyžaduje celý rok od roku 2020"
    return (⟨period, distance, ← requiredAmount x "zaklad", ← requiredAmount x "pozadovano", ← changed x⟩ : Previous)
  uniqueIds a.path (previous.map fun x => toString x.term.finish)
  uniqueIds a.path (previous.map fun x => toString x.distance)
  let together ← flag a "soucasne"
  if together && previous.isEmpty then throw s!"{a.path}.soucasne vyžaduje zpětné uplatnění"
  if !previous.isEmpty && assessed.isNone && !together then
    throw s!"{a.path}.zpet vyžaduje stanovenou ztrátu nebo souběžné podání"
  let amounts := backward (min backwardLimit (assessed.getD 0)) previous
  let backwardRows ← (previous.zip amounts).mapM fun (x, amount) => do
    let some params := CzLaw.Zdp.Dpfo.Params.ofYear? x.term.start.year.toInt.toNat
      | throw s!"{a.path}.zpet: nepodporované období pro přepočet daně"
    let reduction := corporateTax x.capacity params.period - corporateTax (x.capacity - amount) params.period
    return Json.mkObj [
      ("obdobi", periodJson x.term), ("pozadovano", toJson x.request), ("uplatneno", toJson amount),
      ("stejnaCinnostSplnena", toJson x.allowed), ("snizeniDane", toJson reduction)]
  let remainder := assessed.map fun x => if waived then 0 else x - amounts.sum
  return Json.mkObj [
    ("vznikla", exactNumber r.loss), ("stanovena", toJson assessed), ("vzdani", toJson waived),
    ("cekaNaStanoveni", toJson (together && assessed.isNone)), ("zpetCelkem", toJson amounts.sum), ("dostupna", toJson remainder),
    ("zpet", toJson backwardRows),
    ("drivejsi", toJson ((options.losses.zip used).map fun (l, use) => Json.mkObj [
      ("obdobi", periodJson l.term), ("stanovena", toJson l.assessed), ("jizPouzito", toJson l.spent),
      ("vzdani", toJson l.waived), ("stejnaCinnostSplnena", toJson l.allowed),
      ("uplatneno", exactNumber use.used), ("dalsi", exactNumber use.nextYear)]))]

def command (data : Json) : Except String String := do
  let a ← inputObj "$" data (["druh", "rezident", "od", "do", "vysledek", "podani", "podano", "dalsiPodani",
    "predchoziDan", "mesicuPrijmu", "zalohy", "zapoctenaSrazka", "stanovenaZtrata", "vzdani", "soucasne", "zpet"] ++ policyKeys)
  unless (← requiredText a "druh") == "sro" && (← requiredFlag a "rezident") do
    throw "Výpočet DPPO je určen pro běžnou českou rezidentní s.r.o."
  let t ← term a
  let some params := CzLaw.Zdp.Dpfo.Params.ofYear? t.start.year.toInt.toNat | throw "nepodporované období DPPO"
  let profit ← signedAmount a "vysledek"
  let detail ← policy t a
  let r := assess profit detail.policy params.period
  let ⟨after, available, payout, retained⟩ := distribution (profit - r.tax) detail.policy false
  return (Json.mkObj [
    ("obdobi", periodJson t), ("vysledek", toJson profit), ("polozky", toJson detail.entries),
    ("majetek", toJson detail.assets), ("upravy", exactNumber detail.policy.adjustment),
    ("poUpravach", exactNumber r.adjusted), ("odecetZtrat", exactNumber r.deduction),
    ("zaklad", exactNumber r.base), ("zaokrouhleno", toJson r.rounded),
    ("danObecna", toJson r.ordinary), ("danSamostatna", toJson r.separate), ("dan", toJson r.tax),
    ("ztraty", ← lossesJson t a detail.policy r), ("vyuctovani", ← settlement t a r),
    ("poDani", toJson after), ("kRozdeleni", toJson available), ("vyplaceno", toJson payout),
    ("ponechano", toJson retained), ("srazka", toJson (dividendWithholding payout))]).compress

end CzTax.Company
