import CzTax.Linked.People
import CzTax.Remittance

/-! Mesicni odvody firmy za vsechny zamestnance v planu a jejich porovnani s uhrazenymi castkami. -/

namespace CzTax.Linked
open Lean CzLaw.Zdp.Dpfo
open CzLaw.Zdp.Mzdy (WageTax monthlyAdvances monthlyWithholding advancePayments)

structure Paid where
  kind : RemittanceKind
  month : Nat
  insurer : Option String
  amount : Int

private def paidAmounts (p : Params) (o : InputObj) : Except String (List Paid) := do
  (← o.entries "uhrazeneOdvody" ["druh", "mesic", "castka", "pojistovna"]).mapM fun x => do
    let name ← requiredText x "druh"
    let some kind := RemittanceKind.all.find? (·.name == name)
      | throw s!"{x.path}.druh: očekávám socialni, zdravotni, zalohy, srazky nebo sporeni"
    unless kind.applies p do throw <| s!"{x.path}.druh: " ++ if kind == .savings then "povinný příspěvek na spoření platí až od roku 2026"
      else "od roku 2027 patří daň podle § 6 odst. 4 do záloh, uveďte ji v druhu zalohy"
    let month ← requiredAmount x "mesic"
    if month < 1 || month > 12 then throw s!"{x.path}.mesic musí být měsíc 1 až 12, za který se mzda zúčtovala"
    let insurer ← if kind == .health then do
        let name ← requiredText x "pojistovna"
        unless insurers.contains name do throw (unknownInsurer x.path)
        pure (some name)
      else do
        if has x "pojistovna" then throw s!"{x.path}.pojistovna patří jen ke zdravotnímu pojistnému"
        pure none
    return ⟨kind, month.toNat, insurer, ← requiredAmount x "castka"⟩

/-- Rozdil je kladny u preplatku. Bez zaznamu o uhrade se platba neporovnava. -/
private def comparison (paid : List Paid) (kind : RemittanceKind) (month : Nat) (insurer : Option String) (due : Int) : Fields :=
  let rows := paid.filter fun x => x.kind == kind && x.month == month && x.insurer == insurer
  if rows.isEmpty then [] else
    let total := (rows.map (·.amount)).sum
    [("uhrazeno", toJson total), ("rozdil", toJson (total - due))]

private def sharesJson (s : CzLaw.SocialniPojistne.Zamestnanec.Shares) : Json :=
  Json.mkObj [("nemocenske", exactNumber s.sickness), ("duchodove", exactNumber s.pension),
    ("politikaZamestnanosti", exactNumber s.employment), ("zaokrouhleni", exactNumber s.rounding)]

/-- Rozpis odvodu po mesicich a druzich. Vystup vznika jen na zadost, naklad firmy nemeni. -/
def remittances (plan : Plan) (params : Params) (o : InputObj) (rows : List Pay) : Except String Fields := do
  unless ← flag o "rozpisOdvodu" do
    if has o "uhrazeneOdvody" then throw s!"{o.path}.uhrazeneOdvody: k porovnání zadejte rozpisOdvodu = ano"
    return []
  let paid ← paidAmounts params o
  let coverage ← (rows.map (·.employee)).eraseDups.mapM fun who => do return (who, ← insurerMonths (← plan.get who))
  let insurer (r : Pay) : Except String String := do
    let months := (coverage.lookup r.employee).getD []
    let some (name, _) := months.find? (·.2.any (·.val + 1 == r.insurance.month))
      | throw s!"{plan.data.path}.{r.employee}.pojistovna: pro rozpis odvodů {o.path} chybí zdravotní pojišťovna v měsíci {r.insurance.month}"
    return name
  let months := (List.range 12).map (· + 1)
  let within (m : Nat) := rows.filter (·.insurance.month == m)
  let taxes (m : Nat) : List WageTax := (within m).map fun r => ⟨r.advance, r.bonus, r.withholding⟩
  let advances := advancePayments 0 (months.map fun m => (monthlyAdvances params (taxes m), ((taxes m).map (·.bonus)).sum))
  let mut out := #[]
  let mut totals : List (RemittanceKind × Int) := []
  for (m, advance) in months.zip advances do
    let staff := within m
    let row (kind : RemittanceKind) (who : Option String) (due : Int) (details : Fields) : Json :=
      Json.mkObj ([("mesic", toJson m), ("druh", .str kind.name), ("castka", toJson due), ("splatnost", kind.dueJson params m)] ++
        (who.map fun w => ("pojistovna", toJson w)).toList ++ details ++ comparison paid kind m who due)
    let settled (kind : RemittanceKind) := paid.any fun x => x.kind == kind && x.month == m
    let social := CzLaw.SocialniPojistne.Zamestnanec.remittance params (staff.map fun r =>
      ⟨r.insurance.bases, r.insurance.employeeSocial + r.insurance.employeeDiscount, r.insurance.employeeDiscount,
       r.insurance.employerDiscountBase⟩)
    if !staff.isEmpty || settled .social then
      let discounts := if social.employerDiscount == 0 && social.employeeDiscount == 0 then [] else
        [("slevaFirmy", toJson social.employerDiscount), ("slevaZamestnancu", toJson social.employeeDiscount)]
      let b := social.bases
      let bases := if b.rescue == 0 && b.hazardous == 0 then [] else
        [("zaklady", Json.mkObj [("bezny", toJson b.ordinary), ("zachranari", toJson b.rescue), ("kategorie4", toJson b.hazardous)])]
      out := out.push <| row .social none social.amount <| [("zaFirmu", toJson social.companyPart),
        ("zeMzdy", toJson social.employeePart), ("slozky", sharesJson (social.shares params))] ++ discounts ++ bases
      totals := (.social, social.amount) :: totals
    let split := CzLaw.ZdravotniPojistne.Zamestnanec.remittances (← staff.mapM fun r => do return (← insurer r, r.insurance.health))
    for name in insurers do
      let part := split.find? (·.insurer == name)
      if part.isNone && !paid.any (fun x => x.month == m && x.insurer == some name) then continue
      let due := (part.map (·.amount)).getD 0
      out := out.push <| row .health (some name) due [("zaFirmu", toJson ((part.map (·.employer)).getD 0)),
        ("zeMzdy", toJson ((part.map (·.employees)).getD 0))]
      totals := (.health, due) :: totals
    if advance.withheld != 0 || advance.bonuses != 0 || settled .advance then
      out := out.push <| row .advance none advance.paid [("srazeno", toJson advance.withheld), ("bonusy", toJson advance.bonuses),
        ("prevedenyBonus", toJson advance.carried), ("zbyvaBonus", toJson advance.left)]
      totals := (.advance, advance.paid) :: totals
    let withheld := monthlyWithholding params (taxes m)
    if withheld != 0 || settled .withholding then
      out := out.push <| row .withholding none withheld []
      totals := (.withholding, withheld) :: totals
    -- Prispevek dostavaji penzijni spolecnosti jednotlivych zamestnancu, neni to platba uradu.
    let funded := staff.filter (·.insurance.savingsDue > 0)
    let savings := (funded.map (·.insurance.savingsDue)).sum
    if savings != 0 || settled .savings then
      out := out.push <| row .savings none savings [("zamestnanci", Json.mkObj (funded.map fun r => (r.employee, toJson r.insurance.savingsDue)))]
      totals := (.savings, savings) :: totals
  let sum (kind : RemittanceKind) := ((totals.filter (·.1 == kind)).map (·.2)).sum
  let all := (totals.map (·.2)).sum
  let sent := if paid.isEmpty then [] else [("uhrazeno", toJson (paid.map (·.amount)).sum)]
  let net := rows.map fun r => r.insurance.cash - r.insurance.employee - r.advance + r.bonus - r.withholding
  let listed (kind : RemittanceKind) := kind.applies params && (kind != .savings || totals.any (·.1 == .savings))
  let year := (RemittanceKind.all.filter listed).map (fun k => (k.name, toJson (sum k))) ++
    [("celkem", toJson all), ("zbyvaBonus", toJson ((advances.getLast?.map (·.left)).getD 0)), ("cisteMzdy", toJson net.sum)] ++ sent
  return [("mzdoveOdvody", Json.mkObj [("platby", .arr out), ("zaRok", Json.mkObj year)])]

end CzTax.Linked
