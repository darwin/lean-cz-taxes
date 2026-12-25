import CzTax.Data

/-! Podklady pro obe priznani. Nazvy a poradi poli XML jsou az v tools/epo_fields.py.
Castky bereme primo z rocniho vymereni, vcetne korekci a neznamych plateb. -/

namespace CzTax

open Lean CzLaw.Zdp.Dpfo CzFixes.Formulare.Zdp.Dpfo

private def claimCount (months : ClaimMonths) : Nat := (months.getD (List.finRange 12)).length

private def businessDetails (s : SelfEmployed) : List Json :=
  (businessLines s).filterMap fun (path, line) =>
    if line.income == 0 then none else
    let percent := if line.craft != 0 then flatCraftPct else if line.trade != 0 then flatTradePct
      else if line.bizRent != 0 then flatBizRentPct else flatOtherPct
    some <| Json.mkObj [("pole", toJson path), ("prijmy", exactNumber line.income),
      ("procento", toJson percent), ("vydaje", toJson (nearest line.flatExpenses))]

private def paymentDetails (a : Assessment) (p : Params) : Json := Id.run do
  let v := a.variant
  let flat := v.flat.bind (·.paid)
  let payments := a.payments.orElse fun _ => flat.map fun f =>
    { withheld := f.withheldTax, refunded := f.refundedTax, other := f.otherTax, bonuses := f.paidBonuses }
  let included := if v.includeWithholding then (v.separatePay p false).tax else 0
  return Json.mkObj [
    ("zalohy", toJson (payments.map fun b => b.withheld - b.refunded)),
    ("ostatni", toJson (payments.map (·.other))), ("pausal", toJson (flat.map (·.flatTax))),
    ("srazka", toJson included), ("bonusy", toJson (payments.map (·.bonuses))),
    ("doplatek", toJson a.taxBalance)]

def Assessment.epo (a : Assessment) (p : Params) : Json := Id.run do
  let some r := a.tax | return Json.null
  let v := a.variant
  let t := { v.taxpayer with employment := v.annualEmployment p }
  let x := t.personal
  let s := t.selfEmployed
  let d := t.deductions
  let afterLoss := baseAfterLoss t p
  let general := beforeCredit p t - (a.credit.map (·.1)).getD 0
  let separate := (separateTax v.separateIncome : Rat) - (a.credit.map (·.2.1)).getD 0
  let child := fun (c : Child) => Json.mkObj [("poradi", toJson c.order.val),
    ("ztpp", toJson c.ztpp), ("mesicu", toJson (claimCount c.months))]
  let historical := if p.period.year ≤ 2023 then [
    ("penze", toJson (min d.pensionSaving individualSavingsCap)),
    ("zivotniPojisteni", toJson (min d.lifeInsurance individualSavingsCap)),
    ("mesiceStudia", toJson (claimCount x.studentMonths)), ("student", toJson (studentCredit p x)),
    ("skolkovne", toJson (preschoolCredit p x))] else []
  let early := if p.superGross then [("povinnePojistne", toJson t.employerPremium),
    ("solidarniZvyseni", exactNumber (solidarity p t))] else []
  return Json.mkObj (early ++ historical ++ v.view.toList.map (fun s => ("hypoteza", toJson s.spec.id)) ++ [
    ("zamestnani", toJson t.employment), ("podnikani", exactNumber r.partial7),
    ("kapital", toJson r.partial8), ("najem", exactNumber r.partial9), ("ostatni", exactNumber r.partial10),
    ("soucet", exactNumber (r.partial7 + r.partial8 + r.partial9 + r.partial10)),
    ("prijmy7", exactNumber s.income), ("vydaje7", exactNumber s.expenses),
    ("cinnosti", toJson (businessDetails s)), ("pausal7", toJson (s.mode == .flat)),
    ("prijmy9", toJson t.rent.income), ("vydaje9", exactNumber t.rent.expenses),
    ("pausal9", toJson (t.rent.mode == .flat)),
    ("zaklad", exactNumber r.taxBase), ("ztrata", exactNumber r.unusedLoss),
    ("odecetZtraty", exactNumber (r.taxBase - afterLoss)), ("poZtrate", exactNumber afterLoss),
    ("dary", exactNumber (giftDeduction r.taxBase d.gifts p)), ("uroky", toJson d.interest),
    ("mesiceUroku", toJson (d.householdMonths.getD (if d.legacyInterest > 0 then d.legacyMonths else d.mortgageMonths))),
    ("sporeni", toJson (min d.retirement retirementCap)),
    ("odpocty", exactNumber r.deductions), ("snizeny", exactNumber (afterLoss - r.deductions)),
    ("zaokrouhleny", toJson r.reducedBase), ("dan16", Json.num ⟨tax16Halere p r.reducedBase, 2⟩),
    ("dan", toJson general.ceil), ("poplatnik", toJson (taxpayerCredit p)),
    ("manzel", toJson (spouseCredit x)), ("mesiceManzela", toJson (claimCount x.spouseMonths)),
    ("manzelZtpp", toJson x.spouseZtpp),
    ("invalidita12", toJson (if x.invalidity == .firstOrSecond then invalidityCredit x else 0)),
    ("invalidita3", toJson (if x.invalidity == .third then invalidityCredit x else 0)),
    ("mesiceInvalidity", toJson (claimCount x.invalidityMonths)),
    ("ztpp", toJson (ztppCredit x)), ("mesiceZtpp", toJson (claimCount x.ztppMonths)),
    ("slevy", toJson r.credits35ba), ("poSlevach", toJson r.taxAfterCredits),
    ("deti", toJson (x.children.map child)), ("zvyhodneni", toJson r.childBenefit),
    ("slevaDeti", toJson r.childCredit), ("poDetech", toJson (r.taxAfterCredits - r.childCredit)),
    ("samostatna", toJson separate.ceil), ("celkem", toJson r.taxComputed),
    ("bonus", toJson r.annualBonus), ("predepsana", toJson r.taxDue), ("platby", paymentDetails a p)])

end CzTax
