import CzTax.Profile

/-! Sestaveni rocniho vypoctu, plateb a rozdilu mezi variantami. -/

namespace CzTax

open Lean CzLaw.Zdp.Dpfo CzFixes.Formulare.Zdp.Dpfo
open CzLaw.SocialniPojistne.Osvc (ActivityYear)
open CzLaw (ZdravotniPojistne.Osvc.Result ZdravotniPojistne.Osvc.compute SocialniPojistne.Osvc.Result
  Zdp.PausalniRezim.Result Zdp.PausalniRezim.compute)

/-- Rocni zuctovani poslednim platcem a jeho navaznost na priznani. -/
structure WageSettlement where
  payer : Option Nat
  obstacles : List CzLaw.Zdp.Mzdy.Obstacle
  /-- Povinne nebo zvolene priznani, ktere rozhodne o konecne dani misto platce. -/
  files : Bool
  wage : Int
  /-- Skutecne srazene zalohy a vyplacene mesicni bonusy pred zuctovanim. -/
  paid : TaxPayments
  annual : Result
  /-- Vysledek zuctovani. Pri prekazce ho platce neprovede. -/
  result : Option CzLaw.Zdp.Mzdy.Settlement

def WageSettlement.payout (s : WageSettlement) : Int := (s.result.map (·.payout)).getD 0

structure Assessment where
  variant : Variant
  tax : Option Result := none
  taxBalance : Option Int := none
  /-- Platby zapoctene v priznani, po pripadnem zuctovani. -/
  payments : Option TaxPayments := none
  settlement : Option WageSettlement := none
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

/-- Dan po bonusu, kterou poplatnik nakonec ponese. Bez priznani ji urci srazene zalohy, bonusy a doplatek
ze zuctovani, jinak rocni predepsana dan po bonusu. -/
def Assessment.annualTax (r : Assessment) : Option Int :=
  match r.settlement with
  | some s => if s.files then r.tax.map (·.annualNet) else some (CzLaw.Zdp.Mzdy.finalWageTax s.paid s.payout)
  | none => r.tax.map (·.annualNet)

/-- Dan za rok vcetne pausalni dane. -/
def Assessment.finalTax (r : Assessment) : Option Int :=
  ((r.flat.bind (·.amounts)).map (·.tax)).orElse fun _ => r.annualTax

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

/-- Rocni povinnosti jednoho platce. Naklad se cely rozdeli na cistou vyplatu, nepenezni plneni, pojistne, dan
a povinny prispevek, ktery dostane penzijni spolecnost. -/
def Variant.employerJson (v : Variant) (p : Params) (payer : Option Nat) : Json :=
  let rows := v.insurance.filter (·.payer == payer)
  let sum (f : WageInsurance → Int) := toJson (rows.map f).sum
  let tax (i : WageInsurance) := i.cash - i.employee - v.netPay p i
  let savings := if v.employment.savingsClaims.isEmpty then [] else [("prispevekNaSporeni", sum (·.savingsDue))]
  Json.mkObj <| savings ++ [("platce", toJson payer), ("ciste", sum (v.netPay p)), ("nepenezni", sum fun i => i.value - i.cash),
    ("odvodPojistneho", sum fun i => i.employee + i.company), ("zalohy", sum fun i => (v.slip p i).advance),
    ("bonusy", sum fun i => (v.slip p i).bonus), ("odvodDane", sum tax), ("naklad", sum (·.cost))]

def discountObstacleLabel : CzLaw.SocialniPojistne.Zamestnanec.DiscountObstacle → String
  | .notEffective => "pred ucinnosti slevy"
  | .conditions => "podminky netrvaly celou dobu"
  | .lateNotice => "pozdni oznameni nebo zadost"
  | .earlyNotice => "predcasne oznameni"
  | .weeklyHours => "tydenni doba mimo 8 az 30 hodin"
  | .wage => "mzda nad limitem"
  | .hourlyWage => "hodinovy vydelek nad limitem"
  | .workedHours => "odpracovana doba nad limitem"
  | .otherEmployer => "drivejsi oznameni jineho zamestnavatele"
  | .income => "sezonni odmena nad limitem"
  | .used => "sleva uz uplatnena"
  | .noBase => "bez zakladu pojistneho"

def discountLabel : CzLaw.SocialniPojistne.Zamestnanec.Discount → String
  | .employer _ => "zaZamestnance"
  | .pensioner => "starobniDuchodce"
  | .seasonal => "ovoceZelenina"

def discountName : CzLaw.SocialniPojistne.Zamestnanec.Discount → String
  | .employer _ => "za zamestnance"
  | .pensioner => "starobni duchodce"
  | .seasonal => "ovoce a zelenina"

/-- Mesicni posouzeni slev na pojistnem. Castky pred slevou, slevu a platbu po ni nesou vyplaty. -/
def Variant.discountJson (v : Variant) : Json :=
  toJson <| v.insurance.flatMap fun i => i.discounts.map fun d =>
    Json.mkObj [("mesic", toJson i.month), ("platce", toJson i.payer), ("vztah", toJson d.claim.contract),
      ("druh", toJson (discountLabel d.claim.kind)), ("zaklad", toJson d.base),
      ("prekazky", toJson (d.obstacles.map discountObstacleLabel))]

def savingsObstacleLabel : CzLaw.SporeniNaStari.PovinnyPrispevek.Obstacle → String
  | .notCovered => "pred prvnim mesicem naroku"
  | .shifts => "mene nez tri smeny"
  | .noBase => "bez zakladu pojistneho"

/-- Zaklady zamestnavatele podle sazeb a povinny prispevek za mesic. Pole vzniknou, jen kdyz je zadani obsahuje. -/
def Variant.specialJson (v : Variant) (p : Params) (i : WageInsurance) : List (String × Json) :=
  let bases := if !v.employment.hasSpecial then [] else
    let b := i.bases
    [("zakladyFirmy", Json.mkObj [("bezny", toJson b.ordinary), ("zachranari", toJson b.rescue), ("kategorie4", toJson b.hazardous)])]
  let savings := i.savings.toList.map fun s => ("prispevekNaSporeni", Json.mkObj
    [("castka", toJson s.amount), ("zaklad", toJson s.base), ("smeny", exactNumber s.shifts),
      ("splatnost", if s.amount == 0 then .null else toJson (toString (CzLaw.SporeniNaStari.PovinnyPrispevek.dueDay p.year i.month).last)),
      ("prekazky", toJson (s.obstacles.map savingsObstacleLabel))])
  bases ++ savings

def Variant.payrollJson (v : Variant) (p : Params) : Json := Id.run do
  let all := v.insurance.flatMap (·.lines)
  let detail (e : CzLaw.Zdp.Mzdy.Earnings) :=
    let social := CzLaw.Zdp.Mzdy.social p all e
    let health := CzLaw.Zdp.Mzdy.health p all e
    Json.mkObj [("vztah", toJson e.contract), ("socialni", toJson social), ("zdravotni", toJson health),
      ("malyRozsah", toJson (CzLaw.Zdp.Mzdy.small p e.toJob)), ("dny", toJson e.days),
      ("slozky", toJson (e.parts.map fun a => Json.mkObj <|
        (if a.kind == .mandatorySavings then [("druh", .str "povinnyPrispevek")] else []) ++ [
        ("hodnota", toJson a.value), ("osvobozeno", exactNumber a.free), ("zdanitelne", exactNumber a.taxable),
        ("socialniZaklad", exactNumber (if social then a.base else 0)),
        ("zdravotniZaklad", exactNumber (if health then a.base else 0)), ("penezni", toJson a.cash)]))]
  let pays := v.insurance.map fun i =>
    let s := v.slip p i
    let discounts := if v.employment.claims.isEmpty then [] else [
      ("socialniZamestnancePredSlevou", toJson (i.employeeSocial + i.employeeDiscount)), ("slevaZamestnance", toJson i.employeeDiscount),
      ("socialniZamestnavatelePredSlevou", toJson (i.companySocial + i.companyDiscount)), ("slevaZamestnavatele", toJson i.companyDiscount)]
    Json.mkObj <| [("mesic", toJson i.month), ("platce", toJson i.payer), ("vztahy", toJson (i.lines.map detail)),
      ("zdanitelne", toJson (i.wage + i.agreement)), ("penezni", toJson i.cash), ("slevy", toJson i.claim),
      ("zaloha", toJson s.advance), ("bonus", toJson s.bonus),
      ("srazka", toJson (i.cash - i.employee - s.advance + s.bonus - v.netPay p i)),
      ("socialniZaklad", toJson i.socialCharged), ("socialniPredStropem", toJson i.socialBase),
      ("socialniZamestnance", toJson i.employeeSocial), ("socialniZamestnavatele", toJson i.companySocial),
      ("zdravotniZaklad", toJson i.healthBase), ("spolecneMinimum", exactNumber i.minimumBase),
      ("doplatek", toJson i.health.topUp), ("zdravotniZamestnance", toJson i.health.employee),
      ("zdravotniZamestnavatele", toJson i.health.employer), ("ciste", toJson (v.netPay p i)), ("naklad", toJson i.cost)] ++ discounts ++ v.specialJson p i
  let assessed := if v.employment.claims.isEmpty then [] else [("slevyPojistneho", v.discountJson)]
  return Json.mkObj <| [("osoba", toJson v.employment.person), ("vyplaty", toJson pays),
    ("socialniZaklady", toJson v.employment.base), ("pouziteProOsvc", toJson v.premiums.employeeBase),
    ("zbyvaProOsvc", toJson (CzLaw.pos (CzLaw.SocialniPojistne.Osvc.maximumBase p - v.premiums.employeeBase))),
    ("preplatek", toJson (CzLaw.Zdp.Mzdy.overpayment p v.insurance)), ("vraceno", toJson v.employment.refunded),
    ("zamestnavatele", toJson (((v.insurance.map (·.payer)).eraseDups).map (v.employerJson p)))] ++ assessed

/-- Soubeh platcu a prohlaseni pro § 38g odst. 2 a § 38ch odst. 1. Chybejici udaj zustane neurceny. -/
def Variant.declarationFacts (v : Variant) (p : Params) : Option Bool × Option Bool := Id.run do
  let later (payer : Option Nat) := v.signedLater payer
  let agreements := v.agreements.filter fun g => (!(g.finalWithholding p) || later (some g.payer)) && 0 < g.earnings.sum
  let wages := v.wages.filter (fun w => 0 < w.gross && (!w.separate p || later w.payer))
  let payers := wages.map (fun w => (w.month, w.payer)) ++ agreements.map (fun g => (g.month, some g.payer))
  let overlap := payers.any fun (m, p) => payers.any fun (n, q) => m == n && p != q
  let complete := v.taxpayer.employment = 0 || !wages.isEmpty
  let knownUnsigned := agreements.any (fun g => !g.signed && !later (some g.payer)) ||
    wages.any (fun w => !w.signed && !later w.payer)
  let signed := if knownUnsigned && v.signed != some true then some false else v.signed.orElse fun _ =>
    if complete then some true else none
  return (v.concurrent.orElse fun _ => if complete && !overlap then some false else none, signed)

def obstacleLabel : CzLaw.Zdp.Mzdy.Obstacle → String
  | .noWage => "zadna mzda"
  | .concurrent => "soubeh platcu"
  | .unsigned => "bez prohlaseni"
  | .mustFile => "povinne priznani"
  | .willFile => "poplatnik poda priznani"
  | .notRequested => "bez zadosti"
  | .noDocuments => "chybi doklady"

/-- Radky vypoctu maji stejny obsah jako tiskopis 25 5460/1, viz doc/vstup/platby.md. -/
def WageSettlement.json (s : WageSettlement) : Json :=
  let r := s.annual
  let amount (f : CzLaw.Zdp.Mzdy.Settlement → Int) := toJson (s.result.map f)
  Json.mkObj [("provedeno", toJson s.result.isSome), ("prekazky", toJson (s.obstacles.map obstacleLabel)),
    ("podavaPriznani", toJson s.files), ("platce", toJson s.payer), ("mzdy", toJson s.wage),
    ("danPoSlevach", toJson r.taxAfterCredits), ("zvyhodneni", toJson r.childBenefit),
    ("slevaNaDeti", toJson r.childCredit), ("rocniBonus", toJson r.annualBonus),
    ("srazeneZalohy", toJson s.paid.withheld), ("vyplaceneBonusy", toJson s.paid.bonuses),
    ("rozdilNaDani", amount (·.tax)), ("rozdilNaBonusu", amount (·.bonus)), ("vysledek", amount (·.total)),
    ("preplatekNaDani", amount (·.refund)), ("doplatekBonusu", amount (·.topUp)), ("vyplaceno", toJson s.payout)]

def Variant.filing (v : Variant) (p : Params) (flat : Option Bool := none) : FilingReason :=
  let (concurrent, signed) := v.declarationFacts p
  filingReason { v.forIncomeTests with employment := v.baseEmployment p } concurrent signed flat p

def filingLabel (p : Params) (a : Assessment) : String :=
  match a.variant.filing p (a.flat.map (·.amounts.isSome)) with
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

/-- Zalohy a bonusy pro rocni vyporadani. K zuctovani je bez `platbyDane` secteme z mesicnich vyplat a pricteme dan
z prijmu, ktere do obecneho zakladu prevedlo dodatecne prohlaseni. -/
def Variant.paid (v : Variant) (p : Params) : Option TaxPayments :=
  if v.settlement.isNone then v.payments else
    let slips := v.insurance.map (v.slip p)
    let base := v.payments.getD { withheld := (slips.map (·.advance)).sum, bonuses := (slips.map (·.bonus)).sum }
    some { base with withheld := base.withheld + (v.separatePay p true).tax }

def Variant.generalCap (v : Variant) : Rat → Rat → Rat := if v.forms then creditCap else (· * ·)

def Variant.separateCap (v : Variant) (p : Params) : Rat → Rat → Rat :=
  if v.forms then CzFixes.Formulare.Zdp.Dpfo.separateCap p.period.year v.separateIncome else (· * ·)

/-- § 38b: z prijmu varianty uz nekdo dan nebo zalohu srazil, predepise se proto i mala dan. -/
def Variant.collected (v : Variant) (p : Params) : Bool :=
  v.taxpayer.withheld || (v.paid p).any (·.withheld > 0) || (v.includeWithholding && (v.separatePay p false).tax > 0)

/-- § 38ch odst. 1: posledni z platcu, u kterych ma poplatnik prohlaseni. Doplatek po skonceni poradi nemeni. -/
def Variant.lastPayer (v : Variant) : Option Nat :=
  -- Poradi podle mesice a posledniho dne trvani v nem, den ma nejvyse dve cislice.
  let days (i : WageInsurance) := (i.lines.flatMap (·.days)).foldl max 0
  let order (i : WageInsurance) := 100 * i.month + days i
  let jobs := v.insurance.filter fun i => (i.signed || v.signedLater i.payer) && days i > 0
  (jobs.foldl (fun best i => match best with
    | some b => if order b < order i then some i else best
    | none => some i) none).bind (·.payer)

/-- § 38ch a § 35d odst. 6 az 9: zuctovani ze vstupu varianty, `rest` jsou prijmy volitelne jen v priznani. -/
def Variant.settleWages (v : Variant) (p : Params) (s : SettlementRequest) (paid : TaxPayments) (rest : SeparatePay) :
    Except String WageSettlement := do
  let (concurrent, signed) := v.declarationFacts p
  let some concurrent := concurrent | throw "rocniZuctovani: doplňte priznani.soubezniPlatci"
  let some signed := signed | throw "rocniZuctovani: doplňte priznani.prohlaseniUVsech"
  let filing := v.filing p
  let extra := if v.includeWithholding then rest.premium else 0
  let t := { v.taxpayer with
    employment := v.baseEmployment p, employerPremium := v.taxpayer.employerPremium - extra }
  let obstacles := CzLaw.Zdp.Mzdy.obstacles {
    wage := t.employment, concurrent, signed, filing, willFile := s.filing == .instead
    requested := s.requested, documents := s.documents }
  let files := CzLaw.Zdp.Mzdy.mustFile filing || s.filing != .none
  if !files && paid.other > 0 then
    throw "platbyDane.ostatniDanoveZalohy vypořádá jen přiznání, doplňte rocniZuctovani.priznani misto nebo pozdeji"
  return { payer := v.lastPayer, obstacles, files, wage := t.employment, paid
           annual := compute p (CzLaw.Zdp.Mzdy.wagesOnly t)
           result := if obstacles.isEmpty then some (CzLaw.Zdp.Mzdy.settle p t paid.withheld paid.bonuses) else none }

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
  let rest := v.separatePay p false
  let withheld := if v.agreements.isEmpty then none else some rest.agreementTax
  let wageWithheld := if v.wages.isEmpty then none else some rest.wageTax
  let credit := if v.includeWithholding then rest.tax else 0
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
      { v.forIncomeTests with employment := v.baseEmployment p } f.notified f.surcharge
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
      payments := v.payments
      health := some (CzLaw.ZdravotniPojistne.Osvc.minimumMultiple, r.health), balances := r.balances, taxBalance := r.balances.map (·.tax) }
  if v.premiums.retirementMonths.isSome && v.premiums.pension.isNone then
    throw "pojistne.starobniDuchodMesicu vyžaduje měsíce důchodového pojištění"
  let paid := v.paid p
  let settlement ← match v.settlement, paid with
    | some s, some a => some <$> v.settleWages p s a rest
    | _, _ => pure none
  let payments := match settlement.bind (·.result) with
    | some s => paid.map s.record
    | none => paid
  let withPayments := { taxInput with withheld := taxInput.withheld || paid.any (·.withheld > 0) }
  let c := computeCredited p withPayments v.separateIncome
    (v.foreignGeneral.map (·.toForeignIncome)) (v.foreignSeparate.map (·.toForeignIncome))
    v.generalCap (v.separateCap p)
  let tax := if credited then c.result else compute p withPayments v.separateIncome
  let credits := if !v.forms then [] else
    v.foreignGeneral.filterMap (fun f => generalChange (beforeCredit p withPayments) tax.taxBase f.toForeignIncome f.state f.index) ++
    v.foreignSeparate.filterMap (fun f => separateChange p.period.year v.separateIncome f.toForeignIncome f.state f.index)
  -- Pri zmene zakladu po vylouceni § 10 nema prepocitany strop vlastni radky 324 a 325.
  let cap := if partial10 taxInput p == 0 && v.foreignGeneral.all (·.income10 == 0) then v.generalCap else (· * ·)
  let liability := lastKnownLiability p taxInput (v.foreignGeneral.map (·.toGeneralSource)) cap
  let advances := (liability, incomeTaxAdvances liability (v.employmentShare p taxInput))
  let assessed := { v with changes := v.changes ++ credits }
  return {
    credit := if credited then some (c.generalCredit, c.separateCredit, c.unclaimed) else none
    advances := some advances
    variant := assessed, agreementTax, wageTax, tax := some tax, payments, settlement
    taxBalance := if settlement.all (·.files) then payments.map (fun a => a.balance tax.annualNet - credit) else none
    health := v.premiums.health.map fun m => (m, ZdravotniPojistne.Osvc.compute p m v.taxpayer)
    pension := ← v.premiums.pension.mapM assessPension }

/-- § 28c odst. 6 zakona c. 592/1992 Sb.: v roce 2020 snizime vydaj OSVC o zapoctene zalohy.
V prehledu zustava cele rocni pojistne a zapoctena castka oddelene. -/
def Assessment.healthCost (r : Assessment) : Option Int :=
  ((r.flat.bind (·.amounts)).map (·.health)).orElse fun _ =>
    r.health.map fun (_, h) => h.premium - r.variant.premiums.healthCredit

/-- Odvody a castka, ktera po nich zbude, z tehoz vymereni. Neuplatnene pojistne se do souctu nepocita. -/
def Assessment.totals (r : Assessment) : Int × Option Int := Id.run do
  let a := r.flat.bind (·.amounts)
  let tax := r.finalTax
  let health := r.healthCost
  let pension := (a.map (·.pension)).orElse fun _ => r.pension.map (·.2.premium)
  let total := tax.getD 0 + r.outsideTax + health.getD 0 + pension.getD 0 + (r.variant.obzp.map List.sum).getD 0
    + (r.variant.insurance.map (·.employee)).sum
  return (total, r.variant.flow.map fun f => f.receipts - f.payments - total + r.variant.employment.refunded)

/-- Penezni castky z tehoz vymereni pro strojove porovnani scenaru. Neuplatnene pojistne zustane null. -/
def Assessment.amounts (r : Assessment) : Json := Id.run do
  let a := r.flat.bind (·.amounts)
  let tax := r.finalTax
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

/-- O kolik se proti zakladni variante lisi odvody a castka, ktera zbude. Tu porovname, jen kdyz ji maji obe varianty. -/
def baseDifference (vs : List Assessment) (r : Assessment) : Option (String × Int × Option Int) := do
  let b ← vs[← r.variant.base]?
  let (total, cash) := r.totals
  let (baseTotal, baseCash) := b.totals
  return (b.variant.name, total - baseTotal, do return (← cash) - (← baseCash))

/-- Mesice cinnosti pro radek 4 prehledu. Po nesplnenem pausalnim rezimu je zname jen pri celem roce v rezimu. -/
def Assessment.healthActivity (r : Assessment) : Option Nat :=
  let whole (months : Nat) := if months == 12 then some 12 else none
  r.health.bind fun (minimum, _) => match r.variant.flat with
    | some f => whole f.months
    | none => (r.variant.premiums.healthSchedule.map (·.active)).orElse fun _ =>
      (r.pension.map (·.1.worked)).orElse fun _ => whole minimum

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
      ("doplatekDane", toJson r.taxBalance)] ++ r.settlement.toList.map (fun s => ("doplatekZuctovani", toJson s.payout)) ++
      [("doplatekDuchodove", toJson ((r.balances.map (·.pension)).orElse fun _ => ordinaryPensionBalance)),
      ("duchodoveMesicuVykonu", toJson (r.pension.map (·.1.worked))),
      ("duchodoveZalohy", toJson (v.premiums.pensionSchedule.map (·.advances))),
      ("doplatekZdravotni", toJson ((r.balances.map (·.health)).orElse fun _ => ordinaryHealthBalance)),
      ("zdravotniZalohy", toJson (v.premiums.healthSchedule.map (·.advances))), ("obzpPoMesicich", toJson v.obzp),
      ("posledniZnamaDan", toJson (r.advances.map (·.1))),
      ("zalohyDalsiObdobi", toJson (r.advances.map fun (_, advances) => advances.map fun (a : Advance) =>
        Json.mkObj [("mesic", toJson a.month), ("castka", toJson a.amount)]))]
      ++ wages ++ agreements

end CzTax
