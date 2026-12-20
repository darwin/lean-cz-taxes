import CzTax.Data
import CzTax.Variants
import CzTax.Linked

/-! Jeden beh ma prave jeden rezim korekci a stale poradi variant. -/

namespace CzTax
open Lean CzLaw.Zdp.Dpfo CzViews.Zdp.Dpfo.Derivatives

def assessAnnual (value : Json) (mode : ViewInput.Mode := .single) :
    Except String (Params × List Assessment × Json) := do
  let (p, vs, input) ← parseWithViews value mode
  let assessed ← vs.zipIdx.mapM fun (v, i) => (v.assess p).mapError fun e => s!"$.varianty[{i}].pojistne: {e}"
  return (p, assessed, input)

/-- I mimo pokryta obdobi vyzadujeme uplne skupiny. Zadnou hypotezu pritom neaplikujeme. -/
private def outsideNames (root : InputObj) (year : Nat) (g : Grouping) : Except String (List String) := do
  let vs ← expandedValues (Json.mkObj [("varianty", root.field "varianty" .null)]) true
  if vs.isEmpty then throw "$.varianty musí obsahovat alespoň jednu variantu"
  vs.zipIdx.mapM fun (v, i) => do
    let obj ← inputObj s!"$.varianty[{i}]" v ("broker" :: annualVariantKeys)
    let _ ← ViewInput.inputs year obj (.compare g)
    if obj.fields.contains "nazev" then label obj "nazev" else pure s!"varianta {i + 1}"

def compareViews (query : Json) : Except String String := do
  let request ← inputObj "$" query ["vstup", "obeKorekce"]
  let value := request.field "vstup" .null
  let both ← flag request "obeKorekce"
  let linked ← if (value.getObjVal? "druh").toOption == some (.str "propojeny") then
      some <$> Linked.prepareRun value [choices.length, if both then 2 else 1]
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
    for g in choices do
      let info := [("id", toJson g.spec.id), ("revize", toJson g.spec.revision), ("nazev", toJson g.spec.title),
        ("otazka", toJson g.spec.question),
        ("korekce", toJson label)]
      if let .outside why := check p.year g then
        let names ← match linked with
          | some plan => pure (plan.variants.map (·.name))
          | none => outsideNames root p.year g
        branches := branches.push (Json.mkObj (info ++ [("mimoRozsah", toJson why), ("varianty", toJson names)]))
      else if let some plan := linked then
        let some id := plan.investor | throw "Chybí investor se skupinami."
        let (data, decision) ← Linked.compute plan mode (some (id, g))
        decisions := decisions ++ decision.toList
        branches := branches.push (Json.mkObj (info ++ [("data", data)]))
      else
        let (_, assessed, input) ← assessAnnual (value.setObjVal! "korekce" (toJson label)) (.compare g)
        let data := (assessmentData p assessed).setObjVal! "vstup" input
        branches := branches.push (Json.mkObj (info ++ [("data", data)]))
    if linked.any (fun plan => plan.survey.any (·.payout.isSome)) then
      summaries := summaries.push (Linked.Decision.summary label decisions choices.length)
  let extra := linked.toList.flatMap fun plan => [("subjekt", toJson plan.investor),
    ("kombinace", toJson plan.counts), ("zavery", .arr summaries)]
  return (Json.mkObj ([("rok", toJson p.year), ("vetve", .arr branches),
    ("quotes", toJson CzLaw.allQuotes)] ++ extra)).compress

end CzTax
