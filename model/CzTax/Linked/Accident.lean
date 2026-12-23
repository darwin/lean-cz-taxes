import CzLaw.UrazovePojisteni.Zamestnavatel.Model
import CzTax.Linked.People
import CzTax.Remittance

/-! Zakonne pojisteni odpovednosti firmy. Plati ho jen firma, na cistou mzdu ani mesicni odvody nema vliv. -/

namespace CzTax.Linked
open Lean CzLaw.Zdp.Dpfo
open CzLaw.UrazovePojisteni.Zamestnavatel

/-- Kod OKEC s teckami i bez nich. Nuly za oddilem jen doplnuji delku, proto je vynechame. -/
private def activity (path text : String) : Except String Activity := do
  let digits := text.toList.filter (· != '.')
  unless digits.all Char.isDigit && 2 ≤ digits.length && digits.length ≤ 6 && !text.startsWith "." do
    throw s!"{path}.okec: očekávám kód OKEČ v uvozovkách, například \"55\" nebo \"15.81\""
  let detail := (digits.drop 2).reverse.dropWhile (· == '0') |>.reverse
  let kept := digits.take 2 ++ detail
  return ⟨kept.length, kept.foldl (fun n c => 10 * n + (c.toNat - '0'.toNat)) 0⟩

/-- Sazby prilohy s deklaraci, ktera nese jejich citaci. -/
private def rates : List (Rat × Name) :=
  [(officeRate, ``officeRate), (serviceRate, ``serviceRate), (otherRate, ``otherRate), (farmingRate, ``farmingRate),
   (industrialRate, ``industrialRate), (constructionRate, ``constructionRate), (hazardousRate, ``hazardousRate),
   (miningRate, ``miningRate)]

private def chosenRate (a : InputObj) : Except String Rat := do
  match has a "okec", has a "sazbaPromile" with
  | true, false =>
    let code ← requiredText a "okec"
    let some rate := rateOf (← activity a.path code)
      | throw s!"{a.path}.okec: sazby se uvnitř {code} liší, zadejte podrobnější kód"
    return rate
  | false, true =>
    let rate ← preciseAmount a "sazbaPromile" 2
    unless (rates.lookup rate).isSome do
      throw s!"{a.path}.sazbaPromile: vyhláška zná jen 2,8; 4,2; 5,6; 7; 8,4; 9,8; 10,5 a 50,4"
    return rate
  | _, _ => throw s!"{a.path}: zadejte buď okec, nebo sazbaPromile"

/-- Dalsi zamestnanci firmy mimo mzdy v planu, treba na dohodu pod hranici pojisteni nebo na neplacenem volnu. -/
private def others (a : InputObj) : Except String (List (Months × Int)) := do
  (← a.entries "dalsiZamestnanci" ["mesice", "zaklad"]).mapM fun x => do
    let some months ← claimMonths x "mesice" false | throw s!"{x.path}.mesice je povinné"
    if months.isEmpty then throw s!"{x.path}.mesice: uveďte aspoň jeden měsíc"
    return (months, ← requiredAmount x "zaklad")

/-- Pojistne za rok a jeho rozpis. Zaklad neomezuje rocni strop socialniho pojistneho. -/
def accident (year : Nat) (o : InputObj) (rows : List Pay) : Except String (Int × Fields) := do
  unless has o "urazovePojisteni" do return (0, [])
  let a ← o.object "urazovePojisteni" ["okec", "sazbaPromile", "zakladMinulehoCtvrtleti", "novyZamestnavatel", "dalsiZamestnanci"]
  let rate ← chosenRate a
  let more ← others a
  let quarter (q : Nat) : Option Int :=
    let inside (m : Nat) := (m + 2) / 3 == q
    let wages := rows.filter fun r => inside r.insurance.month
    let extra := more.map fun (months, base) => (months.filter fun (m : Fin 12) => inside (m.val + 1), base)
    if wages.isEmpty && extra.all (·.1.isEmpty) then none
    else some ((wages.map (·.insurance.socialBase)).sum + (extra.map fun (months, base) => (months.length : Int) * base).sum)
  let prior ← optionalAmount a "zakladMinulehoCtvrtleti"
  let fresh ← flag a "novyZamestnavatel"
  if fresh && prior.isSome then
    throw s!"{a.path}: nový zaměstnavatel nemá zakladMinulehoCtvrtleti"
  if (quarter 1).isSome && !fresh && prior.isNone then
    throw s!"{a.path}.zakladMinulehoCtvrtleti: doplňte součet základů za říjen až prosinec {year - 1}. Pokud firma tehdy nikoho nezaměstnávala, zadejte novyZamestnavatel = ano"
  let paid := payments rate year prior (quarter 1) (quarter 2) (quarter 3) (quarter 4)
  let total := (paid.map (·.amount)).sum
  let out := paid.map fun p => Json.mkObj [("ctvrtleti", toJson p.quarter), ("zaklad", toJson p.base),
    ("castka", toJson p.amount), ("splatnost", accidentDueJson p.due)]
  return (total, [("urazovePojisteni", Json.mkObj [("sazbaPromile", amountJson rate),
    ("deklaraceSazby", toJson ((rates.lookup rate).map toString)), ("platby", toJson out),
    ("zaklady", toJson ([1, 2, 3, 4].map quarter)), ("zaRok", toJson total)])])

end CzTax.Linked
