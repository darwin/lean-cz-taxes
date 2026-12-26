import CzTax.Data
import CzTax.Variants
import CzTax.Linked

/-! Jeden beh ma prave jeden rezim korekci a stale poradi variant. -/

namespace CzTax
open Lean CzLaw.Zdp.Dpfo CzViews.Zdp.Dpfo.Derivatives

def assessAnnual (value : Json) (mode : ViewInput.Mode := .single) :
    Except String (Params × List Assessment × Json) := do
  let (p, vs, input) ← parseWithViews value mode
  let assessed ← vs.mapM fun v => (v.assess p).mapError fun e => s!"{v.path}.{e}"
  return (p, assessed, input)

/-- Chyba vypoctu u kazde varianty, u pripustne null. Rocni vypocet skonci u prvni chyby, varianty proto zkousime po jedne. -/
def rejections (value : Json) : Except String String := do
  let field (key : String) := (value.getObjVal? key).toOption.getD .null
  let found ← if field "druh" == .str "propojeny" then Linked.rejections value else do
    let variants ← expandedValues (Json.mkObj [("varianty", field "varianty")])
    pure <| variants.zipIdx.map fun (v, i) => match assessAnnual (value.setObjVal! "varianty" (.arr #[v])) with
      | .ok _ => none
      | .error e => some (e.replace "$.varianty[0]" s!"$.varianty[{i}]")
  return (toJson found).compress

/-- I mimo pokryta obdobi vyzadujeme uplne skupiny. Zadnou hypotezu pritom neaplikujeme. -/
private def outsideNames (root : InputObj) (year : Nat) (g : Grouping) : Except String (List String) := do
  let vs ← expandedValues (Json.mkObj [("varianty", root.field "varianty" .null)]) true
  if vs.isEmpty then throw "$.varianty musí obsahovat alespoň jednu variantu"
  vs.zipIdx.mapM fun (v, i) => do
    let obj ← inputObj s!"$.varianty[{i}]" v ("broker" :: annualVariantKeys)
    let _ ← ViewInput.inputs year obj (.compare g)
    if obj.fields.contains "nazev" then label obj "nazev" else pure s!"varianta {i + 1}"

private def comparisons (value : Json) (linked : Bool) :
    Except String (List (CzViews.ViewSpec × ViewInput.Mode) × Option String) := do
  let variants ← expandedValues (Json.mkObj [("varianty", (value.getObjVal? "varianty").toOption.getD .null)]) true
  let year := (value.getObjValAs? Nat "rok").toOption.getD p2026.year
  let mut rows := []
  let mut openFor := []
  let mut grouping := false
  let mut positions := []
  for (v, i) in variants.zipIdx do
    let fields := if linked then ((v.getObjVal? "udaje" >>= Json.getObj?).toOption.map (·.toList)).getD []
      else [("", v)]
    for (id, person) in fields do
      let .obj data := person | continue
      let path := s!"$.varianty[{i}]" ++ (if linked then ".udaje." ++ id else "")
      if (person.getObjVal? "ostatni" >>= (·.getObjVal? "skupinyDerivatu")).isOk then grouping := true
      let manual ← CreditInput.manual ⟨path, data⟩
      if !manual.isEmpty then
        openFor := id :: openFor
        rows := (manual.map fun item => (id, item.2.facts)) ++ rows
      let .ok (.obj raw) := person.getObjVal? "broker" | continue
      let b : InputObj := ⟨path ++ ".broker", raw⟩
      Broker.requireAnnual year b
      if raw.contains "udalosti" && (Params.ofYear? year).isSome then
        let report ← Broker.prepare year path person (pending := true)
        if !report.missing.isEmpty then openFor := id :: openFor
        rows := (report.rows.map fun row => (id, row.facts)) ++ rows
      unless raw.contains "kontrakty" do continue
      let l ← Broker.ledger year b (← requiredText b "metodaKurzu") {}
      positions := l.positions ++ positions
      if !l.skipped.isEmpty then
        let reasons := l.skipped.map (Broker.omissionError b)
        throw s!"{String.intercalate "\n" reasons} Dílčí přehled zobrazí příkaz kontrakty."
  if !openFor.isEmpty && (grouping || !positions.isEmpty) then
    throw "$.varianty: pro porovnání derivátů potvrďte celé Kč u zápočtu. Různé otázky nelze porovnávat současně."
  if !positions.isEmpty then
    return ((CzViews.Zdp.Dpfo.Contracts.available positions).map (fun c => (c.spec, .contract c)), none)
  if grouping || rows.isEmpty then return (choices.map (fun g => (g.spec, .compare g)), none)
  let [who] := (if openFor.isEmpty then rows.map Prod.fst else openFor).eraseDups
    | throw "$.varianty: výklady v plánu podporují jednoho investora"
  let facts := (rows.filter (·.1 == who)).map Prod.snd
  let choices := CzViews.Zdp.Dpfo.ForeignCredit.branches facts
  return (choices.map (fun b => (b.policy.spec, .credit b)), some who)

def compareViews (query : Json) : Except String Json := do
  let request ← inputObj "$" query ["vstup", "obeKorekce"]
  let value := request.field "vstup" .null
  let both ← flag request "obeKorekce"
  let isLinked := (value.getObjVal? "druh").toOption == some (.str "propojeny")
  let (branchesToRun, creditInvestor) ← comparisons value isLinked
  let linked ← if isLinked then
      some <$> Linked.prepareRun value [branchesToRun.length, if both then 2 else 1] creditInvestor
    else pure none
  let root ← match linked with
    | some plan => pure plan.root
    | none => inputObj "$" value annualKeys
  let (p, forms) ← annualParams root
  let modes := if both then [forms, !forms] else [forms]
  let mut summaries := #[]
  let mut branches := #[]
  for mode in modes do
    let label := if mode then "formulare" else "zadne"
    let mut decisions := []
    for (spec, choice) in branchesToRun do
      let info := [("id", toJson spec.id), ("revize", toJson spec.revision), ("nazev", toJson spec.title),
        ("otazka", toJson spec.question),
        ("korekce", toJson label)]
      if !spec.years.contains p.year then
        if choice.credit?.isSome then throw s!"Zápočet pro rok {p.year} zatím nepodporujeme."
        let .compare g := choice | throw s!"Kontrakty pro rok {p.year} zatím nepodporujeme."
        let .outside why := check p.year g | throw "Nepodporovaný rok."
        let names ← match linked with
          | some plan => pure (plan.variants.map (·.name))
          | none => outsideNames root p.year g
        branches := branches.push (Json.mkObj (info ++ [("mimoRozsah", toJson why), ("varianty", toJson names)]))
      else if let some plan := linked then
        let some id := plan.investor | throw "Chybí investor se skupinami."
        let (data, decision) ← Linked.compute plan mode (some (id, choice))
        decisions := decisions ++ decision.toList
        branches := branches.push (Json.mkObj (info ++ [("data", data)]))
      else
        let (_, assessed, input) ← assessAnnual (value.setObjVal! "korekce" (toJson label)) choice
        let data := (assessmentData p assessed).setObjVal! "vstup" input
        branches := branches.push (Json.mkObj (info ++ [("data", data)]))
    if linked.any (fun plan => plan.survey.any (·.payout.isSome)) then
      summaries := summaries.push (Linked.Decision.summary label decisions branchesToRun.length)
  let extra := linked.toList.flatMap fun plan => [("subjekt", toJson plan.investor),
    ("kombinace", toJson plan.counts), ("zavery", .arr summaries)]
  return Json.mkObj ([("rok", toJson p.year), ("vetve", .arr branches)] ++ extra)

end CzTax
