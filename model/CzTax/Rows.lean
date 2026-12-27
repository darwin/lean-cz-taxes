import CzTax.Format
import CzTax.Assessment

/-! Spolecne radky textove tabulky a dokladu. -/

namespace CzTax

open Lean CzLaw.Zdp.Dpfo CzFixes.Formulare.Zdp.Dpfo
open CzLaw.SocialniPojistne.Osvc (ActivityYear ActivityMonths)
open CzLaw (ZdravotniPojistne.Osvc.Result SocialniPojistne.Osvc.Result
  Zdp.PausalniRezim.Band Zdp.PausalniRezim.Result Zdp.PausalniRezim.Amounts Zdp.PausalniRezim.cashAfterTax)

def rows : List (String × (Result → Rat)) := [
  ("dilci zaklad § 6", fun r => r.partial6),
  ("dilci zaklad § 7", fun r => r.partial7),
  ("dilci zaklad § 8", fun r => r.partial8),
  ("dilci zaklad § 9", fun r => r.partial9),
  ("dilci zaklad § 10", fun r => r.partial10),
  ("nevyuzita letosni ztrata", fun r => r.unusedLoss),
  ("zaklad dane § 5", fun r => r.taxBase),
  ("nezdanitelne casti § 15", fun r => r.deductions),
  ("zaklad zaokr. § 16/2", fun r => r.reducedBase),
  ("dan § 16", fun r => r.tax16),
  ("narok na slevy § 35ba", fun r => r.credits35ba),
  ("uplatnene slevy § 35ba", fun r => r.creditsApplied),
  ("dan po slevach § 35ba", fun r => r.taxAfterCredits),
  ("narok na zvyhodneni § 35c", fun r => r.childBenefit),
  ("uplatnena sleva na dite", fun r => r.childCredit),
  ("rocni narok na bonus", fun r => r.annualBonus),
  ("dan poplatnika § 16ab", fun r => r.taxComputed),
  ("predepsana dan § 38b", fun r => r.taxDue),
  ("rocni dan minus narok na bonus", fun r => r.annualNet)]

private def taxLabels (p : Params) : List String :=
  if !p.superGross then rows.map Prod.fst else
    ["povinne pojistne § 6/12", "dan § 16", "solidarni zvyseni § 16a"] ++
    rows.map fun (name, _) => match name with
      | "zaklad zaokr. § 16/2" => "zaklad zaokr. § 16"
      | "dan § 16" => "dan vcetne solidarniho zvyseni"
      | "dan poplatnika § 16ab" => "dan po sleve na dite § 35c"
      | label => label

private def healthLabels (p : Params) : List String :=
  if p.superGross then ["zdravotni: zapoctene zalohy § 28c"] else []

def healthMonthsLabel := "zdravotni: mesicu s minimem § 3a"

def healthRows : List (String × (ZdravotniPojistne.Osvc.Result → Rat)) := [
  ("zdravotni: 50 % zakladu § 7", fun r => r.assessmentBase),
  ("zdravotni: minimalni zaklad § 3a", fun r => r.minimumBase),
  ("zdravotni: vymerovaci zaklad § 3a", fun r => r.premiumBase),
  ("zdravotni: pojistne OSVC § 2", fun r => r.premium)]

def pensionMonths (field : ActivityMonths → Nat) : ActivityYear → String
  | .single _ m => toString (field m)
  | .mixed m s => s!"{field m} + {field s}"

abbrev PensionRow := String × (ActivityYear → SocialniPojistne.Osvc.Result → String)

/-- Ve smisenem roce jsou pocty mesicu v poradi hlavni + vedlejsi. Pomlcka znaci, ze se dany
udaj pro variantu nepouzije. -/
def pensionRows (p : Params) (showMixed : Bool) : List PensionRow :=
  let months : List PensionRow := [
    ("duchodove: druh cinnosti § 9", fun i _ => match i with
      | .single .main _ => "hlavni"
      | .single .secondary _ => "vedlejsi"
      | .mixed .. => "hlavni + vedlejsi"),
    ("duchodove: mesicu cinnosti § 5b", fun i _ => pensionMonths (·.forBase) i),
    ("duchodove: mesicu pro ucast § 10", fun i r =>
      if r.decisiveAmount.isSome then pensionMonths (·.forParticipation) i else "-")]
  let split : List PensionRow := [
    ("duchodove: mesicu vykonu § 9", fun i _ => pensionMonths (·.worked) i),
    ("duchodove: prijem vedlejsi pro ucast § 10", fun _ r => (r.mixed.map fun m => fmtAmount m.secondaryIncome).getD "-"),
    ("duchodove: danovy zaklad hlavni § 5b", fun _ r => (r.mixed.map fun m => fmtAmount m.mainTaxBase).getD "-"),
    ("duchodove: danovy zaklad vedlejsi § 5b", fun _ r => (r.mixed.map fun m => fmtAmount m.secondaryTaxBase).getD "-")]
  let fields : List PensionRow := [
  ("duchodove: rozhodna castka § 10", fun _ r => (r.decisiveAmount.map fmt).getD "-"),
  ("duchodove: ucast na pojisteni § 10", fun _ r => match r.mixed with
    | some m => if m.secondaryInsured then "hlavni i vedlejsi" else "jen hlavni"
    | none => if r.participates then "ano" else "ne"),
  (s!"duchodove: {CzLaw.SocialniPojistne.Osvc.baseSharePct p.wageYear} % zakladu § 7", fun _ r => fmtAmount r.assessmentBase),
  ("duchodove: minimalni zaklad § 5b", fun _ r => if r.participates then fmt r.minimumBase else "-"),
  ("duchodove: vymerovaci zaklad § 5b", fun _ r => fmtAmount r.premiumBase),
  ("duchodove: pojistne OSVC § 7/1", fun _ r => fmt r.premium)]
  months ++ (if showMixed then split else []) ++ fields ++
  (if p.superGross then [
    ("duchodove: pred snizenim", fun _ r => fmt (r.premium + r.relief)),
    ("duchodove: snizeni za brezen az srpen", fun _ r => fmt r.relief)] else [])

def bandList (bands : List Zdp.PausalniRezim.Band) : String :=
  if bands.isEmpty then "-" else ", ".intercalate (bands.map fun b => toString b.number)

/-- Radky pausalniho rezimu. Neni-li dan rovna pausalni dani, uvede radek § 7a/1 nesplnene pismeno
a radky rocnich castek maji pomlcku. -/
abbrev FlatRow := String × (FlatRegime → Zdp.PausalniRezim.Result → String)

def flatRows (p : Params) : List FlatRow :=
  let amount (field : Zdp.PausalniRezim.Amounts → String) (r : Zdp.PausalniRezim.Result) :=
    (r.amounts.map field).getD "-"
  let single := p.period.year < 2023
  let head : List FlatRow := if single then [
    ("pausalni: prijmy § 7a/1", fun _ r => fmtAmount r.income),
    ("pausalni: splnen prijmovy limit § 2a/1", fun _ r => if r.admissible.isEmpty then "ne" else "ano"),
    ("pausalni: mesicu v rezimu § 7a/5", fun f _ => toString f.months),
    ("pausalni: mesicni zaloha § 38lk", fun _ r => fmt r.monthlyAdvance)]
    else [("pausalni: rozhodne prijmy § 2a/5", fun _ r => fmtAmount r.income),
   ("pausalni: pripustna pasma § 2a/5", fun _ r => bandList r.admissible),
   ("pausalni: zvolene pasmo § 2a/1", fun f _ => toString f.chosen.number),
   ("pausalni: oznamene pasmo § 38ldb", fun f _ => (f.notified.map (toString ·.number)).getD "-"),
   ("pausalni: mesicu v rezimu § 7a/6", fun f _ => toString f.months),
   ("pausalni: mesicni zaloha § 38lk", fun _ r => fmt r.monthlyAdvance)]
  -- Radek prirazky nesou jen obdobi, ve kterych § 2b plati, aby se vystupy drivejsich let nemenily.
  let surcharge : List FlatRow := if p.period.from2027 then
    [("pausalni: prirazka za rok § 2b a § 16ab/4", fun f _ =>
      if f.surcharge then fmt (CzLaw.Zdp.PausalniRezim.surchargeTotal f.months) else "-")] else []
  let tail : List FlatRow := [
   ("pausalni: uhrn zaloh § 38lk", fun _ r => fmt r.advances),
   ("pausalni: dan rovna pausalni § 7a/1", fun _ r =>
     if r.amounts.isSome then "ano" else if single || r.onlyMinorOtherIncome then "ne (pism. a)"
     else if r.failures.contains .bandIncome then "ne (pism. a, b)" else "ne (pism. b)"),
   ("pausalni: posuzovana pasma § 7a", fun _ r => bandList r.considered),
   ("pausalni: duvody § 7a", fun _ r => if r.failures.isEmpty then "-" else
     String.intercalate ", " (r.failures.map fun
       | .bandIncome => if single then "prijmy nad limit" else "prijmy nad pasmo"
       | .employment => "zamestnani"
       | .otherIncome => "uhrn § 8 az 10")),
   ("pausalni: pasmo pausalni dane § 7a/6", fun _ => amount fun a => toString a.band.number),
   (if single then "pausalni: pausalni dan § 7a/5" else "pausalni: pausalni dan § 7a/6", fun _ => amount fun a => fmt a.tax),
   ("pausalni: duchodove pojistne § 5b/3", fun _ => amount fun a => fmt a.pension),
   ("pausalni: zdravotni pojistne § 3a/5", fun _ => amount fun a => fmt a.health),
   ("pausalni: dan a pojistne za rok", fun _ => amount fun a => fmt a.total),
   ("pausalni: rozdil rocniho modelu proti zaloham", fun _ r => (r.settlement.map fmt).getD "-"),
   (if single then "pausalni: saldo pri radne uhrade" else "pausalni: saldo pri radne uhrade stejneho pasma", fun f r =>
     ((r.costIfPaidInFull f.chosen).map fun cost => fmt (cost - r.advances)).getD "-")]
  let shown := if single then tail.filter fun row =>
    row.1 != "pausalni: posuzovana pasma § 7a" && row.1 != "pausalni: pasmo pausalni dane § 7a/6"
    else tail
  head ++ surcharge ++ shown

/-- Skutecne zaplacene casti pausalnich zaloh a vysledky priznani a obou prehledu. -/
def balanceRows : List (String × (CzLaw.Zdp.PausalniRezim.PaidAdvances → CzLaw.Zdp.PausalniRezim.Balances → Int)) := [
  ("z pausalnich zaloh: dan (r. 86)", fun a _ => a.flatTax),
  ("z pausalnich zaloh: duchodove", fun a _ => a.flatPension),
  ("z pausalnich zaloh: zdravotni", fun a _ => a.flatHealth),
  ("vyporadani: doplatek/preplatek DPFO", fun _ b => b.tax),
  ("vyporadani: doplatek/preplatek duchodove", fun _ b => b.pension),
  ("vyporadani: doplatek/preplatek zdravotni", fun _ b => b.health)]

def advanceLabels : List String :=
  ["zalohy § 38a: posledni znama povinnost", "zalohy § 38a: pocet v dalsim obdobi", "zalohy § 38a: vyse jedne zalohy"]

/-- Zalohy na dalsi zalohove obdobi. Varianta s dani rovnou pausalni dani je neplati a ma pomlcky. -/
def advanceCells (r : Assessment) : List String :=
  match r.advances with
  | some (liability, advances) =>
    [fmt liability, toString advances.length, ((advances.head?.map fun a => fmt a.amount).getD "-")]
  | none => ["-", "-", "-"]

def balanceLabels : List String := ["doplatek/preplatek DPFO (r. 91)", "podat priznani § 38g"]
def settlementLabels : List String := ["zuctovani: provede platce", "zuctovani: posledni platce", "zuctovani: mzdy celkem",
  "zuctovani: dan po vsech slevach", "zuctovani: srazene zalohy", "zuctovani: rozdil na dani", "zuctovani: rocni bonus",
  "zuctovani: vyplacene mesicni bonusy", "zuctovani: rozdil na bonusu", "zuctovani: vyplaceno", "zuctovani: konecna dan po bonusu"]

def settlementCells (r : Assessment) : List String :=
  match r.settlement with
  | none => settlementLabels.map fun _ => "-"
  | some s =>
    let amount (f : CzLaw.Zdp.Mzdy.Settlement → Int) := (s.result.map (fmt ∘ f)).getD "-"
    [if s.obstacles.isEmpty then "ano" else "ne (" ++ ", ".intercalate (s.obstacles.map obstacleLabel) ++ ")",
      (s.payer.map toString).getD "-", fmt s.wage, fmt (s.annual.taxAfterCredits - s.annual.childCredit), fmt s.paid.withheld,
      amount (·.tax), fmt s.annual.annualBonus, fmt s.paid.bonuses, amount (·.bonus), fmt s.payout,
      (r.finalTax.map fmt).getD "-"]

/-- Slevy § 35ba, ktere maji vlastni radek, s podminkou jeho zobrazeni. -/
def creditRows (p : Params) : List (String × (Taxpayer → Bool) × (Taxpayer → Int)) :=
  let label (earlier later : String) := if p.period.year ≤ 2023 then earlier else later
  [(label "sleva na manzela § 35ba" "sleva na manzela § 35bb", (·.personal.claimSpouse), (spouseCredit ·.personal))] ++
    (if p.period.studyAndPreschool then [
      (label "sleva na studenta § 35ba" "sleva na studenta § 35bc", (·.personal.studentMonths != some []), (studentCredit p ·.personal)),
      (label "skolkovne § 35bb" "skolkovne § 35bd", (!·.personal.preschool.isEmpty), (preschoolCredit p ·.personal))] else []) ++
    (if p.period.from2027 then [
      ("sleva na evidenci trzeb § 35be", (·.selfEmployed.firstRegisteredSale), salesRegistrationCredit p)] else [])
def separateLabels : List String := ["samostatny zaklad § 16a", "dan ze samostatneho zakladu § 16a"]
def transitionLabels : List String := ["uprava zakladu § 23/8"]
def propertyLabels (count : Nat) : List String :=
  ["nemovitosti: prijem z prodeje", "nemovitosti: osvobozeny prijem", "nemovitosti: zaklad § 10"]
    ++ (List.range count).map (fun i => s!"nemovitost {i + 1}: osvobozeno od")
def derivativeLabels : List String :=
  ["derivaty: prijmy", "derivaty: vydaje", "derivaty: neuplatnene vydaje", "derivaty: zaklad § 10"]

def Variant.hasDerivatives (v : Variant) : Bool :=
  !v.taxpayer.other.derivatives.isEmpty

def transferKinds : List (String × (Other → Transfers) × Int) :=
  [("CP", Other.securities, securitiesExemptLimit), ("krypto", Other.crypto, cryptoExemptLimit),
   ("podily", Other.interests, 0)]

def transferLabels (kind : String) : List String :=
  ["osvobozeno", "po testu prijmy", "po testu vydaje", "ostatni prijmy", "ostatni vydaje"].map
    fun field => s!"{kind}: {field}"

def creditLabels : List String :=
  ["zapocet § 38f: obecny zaklad", "zapocet § 38f: samostatny zaklad", "zapocet § 38f: nezapocteno"]
def lossLabels (year : Nat) : List String := [s!"ztrata {year}: uplatneno", s!"ztrata {year}: pro dalsi rok"]
def wageLabels (month : Nat) : List String := [s!"mzda {month}: zaloha pred slevami", s!"mzda {month}: zaloha po slevach", s!"mzda {month}: bonus na dite",
  s!"mzda {month}: socialni zamestnance", s!"mzda {month}: zdravotni zaklad", s!"mzda {month}: doplatek zdravotniho",
  s!"mzda {month}: zdravotni zamestnance", s!"mzda {month}: cista mzda",
  s!"mzda {month}: naklad zamestnavatele", s!"mzda {month}: druh dane", s!"mzda {month}: srazka"]
def agreementLabels (payer month : Nat) : List String :=
  ["ucast", "druh dane", "srazka", "zaloha", "bonus", "pojistne", "cista odmena", "naklad"].map fun label => s!"DPP {payer}/{month}: {label}"
def thresholdLabels := ["mzdy: rozhodny prijem DPP", "mzdy: rozhodny prijem DPC"]
def wageTotalLabels : List String := ["mzdy: uhrn zaloh", "mzdy: uhrn bonusu", "mzdy: socialni zamestnance",
  "mzdy: zdravotni zamestnance", "mzdy: uhrn cistych mezd", "mzdy: socialni zamestnavatele", "mzdy: zdravotni zamestnavatele",
  "mzdy: pojistne zamestnavatele", "mzdy: naklad zamestnavatele",
  "mzdy: dan mimo rocni DPFO", "mzdy a DPP: uhrn srazek", "mzdy: socialni zaklady", "mzdy: preplatek", "mzdy: vraceno"]
def premiumDiscountLabels : List String := ["slevy na pojistnem: zamestnanec pred slevou", "slevy na pojistnem: sleva zamestnance",
  "slevy na pojistnem: zamestnanec po sleve", "slevy na pojistnem: mesice slevy zamestnance",
  "slevy na pojistnem: zamestnavatel pred slevou", "slevy na pojistnem: sleva zamestnavatele",
  "slevy na pojistnem: zamestnavatel po sleve", "slevy na pojistnem: mesice slevy zamestnavatele", "slevy na pojistnem: mesice bez slevy"]

/-- Stejny duvod v nekolika mesicich zabere jednu polozku. -/
def premiumDiscountCells (v : Variant) : List String := Id.run do
  if v.employment.claims.isEmpty then return premiumDiscountLabels.map fun _ => "-"
  let sum (f : WageInsurance → Int) := (v.insurance.map f).sum
  let refused := v.insurance.flatMap fun i => (i.discounts.filter (!·.obstacles.isEmpty)).map fun d =>
    ((s!"{discountName d.claim.kind} u platce {d.claim.payer}", d.obstacles.map discountObstacleLabel), i.month)
  let reasons := (refused.map Prod.fst).eraseDups.map fun (who, why) =>
    let months := ((refused.filter (·.1 == (who, why))).map (·.2)).eraseDups
    s!"{who} ({", ".intercalate (months.map (s!"{·}."))}): {", ".intercalate why}"
  let side (after discount : WageInsurance → Int) :=
    let months := ((v.insurance.filter (discount · > 0)).map (·.month)).eraseDups.mergeSort
    [fmt (sum after + sum discount), fmt (sum discount), fmt (sum after),
      if months.isEmpty then "zadny" else ", ".intercalate (months.map (s!"{·}."))]
  return side (·.employeeSocial) (·.employeeDiscount) ++ side (·.companySocial) (·.companyDiscount) ++
    [if reasons.isEmpty then "-" else "; ".intercalate reasons]

private def monthNames (months : List Nat) : String :=
  if months.isEmpty then "zadny" else ", ".intercalate (months.eraseDups.mergeSort.map (s!"{·}."))

/-- § 5a zakona c. 589/1992 Sb.: zaklady podle sazeb a pojistne nad beznou sazbu. -/
def specialWorkLabels : List String := ["zvysena sazba: bezny zaklad", "zvysena sazba: zachranari a hasici",
  "zvysena sazba: prace 4. kategorie", "zvysena sazba: mesice", "zvysena sazba: pojistne navic"]

def specialWorkCells (v : Variant) : List String :=
  if !v.employment.hasSpecial then specialWorkLabels.map fun _ => "-" else
  let sum (f : WageInsurance → Int) := fmt (v.insurance.map f).sum
  let months := (v.insurance.filter fun i => i.bases.rescue + i.bases.hazardous > 0).map (·.month)
  [sum (·.bases.ordinary), sum (·.bases.rescue), sum (·.bases.hazardous), monthNames months,
    sum fun i => i.companySocial + i.companyDiscount - CzLaw.SocialniPojistne.Zamestnanec.employerMonth [i.socialCharged]]

/-- Povinny prispevek podle mesicu, za ktere se plati. -/
def savingsLabels : List String := ["prispevek na sporeni: za rok", "prispevek na sporeni: mesice", "prispevek na sporeni: mesice bez prispevku"]

def savingsCells (v : Variant) : List String := Id.run do
  if v.employment.savingsClaims.isEmpty then return savingsLabels.map fun _ => "-"
  let paid := v.insurance.filter (·.savingsDue > 0)
  let refused := v.insurance.flatMap fun i => (i.savings.toList.filter (!·.obstacles.isEmpty)).map fun s =>
    (s.obstacles.map savingsObstacleLabel, i.month)
  let reasons := (refused.map Prod.fst).eraseDups.map fun why =>
    s!"{monthNames ((refused.filter (·.1 == why)).map (·.2))}: {", ".intercalate why}"
  return [fmt (paid.map (·.savingsDue)).sum, monthNames (paid.map (·.month)),
    if reasons.isEmpty then "-" else "; ".intercalate reasons]

/-- Dvanact zaloh, jejich soucet a vyrovnani se zaplacenymi zalohami pro zdravotni nebo duchodove pojistne. -/
def scheduleLabels (premium : String) : List String :=
  (List.range' 1 12).map (fun m => s!"{premium}: zaloha {m}") ++
    [s!"{premium}: soucet povinnych zaloh", s!"{premium}: doplatek/preplatek"]
def discountLabels : List String := ["duchodove: pred slevou", "duchodove: pomerny zaklad § 14bb", "duchodove: sleva § 14bb"]
def startLabels : List String := ["duchodove: zprosteni zaloh za zahajeni § 14/9"]
def choiceLabels : List String := ["duchodove: prihlaska k ucasti § 10/4", "duchodove: urceny zaklad § 5b/1",
  "duchodove: navic proti povinnemu"]
def obzpLabels : List String := (List.range' 1 12).map (fun m => s!"OBZP: mesic {m}") ++ ["OBZP: rok"]
def agreementTaxLabels := ["DPP: dan mimo rocni DPFO"]
def flowLabels : List String := ["penezni tok po rocni DPFO"]
def netLabels : List String := ["penezni tok po DPFO a pojistnem"]
def paidCashLabels : List String := ["penezni tok pri radne uhrade stejneho pasma"]

/-- Vsechny radky, ktere tabulka umi zobrazit, s jednim zastupcem za mesic, platce, rok ztraty a nemovitost.
Slouzi prehledu, ktere radky porovnava aspon jeden vnejsi pripad. -/
private def annualRowLabels (p : Params) : List String :=
  taxLabels p ++ balanceLabels ++ settlementLabels ++ (creditRows p).map Prod.fst ++ separateLabels ++ advanceLabels ++ transitionLabels ++ propertyLabels 1
    ++ transferKinds.flatMap (transferLabels ·.1) ++ creditLabels ++ lossLabels p2027.year ++ wageLabels 1 ++ agreementLabels 1 1 ++ agreementTaxLabels ++ thresholdLabels ++ wageTotalLabels ++ premiumDiscountLabels ++ specialWorkLabels ++ savingsLabels
    ++ healthLabels p ++ (healthMonthsLabel :: healthRows.map Prod.fst) ++ scheduleLabels "zdravotni" ++ (pensionRows p true).map Prod.fst
    ++ discountLabels ++ startLabels ++ choiceLabels ++ scheduleLabels "duchodove" ++ obzpLabels
    ++ (flatRows p).map Prod.fst ++ balanceRows.map Prod.fst ++ flowLabels ++ netLabels ++ paidCashLabels

/-- Zahrne i radky zaniklych slev a drivejsich sazeb. -/
def allRowLabels : List String := (Params.all.reverse.flatMap annualRowLabels).eraseDups

/-- Radky pojistneho a penezniho toku se zobrazi, jen kdyz je aspon jedna varianta zada.
Varianta bez udaje ma v takovem radku pomlcku. Penezni tok po pojistnem odecita ta pojistna,
o ktera varianta zada. Je-li dan varianty rovna pausalni dani, maji radky bezne DPFO pomlcku
a penezni tok odecita pausalni dan a pausalni pojistna. -/
def tableColumns (p : Params) (vs : List Assessment) (includeZeroAdvances : Bool := false) :
    List String × List (List String) := Id.run do
  let months := (List.range' 1 12).filter fun m => vs.any fun a => a.variant.wages.any (·.month == m)
  let showPayroll := vs.any (!·.variant.insurance.isEmpty)
  let showPremiumDiscounts := vs.any (!·.variant.employment.claims.isEmpty)
  let showSpecialWork := vs.any (·.variant.employment.hasSpecial)
  let showSavings := vs.any (!·.variant.employment.savingsClaims.isEmpty)
  let showThresholds := vs.any (·.variant.employment.person.isSome)
  let wageRows := months.flatMap wageLabels
  let lossYears := (vs.flatMap fun a => a.variant.taxpayer.priorLosses.map (·.year)).eraseDups
  let lossRows := lossYears.flatMap lossLabels
  let groups := ((vs.flatMap fun a => a.variant.agreements.map fun g => (g.payer, g.month))).eraseDups
  let agreementRows := groups.flatMap fun (payer, month) => agreementLabels payer month
  let showObzp := vs.any (·.variant.obzp.isSome)
  let showSeparate := vs.any (·.variant.separateIncome > 0)
  let showSettlement := vs.any (·.settlement.isSome)
  let credits := (creditRows p).filter fun (_, showRow, _) => vs.any (showRow ·.variant.taxpayer)
  let showAdvances := vs.any fun r =>
    r.advances.any (fun a => includeZeroAdvances || !a.2.isEmpty) || !r.variant.foreignGeneral.isEmpty
  let showTransition := vs.any (·.variant.taxpayer.selfEmployed.transition.isSome)
  let mixed := vs.any fun a => a.variant.view.any fun view =>
    view.spec.rules.contains ``Transfers.withTaxable
  let kinds := transferKinds.map fun (name, f, l) =>
    (if mixed && name == "krypto" then "bod 3" else name, f, l)
  let transfers := kinds.filter fun (_, field, _) => vs.any fun a =>
    let s := field a.variant.taxpayer.other
    s.annualTotal.getD s.proceeds > 0 || s.excludedProceeds > 0
  let showDerivatives := vs.any (·.variant.hasDerivatives)
  let showCredit := vs.any (·.credit.isSome)
  let propertyCount := (vs.map (·.variant.properties.length)).foldl max 0
  let showFlow := vs.any (·.variant.flow.isSome)
  let showHealthSchedule := vs.any (·.variant.premiums.healthSchedule.isSome)
  let showHealth := vs.any (·.health.isSome)
  let showPensionSchedule := vs.any (·.variant.premiums.pensionSchedule.isSome)
  let showChoices := vs.any fun r => r.pension.isSome && r.variant.premiums.choices != {}
  let showPension := vs.any (·.pension.isSome)
  let pensionFields := pensionRows p (vs.any fun r => r.pension.any (·.2.mixed.isSome))
  let showDiscount := p.period.year ≥ 2025 && vs.any fun r => r.pension.isSome && r.variant.premiums.retirementMonths.isSome
  let showStart := p.period.year ≥ 2025 && vs.any fun r => r.pension.isSome && r.variant.premiums.startHistory.isSome
  let showFlat := vs.any (·.flat.isSome)
  let showBalances := vs.any (fun v => v.flat.isSome && v.tax.isSome)
  let showNet := showFlow && (showHealth || showPension || showFlat || showObzp || vs.any (!·.variant.insurance.isEmpty))
  let paidCash (r : Assessment) : Option Int := do
    let flow ← r.variant.flow
    let f ← r.variant.flat
    let cost ← (← r.flat).costIfPaidInFull f.chosen
    return flow.receipts - flow.payments - cost - (r.variant.obzp.getD []).sum - r.outsideTax - (r.variant.insurance.map (·.employee)).sum + r.variant.employment.refunded
  let showPaidCash := vs.any fun r => (paidCash r).isSome
  let shown (condition : Bool) (labels : List String) : List String := if condition then labels else []
  let labels := ["Varianta"] ++ taxLabels p ++ balanceLabels ++ shown showSettlement settlementLabels ++ credits.map Prod.fst
    ++ shown showSeparate separateLabels
    ++ shown showAdvances advanceLabels ++ shown showTransition transitionLabels
    ++ shown (propertyCount > 0) (propertyLabels propertyCount)
    ++ transfers.flatMap (transferLabels ·.1) ++ shown showDerivatives derivativeLabels ++ shown showCredit creditLabels
    ++ lossRows ++ wageRows ++ agreementRows ++ shown (!groups.isEmpty) agreementTaxLabels ++ shown showThresholds thresholdLabels ++ shown showPayroll wageTotalLabels
    ++ shown showPremiumDiscounts premiumDiscountLabels ++ shown showSpecialWork specialWorkLabels ++ shown showSavings savingsLabels
    ++ shown showHealth (healthLabels p ++ (healthMonthsLabel :: healthRows.map Prod.fst))
    ++ shown showHealthSchedule (scheduleLabels "zdravotni")
    ++ shown showPension (pensionFields.map Prod.fst)
    ++ shown showDiscount discountLabels ++ shown showStart startLabels ++ shown showChoices choiceLabels
    ++ shown showPensionSchedule (scheduleLabels "duchodove")
    ++ shown showObzp obzpLabels
    ++ shown showFlat ((flatRows p).map Prod.fst)
    ++ shown showBalances (balanceRows.map Prod.fst)
    ++ shown showFlow flowLabels ++ shown showNet netLabels ++ shown showPaidCash paidCashLabels
  let mut columns := #[]
  for (r, i) in vs.zipIdx do
    let v := r.variant
    let flatAmounts := r.flat.bind (·.amounts)
    let values := rows.map fun (_, field) => (r.tax.map (fmtAmount ∘ field)).getD "-"
    let values := if !p.superGross then values else
      let t := { v.taxpayer with employment := v.annualEmployment p }
      [fmt t.employerPremium, fmt (tax16 p (reducedBase t p)), fmtAmount (solidarity p t)] ++ values
    let health := if !showHealth then [] else match r.health with
      | some (months, premium) => toString months :: healthRows.map fun (_, field) => fmtAmount (field premium)
      | none => List.replicate (healthRows.length + 1) "-"
    let health := if showHealth && p.superGross then
      (if r.health.isSome then fmt v.premiums.healthCredit else "-") :: health else health
    let schedule := if !showHealthSchedule then [] else match v.premiums.healthSchedule, r.health with
      | some s, some (_, annual) => s.advances.map fmt ++ [fmt s.advances.sum,
          (s.paid.map fun paid => fmt (CzLaw.ZdravotniPojistne.Osvc.advanceBalance annual.premium (paid + v.premiums.healthCredit))).getD "-"]
      | _, _ => List.replicate 14 "-"
    let pension := if !showPension then [] else match r.pension with
      | some (input, premium) => pensionFields.map fun (_, cell) => cell input premium
      | none => pensionFields.map fun _ => "-"
    let discount := if !showDiscount then [] else match r.pension with
      | some (_, a) => [fmt (a.premium + a.discount), fmtAmount a.retirementBasis, fmt a.discount]
      | none => ["-", "-", "-"]
    let exemption := if !showStart then [] else [match r.pension, v.premiums.startHistory with
      | some _, some h => if h.advanceExempt p v.flat.isSome then "ano" else "ne"
      | _, _ => "-"]
    let choices := if !showChoices then [] else match r.pension with
      | some (year, a) =>
        let c := v.premiums.choices
        let mandatory := CzLaw.SocialniPojistne.Osvc.computeYear p year v.taxpayer v.premiums.startHistory
          v.premiums.employeeBase (v.premiums.retirementMonths.getD 0)
        [if c.enrolled then "ano" else "ne", (c.chosenBase.map fmt).getD "-",
          (mandatory.map fun m => fmt (a.premium - (m.premium - CzLaw.SocialniPojistne.Osvc.pandemicReduction p v.premiums.reliefMain v.premiums.reliefSecondary m.premium))).getD "-"]
      | none => ["-", "-", "-"]
    let pensionSchedule := if !showPensionSchedule then [] else match v.premiums.pensionSchedule, r.pension with
      | some s, some (_, annual) => s.advances.map fmt ++ [fmt s.advances.sum,
          (s.paid.map fun paid => fmt (CzLaw.SocialniPojistne.Osvc.settlement annual.premium paid 0)).getD "-"]
      | _, _ => List.replicate 14 "-"
    let obzp := if !showObzp then [] else match v.obzp with
      | some amounts => (amounts ++ [amounts.sum]).map fmt
      | none => List.replicate 13 "-"
    let flat := if !showFlat then [] else match v.flat, r.flat with
      | some regime, some r => (flatRows p).map fun (_, cell) => cell regime r
      | _, _ => (flatRows p).map fun _ => "-"
    let balances := if !showBalances then [] else match v.flat.bind (·.paid), r.balances with
      | some a, some b => balanceRows.map fun (_, field) => fmt (field a b)
      | _, _ => List.replicate balanceRows.length "-"
    let afterTax := v.flow.bind fun f => match flatAmounts with
      | some a => some (Zdp.PausalniRezim.cashAfterTax f a)
      | none => r.annualTax.map fun tax => f.receipts - f.payments - tax
    let afterTax := afterTax.map (· - r.outsideTax)
    let premiums := match flatAmounts with
      | some a => [a.pension, a.health]
      | none => r.health.toList.map (ZdravotniPojistne.Osvc.Result.premium ∘ Prod.snd) ++
          r.pension.toList.map (SocialniPojistne.Osvc.Result.premium ∘ Prod.snd)
    let premiums := premiums ++ v.obzp.toList.map List.sum ++ v.insurance.map (·.employee)
    let flow := if showFlow then [(afterTax.map fmt).getD "-"] else []
    let net := if !showNet then [] else
      [if premiums.isEmpty then "-" else (afterTax.map fun n => fmt (n - premiums.sum + v.premiums.healthCredit + v.employment.refunded)).getD "-"]
    -- Pri dani rovne pausalni se nic neodecita, ale lhuta ztraty bezi dal.
    let uses := if r.tax.isSome then lossUses p v.taxpayer else applyLosses p.year 0 v.taxpayer.priorLosses
    let lossCells := lossYears.flatMap fun y =>
      match uses.find? (·.year == y) with
      | some u => [if r.tax.isSome then fmtAmount u.used else "-", fmtAmount u.nextYear]
      | none => ["-", "-"]
    let taxKind (separate : Bool) :=
      if !separate then "zaloha" else if p.period.from2027 then "samostatna zaloha" else "srazka"
    let slips := v.insurance.map (v.slip p)
    -- U oddelene dane ve starsim zapisu zachovame radek samotne mzdy. Rozdil
    -- do odvodu platce patri dohode, vcetne zaokrouhleni a vycerpani stropu.
    let separateParts (i : WageInsurance) : Option (MonthlyWage × WageInsurance) := do
      guard (v.employment.person.isNone && i.hasAgreement)
      let w ← v.wages.find? fun w => w.month == i.month && w.payer == i.payer
      guard (!v.agreements.any (w.joint p))
      let (cs, es) := CzLaw.SocialniPojistne.Zamestnanec.month p w.gross i.socialCharged
      let (ch, eh) := CzLaw.ZdravotniPojistne.Zamestnanec.month w.gross
      let health := { i.health with
        base := w.gross + (i.health.base - i.healthBase)
        employer := ch + if w.healthTopUp == .employer then i.health.topUp else 0
        employee := eh + if w.healthTopUp == .employee then i.health.topUp else 0 }
      return (w, { i with
                    companySocial := cs, employeeSocial := es, health,
                    lines := i.lines.filter (·.kind != .dpp) })
    let wageCells := months.flatMap fun m =>
      let is := v.insurance.filter (fun i => i.month == m && i.hasWage)
      let is := is.map fun i => ((separateParts i).map Prod.snd).getD i
      let ss := is.map fun i => if !i.hasAgreement then
          ((v.wages.find? fun w => w.month == m && w.payer == i.payer).map (·.slip p [])).getD ⟨0, 0, 0⟩
        else v.slip p i
      let nets := (is.zip ss).map fun (i, slip) =>
        if i.hasAgreement then v.netPay p i else
          let w := v.wages.find? fun w => w.month == m && w.payer == i.payer
          i.cash - i.employee - slip.advance + slip.bonus - (w.map (·.withheld p)).getD 0
      let ws := v.wages.filter (·.month == m)
      if is.isEmpty then List.replicate (wageLabels m).length "-" else
      [fmt (ss.map (·.gross)).sum, fmt (ss.map (·.advance)).sum, fmt (ss.map (·.bonus)).sum,
        fmt (is.map (·.employeeSocial)).sum, fmt (is.map (·.health.base)).sum, fmt (is.map (·.health.topUp)).sum,
        fmt (is.map (·.health.employee)).sum, fmt nets.sum, fmt (is.map (·.cost)).sum,
        String.intercalate " + " ((ws.map fun w => taxKind (w.separate p)).eraseDups), fmt (ws.map (·.withheld p)).sum]
    let agreementCells := groups.flatMap fun (payer, month) =>
      let pay := v.insurance.find? (fun i => i.payer == some payer && i.month == month)
      match v.agreements.find? (fun g => g.payer == payer && g.month == month), pay with
      | some g, some i =>
        let joint := v.wages.any (·.joint p g)
        [if i.lines.any (fun e => e.kind == .dpp && CzLaw.Zdp.Mzdy.social p (v.insurance.flatMap (·.lines)) e) then "ano" else "ne",
          taxKind (g.finalWithholding p), fmt (g.withheld p)]
          ++ (if joint then ["ve mzde", "ve mzde"] else [fmt (g.slip p).advance, fmt (g.slip p).bonus])
          ++ (match separateParts i with
            | some (w, part) =>
              let s := w.slip p []
              let net := w.gross - part.employee - s.advance + s.bonus - w.withheld p
              [fmt (i.employee - part.employee), fmt (v.netPay p i - net), fmt (i.cost - part.cost)]
            | none => if i.hasWage then List.replicate 3 "ve mzde" else [fmt i.employee, fmt (v.netPay p i), fmt i.cost])
      | _, _ => List.replicate (agreementLabels payer month).length "-"
    let limits := if !showThresholds then [] else if v.employment.person.isSome then
        [fmt (agreementThreshold p), fmt (wageThreshold p)] else ["-", "-"]
    let wageTotals := if !showPayroll then [] else if v.insurance.isEmpty then List.replicate wageTotalLabels.length "-"
      else [fmt (slips.map (·.advance)).sum, fmt (slips.map (·.bonus)).sum,
        fmt (v.insurance.map (·.employeeSocial)).sum, fmt (v.insurance.map (·.health.employee)).sum,
        fmt (v.insurance.map (v.netPay p)).sum, fmt (v.insurance.map (·.companySocial)).sum,
        fmt (v.insurance.map (·.health.employer)).sum, fmt (v.insurance.map (·.company)).sum, fmt (v.insurance.map (·.cost)).sum,
        (r.wageTax.map fmt).getD "-", fmt ((v.wages.map (·.withheld p)).sum + (v.agreements.map (·.withheld p)).sum),
        fmt v.employment.base, fmt (CzLaw.Zdp.Mzdy.overpayment p v.insurance), fmt v.employment.refunded]
    let cells := [s!"{i + 1}. {v.name}"] ++ values ++ [(r.taxBalance.map fmt).getD "-", filingLabel p r]
      ++ (if showSettlement then settlementCells r else [])
      ++ (credits.map fun (_, _, value) => if r.tax.isSome then fmt (value v.taxpayer) else "-")
      ++ (if showSeparate then
      (if r.tax.isSome then [fmt v.separateIncome, fmt (separateTax v.separateIncome)] else ["-", "-"]) else []) ++ (if showAdvances then advanceCells r else [])
      ++ (if showTransition then [if r.tax.isSome && v.taxpayer.selfEmployed.transition.isSome
        then fmt v.taxpayer.selfEmployed.transitionAdjustment else "-"] else [])
      ++ (if propertyCount > 0 then
        let all := (v.properties.map (·.proceeds)).sum
        (if v.properties.isEmpty then ["-", "-", "-"] else
          [fmtAmount all, fmtAmount (all - v.taxpayer.other.property.proceeds), fmtAmount v.taxpayer.other.property.gain])
        ++ (List.range propertyCount).map fun i => match v.properties[i]? with
          | some sale => toString sale.firstExemptDay
          | none => "-"
        else [])
      ++ transfers.flatMap (fun (_, field, limit) => ((field v.taxpayer.other).breakdown limit).map fmtAmount)
      ++ (if !showDerivatives then [] else if !v.hasDerivatives then List.replicate derivativeLabels.length "-" else
        let ds := v.taxpayer.other.derivatives
        [(ds.map (·.proceeds)).sum, (ds.map (·.cost)).sum,
          (ds.map fun d => max (d.cost - d.proceeds) 0).sum, (ds.map (·.gain)).sum].map fmtAmount)
      ++ (if showCredit then match r.credit with
        | some (general, separate, unclaimed) => [fmtAmount general, fmtAmount separate, fmtAmount unclaimed]
        | none => ["-", "-", "-"] else []) ++ lossCells ++ wageCells ++ agreementCells
      ++ (if groups.isEmpty then [] else [(r.agreementTax.map fmt).getD "-"]) ++ limits ++ wageTotals ++ (if showPremiumDiscounts then premiumDiscountCells v else [])
        ++ (if showSpecialWork then specialWorkCells v else []) ++ (if showSavings then savingsCells v else []) ++ health ++ schedule ++ pension ++ discount ++ exemption ++ choices ++ pensionSchedule ++ obzp ++ flat ++ balances ++ flow ++ net
      ++ (if showPaidCash then [((paidCash r).map fmt).getD "-"] else [])
    columns := columns.push cells
  return (labels, columns.toList)

def differenceLabels := ["zaklad varianty", "rozdil odvodu proti zakladu", "rozdil toku proti zakladu"]

def differenceCells (vs : List Assessment) (r : Assessment) : List String :=
  match baseDifference vs r with
    | some (name, total, cash) => [name, fmt total, (cash.map fmt).getD "-"]
    | none => ["-", "-", "-"]

def table (p : Params) (vs : List Assessment) : String := Id.run do
  let (labels, columns) := tableColumns p vs
  let showBase := vs.any (·.variant.base.isSome)
  let labels := labels ++ (if showBase then differenceLabels else [])
  let columns := if !showBase then columns else (columns.zip vs).map fun (cells, r) =>
    cells ++ differenceCells vs r
  let width (cells : List String) := (cells.map displayWidth).foldl max 0
  let mut lines := labels.map (padR (width labels))
  for cells in columns do
    let padded := cells.map (padL (width cells))
    lines := List.zipWith (fun line cell => line ++ " | " ++ cell) lines padded
  return "\n".intercalate lines ++ "\n"

/-- Strojove srovnani potrebuje i nulovy pocet zaloh, ktery se v kratke tabulce nezobrazuje. -/
def Assessment.rowsJson (r : Assessment) (p : Params) : Json :=
  let (keys, columns) := tableColumns p [r] (includeZeroAdvances := true)
  Json.mkObj ((keys.drop 1).zip (((columns.headD []).drop 1).map toJson))

end CzTax
