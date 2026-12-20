import CzTax.Data
import CzTax.Variants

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
  let root ← inputObj "$" value annualKeys
  let (p, forms) ← annualParams root
  let modes := if ← flag request "obeKorekce" then [forms, !forms] else [forms]
  let mut branches := #[]
  for mode in modes do
    let label := if mode then "formulare" else "zadne"
    for g in choices do
      let info := [("id", toJson g.spec.id), ("revize", toJson g.spec.revision), ("nazev", toJson g.spec.title),
        ("otazka", toJson g.spec.question),
        ("korekce", toJson label)]
      if let .outside why := check p.year g then
        let names ← outsideNames root p.year g
        branches := branches.push (Json.mkObj (info ++ [("mimoRozsah", toJson why), ("varianty", toJson names)]))
      else
        let (_, assessed, input) ← assessAnnual (value.setObjVal! "korekce" (toJson label)) (.compare g)
        let data := (assessmentData p assessed).setObjVal! "vstup" input
        branches := branches.push (Json.mkObj (info ++ [("data", data)]))
  return (Json.mkObj [("rok", toJson p.year), ("vetve", .arr branches), ("quotes", toJson CzLaw.allQuotes)]).compress

end CzTax
