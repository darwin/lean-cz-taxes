import CzTax.Profile

/-! Sestaveni rocniho vypoctu, plateb a rozdilu mezi variantami. -/

namespace CzTax

open Lean CzLaw.Zdp.Dpfo CzFixes.Formulare.Zdp.Dpfo
open CzLaw.SocialniPojistne.Osvc (ActivityYear)
open CzLaw (ZdravotniPojistne.Osvc.Result ZdravotniPojistne.Osvc.compute SocialniPojistne.Osvc.Result
  Zdp.PausalniRezim.Result Zdp.PausalniRezim.compute)

structure Assessment where
  variant : Variant
  tax : Option Result := none
  taxBalance : Option Int := none
  /-- Srazka nebo samostatna zaloha nezahrnuta do rocni dane. -/
  agreementTax : Option Int := none
  wageTax : Option Int := none
  health : Option (Nat × ZdravotniPojistne.Osvc.Result) := none
  pension : Option (ActivityYear × SocialniPojistne.Osvc.Result) := none
  flat : Option Zdp.PausalniRezim.Result := none
  balances : Option CzLaw.Zdp.PausalniRezim.Balances := none
  /-- § 38a: posledni znama danova povinnost a zalohy na dalsi zalohove obdobi. -/
  advances : Option (Int × List Advance) := none
  /-- § 38f: zapocet v obecnem zakladu, v samostatnem zakladu a nezapoctena dan. -/
  credit : Option (Rat × Rat × Rat) := none

def Assessment.outsideTax (r : Assessment) : Int := r.agreementTax.getD 0 + r.wageTax.getD 0

def Variant.slip (v : Variant) (p : Params) (i : WageInsurance) : Payslip :=
  let w := v.wages.find? fun w => w.month == i.month && w.payer == i.payer
  let g := v.agreements.find? fun g => g.month == i.month && some g.payer == i.payer
  match w, g with
  | some a, some b => if a.separate p then b.slip p else a.slip p [b]
  | some a, none => a.slip p []
  | none, some b => b.slip p
  | _, _ => ⟨0, 0, 0⟩

def Variant.netPay (v : Variant) (p : Params) (i : WageInsurance) : Int :=
  let s := v.slip p i
  let wage := v.wages.find? fun w => w.month == i.month && w.payer == i.payer
  let dpp := v.agreements.find? fun g => g.month == i.month && some g.payer == i.payer
  i.cash - i.employee - s.advance + s.bonus - (wage.map (·.withheld p)).getD 0 - (dpp.map (·.withheld p)).getD 0

def Variant.payrollJson (v : Variant) (p : Params) : Json := Id.run do
  let all := v.insurance.flatMap (·.lines)
  let detail (e : CzLaw.Zdp.Mzdy.Earnings) :=
    let social := CzLaw.Zdp.Mzdy.social p all e
    let health := CzLaw.Zdp.Mzdy.health p all e
    Json.mkObj [("vztah", toJson e.contract), ("socialni", toJson social), ("zdravotni", toJson health),
      ("malyRozsah", toJson (CzLaw.Zdp.Mzdy.small p e.toJob)), ("dny", toJson e.days),
      ("slozky", toJson (e.parts.map fun a => Json.mkObj [
        ("hodnota", toJson a.value), ("osvobozeno", exactNumber a.free), ("zdanitelne", exactNumber a.taxable),
        ("socialniZaklad", exactNumber (if social then a.base else 0)),
        ("zdravotniZaklad", exactNumber (if health then a.base else 0)), ("penezni", toJson a.cash)]))]
  let pays := v.insurance.map fun i =>
    let s := v.slip p i
    Json.mkObj [("mesic", toJson i.month), ("platce", toJson i.payer), ("vztahy", toJson (i.lines.map detail)),
      ("zdanitelne", toJson (i.wage + i.agreement)), ("penezni", toJson i.cash), ("slevy", toJson i.claim),
      ("zaloha", toJson s.advance), ("bonus", toJson s.bonus),
      ("srazka", toJson (i.cash - i.employee - s.advance + s.bonus - v.netPay p i)),
      ("socialniZaklad", toJson i.socialCharged), ("socialniPredStropem", toJson i.socialBase),
      ("socialniZamestnance", toJson i.employeeSocial), ("socialniZamestnavatele", toJson i.companySocial),
      ("zdravotniZaklad", toJson i.healthBase), ("spolecneMinimum", exactNumber i.minimumBase),
      ("doplatek", toJson i.health.topUp), ("zdravotniZamestnance", toJson i.health.employee),
      ("zdravotniZamestnavatele", toJson i.health.employer), ("ciste", toJson (v.netPay p i)), ("naklad", toJson i.cost)]
  return Json.mkObj [("osoba", toJson v.employment.person), ("vyplaty", toJson pays),
    ("socialniZaklady", toJson v.employment.base), ("pouziteProOsvc", toJson v.premiums.employeeBase),
    ("zbyvaProOsvc", toJson (CzLaw.pos (CzLaw.SocialniPojistne.Osvc.maximumBase p - v.premiums.employeeBase))),
    ("preplatek", toJson (CzLaw.Zdp.Mzdy.overpayment p v.insurance)), ("vraceno", toJson v.employment.refunded)]

def filingLabel (p : Params) (a : Assessment) : String := Id.run do
  let v := a.variant
  let agreements := v.agreements.filter fun g => !(g.finalWithholding p) && 0 < g.earnings.sum
  let wages := v.wages.filter (fun w => 0 < w.gross && !w.separate p)
  let payers := wages.map (fun w => (w.month, w.payer)) ++ agreements.map (fun g => (g.month, some g.payer))
  let overlap := payers.any fun (m, p) => payers.any fun (n, q) => m == n && p != q
  let complete := v.taxpayer.employment = 0 || !wages.isEmpty
  let knownUnsigned := agreements.any (!·.signed) || wages.any (!·.signed)
  let signed := if knownUnsigned && v.signed != some true then some false else v.signed.orElse fun _ =>
    if complete then some true else none
  let employers := v.concurrent.orElse fun _ => if complete && !overlap then some false else none
  let t := { v.forIncomeTests with employment := v.taxpayer.employment + agreementWages agreements false p }
  return match filingReason t employers signed (a.flat.map (·.amounts.isSome)) p with
    | .lowIncome => "ne (do limitu)"
    | .employeeExemption => "ne (vyjimka zamestnance)"
    | .flatTax => "ne (pausalni dan)"
    | .loss => "ano (danova ztrata)"
    | .solidarityTax => "ano (solidarni zvyseni)"
    | .grossIncome => "ano (prijmy nad limit)"
    | .otherIncome => "ano (dalsi prijmy)"
    | .concurrent => "ano (soubeh platcu)"
    | .unsigned => "ano (bez prohlaseni)"
    | .failedFlat => "ano (nesplneni § 7a)"
    | .needEmployers => "chybi soubeh platcu"
    | .needDeclarations => "chybi prohlaseni"

def Variant.generalRatio (v : Variant) : Rat → Rat := if v.forms then roundedRatio else id

/-- § 38b: z prijmu varianty uz nekdo dan nebo zalohu srazil, predepise se proto i mala dan. -/
def Variant.collected (v : Variant) (p : Params) : Bool :=
  v.taxpayer.withheld || v.payments.any (·.withheld > 0) ||
    (v.includeWithholding && ((v.agreements.map (·.withheld p)).sum + (v.wages.map (·.withheld p)).sum > 0))

/-- § 7a: vysledek testu rozhodne mezi castkami pasma a beznym priznanim s obema prehledy.
Chyba zacina polem, kteremu patri, misto poplatnika ve vstupu doplni volajici. -/
def Variant.assess (v : Variant) (p : Params) : Except String Assessment := do
  let assessPension (year : ActivityYear) := do
    let eligible := v.premiums.retirementMonths.getD 0
    if eligible > 0 && p.period.year ≤ 2024 then throw "pojistne.starobniDuchodMesicu: sleva na pojistném platí až od roku 2025"
    if year.worked < eligible then throw "pojistne.starobniDuchodMesicu přesahuje počet měsíců výkonu"
    let some r := CzLaw.SocialniPojistne.Osvc.computeYear p year v.taxpayer v.premiums.startHistory v.premiums.employeeBase eligible
      (if v.premiums.choices == {} then none else some v.premiums.choices)
      | throw (if v.premiums.choices.chosenBase.isSome then
          "pojistne.duchodovyUrcenyZaklad vyžaduje účast na pojištění a částku od povinného základu do ročního maxima"
        else "pojistne: nenulový dílčí základ § 7 nelze rozdělit bez započteného měsíce pro § 10 nebo § 5b")
    let relief := CzLaw.SocialniPojistne.Osvc.pandemicReduction p v.premiums.reliefMain v.premiums.reliefSecondary r.premium
    pure (year, { r with relief, premium := r.premium - relief })
  let withheld := if v.agreements.isEmpty then none else some (v.agreements.map (·.withheld p)).sum
  let wageWithheld := if v.wages.isEmpty then none else some (v.wages.map (·.withheld p)).sum
  let credit := if v.includeWithholding then withheld.getD 0 + wageWithheld.getD 0 else 0
  let outside (tax : Int) := if v.includeWithholding then 0 else tax
  let agreementTax := withheld.map outside
  let wageTax := wageWithheld.map outside
  let taxInput := { v.taxpayer with
    employment := v.annualEmployment p,
    withheld := v.taxpayer.withheld || credit > 0 }
  let credited := !(v.foreignGeneral.isEmpty && v.foreignSeparate.isEmpty)
  if let some f := v.flat then
    if credited then throw "zapocetZahranicniDane je určen pro běžný režim"
    if v.premiums.healthSchedule.isSome then throw "pojistne.zdravotniZalohy jsou určeny pro běžný režim po celý rok"
    if v.premiums.pensionSchedule.isSome then throw "pojistne.duchodoveZalohy jsou určeny pro běžný režim po celý rok"
    let flat := Zdp.PausalniRezim.compute p f.chosen f.months
      { v.forIncomeTests with employment := v.taxpayer.employment + agreementWages v.agreements false p } f.notified f.surcharge
    let surcharge := if f.surcharge then CzLaw.Zdp.PausalniRezim.surchargeTotal f.months else 0
    if flat.amounts.isSome && v.premiums.choices != {} then throw "pojistne: důchodové volby jsou určeny pro běžný režim"
    if flat.amounts.isSome && v.taxpayer.selfEmployed.transition.isSome then
      throw "osvc.prechod patří do roku před změnou, ne do roku s daní rovnou paušální dani"
    if flat.amounts.isSome then return { variant := v, flat := some flat, agreementTax := withheld, wageTax := wageWithheld }
    -- MODEL: [failed-default.main] bez udaju pro prehled predpokladame hlavni cinnost v mesicich rezimu a zadne vyloucene mesice.
    let (year, pension) ← assessPension (v.premiums.pension.getD (.single .main { worked := f.months }))
    let r := CzLaw.Zdp.PausalniRezim.settleAfterFlat p taxInput pension (f.paid.map fun a => { a with otherTax := a.otherTax + credit }) v.separateIncome surcharge
    let liability := if f.surcharge then CzLaw.Zdp.PausalniRezim.liabilityWithSurcharge p taxInput surcharge
      else lastKnownLiability p taxInput
    return {
      advances := some (liability, incomeTaxAdvances liability (v.employmentShare p taxInput))
      variant := v, flat := some flat, agreementTax, wageTax, tax := some r.tax, pension := some (year, r.pension)
      health := some (CzLaw.ZdravotniPojistne.Osvc.minimumMultiple, r.health), balances := r.balances, taxBalance := r.balances.map (·.tax) }
  if v.premiums.retirementMonths.isSome && v.premiums.pension.isNone then
    throw "pojistne.starobniDuchodMesicu vyžaduje měsíce důchodového pojištění"
  let withPayments := { taxInput with withheld := taxInput.withheld || v.payments.any (·.withheld > 0) }
  let c := computeCredited p withPayments v.separateIncome
    (v.foreignGeneral.map (·.toForeignIncome)) (v.foreignSeparate.map (·.toForeignIncome))
    v.generalRatio
  let tax := if credited then c.result else compute p withPayments v.separateIncome
  let general := v.forms && !v.foreignGeneral.isEmpty
  let ratios := if general then v.foreignGeneral.filterMap fun f =>
      ratioChange tax.taxBase f.toForeignIncome f.state f.index
    else []
  -- Pri zmene zakladu po vylouceni § 10 nema prepocitany koeficient vlastni radek 324.
  let ratio := if v.forms && partial10 taxInput p == 0 && v.foreignGeneral.all (·.income10 == 0)
    then roundedRatio else id
  let liability := lastKnownLiability p taxInput (v.foreignGeneral.map (·.toGeneralSource)) ratio
  let advances := (liability, incomeTaxAdvances liability (v.employmentShare p taxInput))
  let assessed := { v with changes := v.changes ++ ratios }
  return {
    credit := if credited then some (c.generalCredit, c.separateCredit, c.unclaimed) else none
    advances := some advances
    variant := assessed, agreementTax, wageTax, tax := some tax, taxBalance := v.payments.map (fun a => a.balance tax.annualNet - credit)
    health := v.premiums.health.map fun m => (m, ZdravotniPojistne.Osvc.compute p m v.taxpayer)
    pension := ← v.premiums.pension.mapM assessPension }

/-- § 28c odst. 6 zakona c. 592/1992 Sb.: v roce 2020 snizime vydaj OSVC o zapoctene zalohy.
V prehledu zustava cele rocni pojistne a zapoctena castka oddelene. -/
def Assessment.healthCost (r : Assessment) : Option Int :=
  ((r.flat.bind (·.amounts)).map (·.health)).orElse fun _ =>
    r.health.map fun (_, h) => h.premium - r.variant.premiums.healthCredit

/-- Odvody a cisty tok z tehoz vymereni. Neuplatnene pojistne se do souctu nepocita. -/
def Assessment.totals (r : Assessment) : Int × Option Int := Id.run do
  let a := r.flat.bind (·.amounts)
  let tax := (a.map (·.tax)).orElse fun _ => r.tax.map (·.annualNet)
  let health := r.healthCost
  let pension := (a.map (·.pension)).orElse fun _ => r.pension.map (·.2.premium)
  let total := tax.getD 0 + r.outsideTax + health.getD 0 + pension.getD 0 + (r.variant.obzp.map List.sum).getD 0
    + (r.variant.insurance.map (·.employee)).sum
  return (total, r.variant.flow.map fun f => f.receipts - f.payments - total + r.variant.employment.refunded)

/-- Penezni castky z tehoz vymereni pro strojove porovnani scenaru. Neuplatnene pojistne zustane null. -/
def Assessment.amounts (r : Assessment) : Json := Id.run do
  let a := r.flat.bind (·.amounts)
  let tax := (a.map (·.tax)).orElse fun _ => r.tax.map (·.annualNet)
  let health := r.healthCost
  let pension := (a.map (·.pension)).orElse fun _ => r.pension.map (·.2.premium)
  let (total, cash) := r.totals
  let employee (field : WageInsurance → Int) : Json :=
    if r.variant.insurance.isEmpty then .null else toJson (r.variant.insurance.map field).sum
  return Json.mkObj [("danPoBonusu", toJson tax), ("danDppMimoPriznani", toJson r.agreementTax),
    ("danMzdyMimoPriznani", toJson r.wageTax),
    ("zdravotni", toJson health), ("duchodove", toJson pension),
    ("obzp", toJson (r.variant.obzp.map List.sum)),
    ("socialniZamestnance", employee (·.employeeSocial)), ("zdravotniZamestnance", employee (·.health.employee)),
    ("odvody", toJson total), ("tokPoOdvodech", toJson cash)]

/-- Rozdil odvodu a cisteho toku proti zakladni variante. Tok se porovna, jen kdyz ho maji obe varianty. -/
def baseDifference (vs : List Assessment) (r : Assessment) : Option (String × Int × Option Int) := do
  let b ← vs[← r.variant.base]?
  let (total, cash) := r.totals
  let (baseTotal, baseCash) := b.totals
  return (b.variant.name, total - baseTotal, do return (← cash) - (← baseCash))

/-- Platby vykazane v prubehu roku a zuctovani po jeho skonceni. -/
def Assessment.paymentAmounts (r : Assessment) (p : Params) : Json := Id.run do
  let v := r.variant
  let ordinaryHealthBalance := do
    let (_, annual) ← r.health
    let paid ← v.premiums.healthSchedule.bind (·.paid)
    return CzLaw.ZdravotniPojistne.Osvc.advanceBalance annual.premium (paid + v.premiums.healthCredit)
  let ordinaryPensionBalance := do
    let (_, annual) ← r.pension
    let paid ← v.premiums.pensionSchedule.bind (·.paid)
    return CzLaw.SocialniPojistne.Osvc.settlement annual.premium paid 0
  let wages := v.wages.flatMap fun w =>
    let key := if v.employment.person.isSome then s!"mzda[{w.payer.getD 0}/{w.month}]" else s!"mzda[{w.month}]"
    let slip := w.slip p v.agreements
    [(s!"{key}.zaloha", toJson slip.advance), (s!"{key}.bonus", toJson slip.bonus),
     (s!"{key}.srazka", toJson (w.withheld p))]
  let wages := wages ++ v.insurance.flatMap fun i =>
    let key := if !i.hasWage then s!"dpp[{i.payer.getD 0}/{i.month}]" else
      if v.employment.person.isSome then s!"mzda[{i.payer.getD 0}/{i.month}]" else s!"mzda[{i.month}]"
    [(s!"{key}.socialniZamestnance", toJson i.employeeSocial), (s!"{key}.zdravotniZamestnance", toJson i.health.employee),
     (s!"{key}.pojistneZamestnavatele", toJson i.company)]
  let agreements := v.agreements.flatMap fun g => Id.run do
    let key := s!"dpp[{g.payer}/{g.month}]"
    let withheld := (key ++ ".srazka", toJson (g.withheld p))
    if v.wages.any (·.joint p g) then return [withheld]
    let slip := g.slip p
    return [withheld, (key ++ ".zaloha", toJson slip.advance), (key ++ ".bonus", toJson slip.bonus)]
  return Json.mkObj <| [("pausalniZalohy", toJson (r.flat.map (·.advances))),
      ("doplatekDane", toJson r.taxBalance), ("doplatekDuchodove", toJson ((r.balances.map (·.pension)).orElse fun _ => ordinaryPensionBalance)),
      ("duchodoveMesicuVykonu", toJson (r.pension.map (·.1.worked))),
      ("duchodoveZalohy", toJson (v.premiums.pensionSchedule.map (·.advances))),
      ("doplatekZdravotni", toJson ((r.balances.map (·.health)).orElse fun _ => ordinaryHealthBalance)),
      ("zdravotniZalohy", toJson (v.premiums.healthSchedule.map (·.advances))), ("obzpPoMesicich", toJson v.obzp),
      ("posledniZnamaDan", toJson (r.advances.map (·.1))),
      ("zalohyDalsiObdobi", toJson (r.advances.map fun (_, advances) => advances.map fun (a : Advance) =>
        Json.mkObj [("mesic", toJson a.month), ("castka", toJson a.amount)]))]
      ++ wages ++ agreements

end CzTax
