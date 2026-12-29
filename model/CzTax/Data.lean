import CzTax.Rows

/-! Skupiny pouzitych pravidel, hranice, korekce a vystup JSON. -/

namespace CzTax

open Lean CzLaw.Zdp.Dpfo CzFixes.Formulare.Zdp.Dpfo

/-- Vyber pravidel podle skutecne pouzitych vetvi. Podminky prubehu vyhodnocuje stejny parser a model jako tabulka. -/
def Assessment.groups (r : Assessment) (p : Params) : List String := Id.run do
  let v := r.variant
  let t := v.taxpayer
  let has (o : Json) (key : String) := (o.getObjVal? key).isOk
  let other := (v.input.getObjVal? "ostatni").toOption.getD .null
  let ins := (v.input.getObjVal? "pojistne").toOption.getD .null
  let hasPrefix (prefix_ : String) := (other.getObj?.toOption.map (·.toList)).getD [] |>.any (·.1.startsWith prefix_)
  let successful := r.flat.any (·.amounts.isSome)
  let ordinary := r.tax.isSome
  let business := ordinary && (has v.input "osvc" || v.cooperation || r.pension.isSome || r.health.isSome)
  let sec := hasPrefix "cp" || has other "akcie"
  let crypto := hasPrefix "krypto"
  let mort := t.deductions.mortgageInterest > 0 || t.deductions.legacyInterest > 0
  let secondary := r.pension.any (·.2.decisiveAmount.isSome)
  let mainActivity := r.pension.any fun (year, _) => match year with
    | .single .main _ | .mixed .. => true
    | .single .secondary _ => false
  let reduced := v.premiums.startHistory.any (·.reducedMinimum p)
  let bands := (v.flat.map (·.chosen)).toList ++ (r.flat.bind (·.amounts) |>.map (·.band)).toList
  let activity := CzLaw.Zdp.PausalniRezim.activityForBands v.forIncomeTests
  let bandsAvailable := p.period.year ≥ 2023
  let mostlyCraft := CzLaw.Zdp.PausalniRezim.mostly activity activity.craft
  let mostlyTrade := CzLaw.Zdp.PausalniRezim.mostly activity (activity.craft + activity.trade)
  let credits := (if ordinary then [t.personal] else []) ++ (v.wages.filter (·.signed)).map (·.personal)
    ++ (v.agreements.filter fun g => g.signed && !(v.wages.any fun w => w.samePayer g.payer g.month)).map (·.personal)
  let children := credits.flatMap (·.children)
  let claimed (f : CzLaw.SocialniPojistne.Zamestnanec.Discount → Bool) := v.employment.claims.any (f ·.kind)
  let defaults := [("annual", true), ("estimate", p.assumed.isSome), ("ordinary", ordinary), ("advances", r.advances.isSome), ("ordinary-filing", ordinary && (v.flat.isNone || p.period.year < 2026)), ("employment", t.employment != 0),
    ("annual-premium", p.superGross && t.employment > 0 && has v.input "zamestnani" && !has v.input "povinnePojistne"),
    ("annual-relief", p.superGross && r.health.isSome && v.premiums.healthSchedule.isNone),
    ("personal", ordinary && has v.input "osobni"), ("children", !children.isEmpty),
    ("student", credits.any (·.studentMonths != some [])),
    ("preschool", ordinary && !t.personal.preschool.isEmpty),
    ("sales-registration", ordinary && t.selfEmployed.firstRegisteredSale),
    ("individual-savings", ordinary && (t.deductions.pensionSaving > 0 || t.deductions.lifeInsurance > 0)),
    ("spouse-test", ordinary && t.personal.claimSpouse),
    ("spouse-credit", ordinary && t.personal.claimSpouse && t.personal.spouseIncome ≤ spouseIncomeLimit),
    ("invalidity12", credits.any (·.invalidity == .firstOrSecond)), ("invalidity3", credits.any (·.invalidity == .third)),
    ("ztpp", credits.any (·.ztpp)), ("first-child", children.any (·.order.val == 1)),
    ("second-child", children.any (·.order.val == 2)), ("third-child", children.any (·.order.val >= 3)),
    ("separate", ordinary && v.separateIncome > 0), ("business", business), ("flat-expenses", business && t.selfEmployed.mode == .flat),
    ("actual-expenses", business && t.selfEmployed.mode == .actual), ("rent", ordinary && has v.input "najem"),
    ("flat-rent", ordinary && has v.input "najem" && t.rent.mode == .flat),
    ("capital", has v.input "kapital"), ("securities", sec), ("crypto", crypto && p.period.year ≥ 2025),
    ("crypto-2024", crypto && p.period.year ≤ 2024),
    ("aggregate", (sec && !has other "akcie") || (crypto && !has other "kryptoPrevody")),
    ("shares", has other "akcie"), ("dated-crypto", p.period.year ≥ 2025 && has other "kryptoPrevody"),
    ("interests", has other "podily"), ("derivatives", v.hasDerivatives),
    ("cap2025", p.period == .tax2025 && (sec || crypto || has other "podily")), ("occasional", has other "prilezitostne"),
    ("gifts", has other "prijateDary"), ("gift", ordinary && t.deductions.gifts > 0),
    ("retirement", ordinary && t.deductions.retirement > 0), ("mortgage", ordinary && mort),
    ("mortgage-mixed", ordinary && t.deductions.legacyInterest > 0 && t.deductions.mortgageInterest > 0),
    ("loss", ordinary && !t.priorLosses.isEmpty), ("loss-carry", !ordinary && !t.priorLosses.isEmpty), ("payment", r.taxBalance.isSome),
    ("settlement", r.settlement.isSome), ("settlement-later", v.settlement.any (!·.late.isEmpty)),
    ("settlement-result", r.settlement.any (·.result.isSome)), ("settlement-final", r.settlement.any (!·.files)),
    ("settlement-return", r.settlement.any fun s => s.files && s.result.isSome),
    ("cooperation", v.cooperation), ("flat", v.flat.isSome && bandsAvailable), ("single-flat", v.flat.isSome && !bandsAvailable), ("flat-tax", successful),
    ("band-first", bands.contains .first), ("band-second", bands.contains .second), ("band-third", bands.contains .third),
    ("craft-limit", v.flat.isSome && bandsAvailable && mostlyCraft), ("trade-limit", v.flat.isSome && bandsAvailable && !mostlyCraft && mostlyTrade),
    ("basic-limit", v.flat.isSome && bandsAvailable && !mostlyTrade), ("qualified-second-limit", v.flat.isSome && bandsAvailable && mostlyTrade),
    ("flat-pension", v.flat.isSome), ("flat-health", v.flat.isSome),
    ("flat-paid", successful && (r.flat.bind fun f => v.flat.bind fun x => f.costIfPaidInFull x.chosen).isSome),
    ("failed-flat", v.flat.isSome && ordinary), ("failed-default", v.flat.isSome && ordinary && v.premiums.pension.isNone),
    ("balances", r.balances.isSome), ("health", r.health.isSome), ("health-schedule", v.premiums.healthSchedule.isSome),
    ("pension-schedule", v.premiums.pensionSchedule.isSome),
    ("transition", ordinary && t.selfEmployed.transition.isSome),
    ("foreign-credit", r.credit.isSome), ("property", !v.properties.isEmpty),
    ("employee-insurance", !v.insurance.isEmpty), ("salary", !v.insurance.isEmpty),
    ("employer-discount", claimed (·.isEmployer)), ("employer-relief", claimed (·.isEmployer)),
    ("employee-relief", claimed (!·.isEmployer)),
    ("pensioner-discount", claimed (· == .pensioner)), ("pensioner-relief", claimed (· == .pensioner)),
    ("seasonal-discount", claimed (· == .seasonal)), ("seasonal-relief", claimed (· == .seasonal)),
    ("activity", v.employment.hasSpecial && p.period.year ≥ 2023), ("activity-bases", v.employment.hasSpecial && p.period.year ≥ 2023),
    ("savings", !v.employment.savingsClaims.isEmpty && p.period.year ≥ 2026),
    ("savings-payment", !v.employment.savingsClaims.isEmpty && p.period.year ≥ 2026),
    ("payroll-bases", !v.insurance.isEmpty), ("agreement-limits", v.employment.person.isSome), ("holiday-limit", v.employment.person.isSome && (p.period.from2027 || p.period.year ≤ 2023)),
    ("health-minimum", v.wages.any (·.healthTopUp != .none)),
    ("pension-choices", r.pension.isSome && v.premiums.choices != {}),
    ("pension", r.pension.isSome), ("secondary", secondary), ("mixed", r.pension.any (·.2.mixed.isSome)),
    ("main-minimum", mainActivity && !reduced), ("starter-minimum", mainActivity && reduced),
    ("pension-before-discount", r.pension.isSome && v.premiums.retirementMonths.getD 0 == 0 && !r.pension.any (·.2.mixed.isSome)),
    ("default-worked", r.pension.isSome && ((has ins "duchodoveHlavniMesicu" && !has ins "duchodoveHlavniVykonMesicu")
      || (has ins "duchodoveVedlejsiMesicu" && !has ins "duchodoveVedlejsiVykonMesicu"))),
    ("default-participation", secondary && ((has ins "duchodoveVedlejsiMesicu" && !has ins "duchodoveRozhodneMesicu")
      || (mainActivity && !has ins "duchodoveHlavniRozhodneMesicu"))),
    ("pension-start", p.period.year ≥ 2024 && r.pension.isSome && v.premiums.startHistory.isSome),
    ("pension-exemption", p.period.year ≥ 2025 && r.pension.isSome && v.premiums.startHistory.isSome),
    ("pension-discount", r.pension.isSome && v.premiums.retirementMonths.getD 0 > 0),
    ("obzp", v.obzp.isSome), ("agreements", !v.agreements.isEmpty),
    ("small-wage", v.wages.any (!·.signed)),
    ("agreements-withholding", (!v.agreements.isEmpty || v.wages.any (·.separate p)) && !p.period.from2027),
    ("filing-until-2026", !p.period.from2027), ("filing-from-2027", p.period.from2027),
    ("flat-surcharge", v.flat.any (·.surcharge)),
    ("surcharged-advances", v.flat.any (·.surcharge) && r.advances.isSome),
    ("joint-wage", v.agreements.any fun g => v.wages.any (·.joint p g)),
    ("payroll", !v.wages.isEmpty || v.agreements.any fun g => !(g.finalWithholding p)),
    ("ordinary-flow", ordinary && v.flow.isSome), ("flat-flow", successful && v.flow.isSome),
    ("premium-flow", ordinary && v.flow.isSome && (r.health.isSome || r.pension.isSome || v.obzp.isSome))]
  return (defaults.filter Prod.snd).map Prod.fst

/-- Hranice pro porovnani sousednich vstupu; pravidlo delky drzby i rocni limity poskytuje model. -/
def Assessment.limits (r : Assessment) (p : Params) : Json := Id.run do
  let shares := (r.variant.input.getObjVal? "ostatni" >>= (·.getObjVal? "akcie") >>= Json.getArr?).toOption.getD #[]
  let days := shares.filterMap fun sale => do
    let text ← (sale.getObjVal? "nabyti" >>= Json.getStr?).toOption
    let date ← (Std.Time.PlainDate.fromLeanDateString text).toOption
    return toString (holdingAnniversary date)
  return Json.mkObj [("cennePapiry", toJson securitiesExemptLimit), ("krypto", if p.period.year ≤ 2024 then .null else toJson cryptoExemptLimit),
    ("prilezitostne", toJson (otherIncomeExemptLimit p.period)), ("vyrociAkcii", toJson days),
    ("osvobozeniNemovitosti", toJson (r.variant.properties.map fun sale => toString sale.firstExemptDay)),
    ("hledatUcast", toJson (r.pension.any fun (y, _) => match y with
      | .single .secondary m | .mixed _ m => m.forParticipation > 0
      | _ => false)),
    ("vedlejsiUcast", toJson (r.pension.bind fun (_, v) => v.decisiveAmount.map fun _ =>
      (v.mixed.map (·.secondaryInsured)).getD v.participates))]

/-- Zakonna hranice, kterou varianta meri. Strop je castka, nad kterou se dal nic nezapocte. Mez meni
prekrocenim rezim. Prah prinese vyhodu az svym dosazenim. -/
structure Boundary where
  id : String
  rule : Name
  provision : String
  kind : String
  quantity : Rat
  limit : Rat
  /-- Pole vstupu, jejichz zvyseni velicinu zvysi. -/
  fields : List String := []

def Boundary.met (b : Boundary) : Bool := if b.kind == "prah" then b.limit ≤ b.quantity else b.quantity ≤ b.limit

/-- Hranice z konstant modelu, ktere se tykaji zadane varianty, s velicinou z tehoz vymereni. -/
def Assessment.boundaries (r : Assessment) (p : Params) : List Boundary := Id.run do
  let v := r.variant
  let t := v.taxpayer
  let d := t.deductions
  let present (object : String) (keys : List String) : List String :=
    let o := (v.input.getObjVal? object).toOption.getD .null
    (keys.filter fun key => (o.getObjVal? key).isOk).map fun key => s!"{object}.{key}"
  let business := present "osvc" ["zivnost", "remeslo", "jine", "najemObchodni"]
  let wage := if (v.input.getObjVal? "zamestnani").isOk then ["zamestnani"] else []
  let mut result : List Boundary := []
  if let some f := v.flat then
    let tests := { v.forIncomeTests with employment := t.employment + agreementWages v.agreements false p }
    let activity := CzLaw.Zdp.PausalniRezim.activityForBands tests
    let craft := p.period.year ≥ 2023 && CzLaw.Zdp.PausalniRezim.mostly activity activity.craft
    let trade := p.period.year ≥ 2023 && CzLaw.Zdp.PausalniRezim.mostly activity (activity.craft + activity.trade)
    for band in (f.notified.toList ++ [f.chosen]).eraseDups.mergeSort (·.number ≤ ·.number) do
      let rule := match band with
        | .first => if craft then ``CzLaw.Zdp.PausalniRezim.firstBandCraftLimit
            else if trade then ``CzLaw.Zdp.PausalniRezim.firstBandFlatRateLimit else ``CzLaw.Zdp.PausalniRezim.firstBandLimit
        | .second => if trade then ``CzLaw.Zdp.PausalniRezim.secondBandFlatRateLimit else ``CzLaw.Zdp.PausalniRezim.secondBandLimit
        | .third => ``CzLaw.Zdp.PausalniRezim.thirdBandLimit
      result := result ++ [⟨s!"pasmo{band.number}", rule, if p.period.year < 2023 then "§ 7a odst. 1 písm. a)" else "§ 2a odst. 5", "mez",
        activity.income, CzLaw.Zdp.PausalniRezim.incomeLimit activity band p, business⟩]
    result := result ++ [⟨"pausalniOstatniPrijmy",
      if p.period.year < 2023 then ``CzLaw.Zdp.PausalniRezim.earlierOtherLimit else ``CzLaw.Zdp.PausalniRezim.otherIncomeLimit,
      if p.period.year < 2023 then "§ 7a odst. 1 písm. a)" else "§ 7a odst. 1 písm. b)", "mez",
      otherTaxableIncome tests p - tests.capital.businessInterest, CzLaw.Zdp.PausalniRezim.minorLimit p,
      present "kapital" ["ostatni"] ++ present "najem" ["prijmy"] ++ present "ostatni" ["prilezitostne"]⟩]
  if let some tax := r.tax then
    result := result ++ [⟨"vyssiSazba", ``rateThreshold, if p.superGross then "§ 16a odst. 2" else "§ 16 odst. 1", "mez",
      if p.superGross then v.annualEmployment p + partial7 t else tax.reducedBase, rateThreshold p,
      wage ++ business ++ (if p.superGross then [] else present "najem" ["prijmy"])⟩]
    -- Dan z obecneho zakladu do prijmove meze vynuluje sleva na poplatnika. Mez proto rozhoduje jen u samostatneho.
    if !v.collected p then
      result := result ++ [⟨"nepredepsanaDan", ``unassessedTaxLimit, "§ 38b", "mez",
        tax.taxComputed, unassessedTaxLimit, wage ++ business ++ present "najem" ["prijmy"]⟩]
      if separateTax v.separateIncome > unassessedTaxLimit then
        let (rule, limit) := if p.period.year < 2023 then (``earlierIncomeLimit, earlierIncomeLimit)
          else (``unassessedIncomeLimit, unassessedIncomeLimit)
        result := result ++ [⟨"nepredepsanaDanPrijmy", rule, "§ 38b", "mez",
          taxableIncome { t with employment := v.annualEmployment p } p + v.separateIncome, limit,
          present "samostatnyZaklad" ["zahranicniDividendy"] ++ wage ++ business ++ present "najem" ["prijmy"]⟩]
    if d.gifts > 0 then
      let floor := (tax.taxBase * giftMinPct / 100).floor + 1
      result := result ++ [
        ⟨"daryMinimum", ``giftMinPct, "§ 15 odst. 1", "prah",
          d.gifts, min giftMinAmount floor, ["odpocty.dary"]⟩,
        ⟨"daryStrop", ``Params.giftMaxPct, "§ 15 odst. 1", "strop",
          d.gifts, CzLaw.percent p.giftMaxPct tax.taxBase, ["odpocty.dary"]⟩]
    for (name, value, provision) in [("penze", d.pensionSaving, "§ 15 odst. 5"),
        ("zivotniPojisteni", d.lifeInsurance, "§ 15 odst. 6")] do
      if value > 0 then
        result := result ++ [⟨name, ``individualSavingsCap, provision, "strop", value, individualSavingsCap, [s!"odpocty.{name}"]⟩]
    for (child, i) in t.personal.preschool.zipIdx do
      let shared := child.households > 1 || child.agreedMaximum.isSome
      let entry := s!"osobni.skolkovne[{i}]"
      let detailed := (((v.input.getObjVal? "osobni").bind (·.getObjVal? "skolkovne")).bind (·.getArrVal? i)).bind (·.getObj?) |>.isOk
      result := result ++ [⟨s!"skolkovne{i + 1}", ``preschoolMaximum,
        if p.period.year ≤ 2023 then "§ 35bb odst. 4" else if shared then "§ 35bd odst. 2" else "§ 35bd odst. 1", "strop",
        child.expenses, preschoolMaximum p child, [if detailed then entry ++ ".vydaje" else entry]⟩]
    if d.retirement > 0 then
      result := result ++ [⟨"sporeni", ``retirementCap,
        if p.period.year < 2026 then "§ 15 odst. 5" else "§ 15 odst. 6", "strop",
        d.retirement, retirementCap, ["odpocty.sporeni"]⟩]
    if d.mortgageInterest > 0 then
      result := result ++ [⟨"uroky", ``mortgageInterestCap, "§ 15 odst. 4", "strop",
        d.mortgageInterest, mortgageCap d.mortgageMonths, ["odpocty.uroky"]⟩]
    if d.legacyInterest > 0 then
      let fields := if p.superGross then present "odpocty" ["uroky", "urokyStare"] else ["odpocty.urokyStare"]
      let source := if p.superGross then "§ 15 odst. 4" else "čl. IV zákona č. 386/2020 Sb."
      result := result ++ [⟨"urokyStare", ``legacyMortgageCap, source, "strop",
        d.legacyInterest, mortgageCap d.legacyMonths legacyMortgageCap, fields⟩]
    if t.personal.claimSpouse then
      result := result ++ [⟨"prijemManzela", ``spouseIncomeLimit, if p.period.year ≤ 2023 then "§ 35ba odst. 1 písm. b)" else "§ 35bb odst. 2 písm. b)", "mez",
        t.personal.spouseIncome, spouseIncomeLimit, ["osobni.prijemManzela"]⟩]
    if !t.personal.children.isEmpty then
      let income := { t with employment := v.annualEmployment p }
      result := result ++ [⟨"prijemProBonus", ``bonusIncomeThreshold, "§ 35c odst. 4", "prah",
        bonusIncome income, bonusIncomeThreshold p, wage ++ business⟩]
      -- Bonus aspon 100 Kc zbyde, dokud dan po slevach nepresahne zvyhodneni snizene o tuto castku.
      if tax.childBenefit ≥ bonusMin then
        result := result ++ [⟨"minimalniBonus", ``bonusMin, "§ 35c odst. 3", "mez",
          tax.taxAfterCredits, tax.childBenefit - bonusMin, wage ++ business ++ present "najem" ["prijmy"]⟩]
  let other := (v.input.getObjVal? "ostatni").toOption.getD .null
  let has (key : String) := (other.getObjVal? key).isOk
  let transfers (s : Transfers) := s.annualTotal.getD s.proceeds
  if has "cpPrijmy" || has "cpUhrn" || has "akcie" then
    result := result ++ [⟨"cennePapiry", ``securitiesExemptLimit, if p.period.year ≤ 2023 then "§ 4 odst. 1 písm. w)" else "§ 4 odst. 1 písm. t)", "mez",
      transfers t.other.securities, securitiesExemptLimit, present "ostatni" ["cpPrijmy"]⟩]
  if p.period.year ≥ 2025 && (has "kryptoPrijmy" || has "kryptoUhrn" || has "kryptoPrevody") then
    result := result ++ [⟨"krypto", ``cryptoExemptLimit, "§ 4 odst. 1 písm. zj)", "mez",
      transfers t.other.crypto, cryptoExemptLimit, present "ostatni" ["kryptoPrijmy"]⟩]
  if has "prilezitostne" then
    result := result ++ [⟨"prilezitostne", ``otherIncomeExemptLimit, "§ 10 odst. 3 písm. a)", "mez",
      t.other.occasional, otherIncomeExemptLimit p.period, ["ostatni.prilezitostne"]⟩]
  if let some (_, pension) := r.pension then
    if let some decisive := pension.decisiveAmount then
      result := result ++ [⟨"rozhodnaCastka", ``CzLaw.SocialniPojistne.Osvc.decisiveAmount,
        "§ 10 odst. 2 zákona č. 155/1995 Sb.", "prah",
        (pension.mixed.map (·.secondaryIncome)).getD (partial7 t), decisive, business⟩]
    result := result ++ [⟨"maximalniZaklad", ``CzLaw.SocialniPojistne.Osvc.maximumBase,
      "§ 15a zákona č. 589/1992 Sb.", "strop",
      pension.assessmentBase + v.premiums.employeeBase, CzLaw.SocialniPojistne.Osvc.maximumBase p, business⟩]
  -- MODEL: [limits.turnover] obrat pro DPH odhadujeme prijmy ze samostatne cinnosti za kalendarni rok. Skutecny obrat
  -- podle § 4a zakona c. 235/2004 Sb. pocita uplaty bez dane podle dne uskutecneni plneni, viz prikaz `dph`.
  let own := v.ownIncome.getD t.selfEmployed.income
  if p.period.year ≥ 2025 && own > 0 then
    result := result ++ [⟨"obratDph", ``CzLaw.Dph.Registrace.turnoverLimit, "§ 6 odst. 1 zákona č. 235/2004 Sb.",
      "mez", own, CzLaw.Dph.Registrace.turnoverLimit, business⟩]
  return result

def Boundary.json (b : Boundary) : Json :=
  let reserve := if b.kind == "prah" then b.quantity - b.limit else b.limit - b.quantity
  Json.mkObj [("id", toJson b.id), ("deklarace", toJson (toString b.rule)), ("ustanoveni", toJson b.provision),
    ("druh", toJson b.kind), ("hodnota", amountJson b.quantity), ("mez", amountJson b.limit), ("rezerva", amountJson reserve),
    ("splneno", toJson b.met), ("pole", toJson b.fields)]

def verifiedFor (p : Params) (rule : Rule) : Bool :=
  p.assumed.isNone && rule.periods.contains p.year

def changeJson (p : Params) (c : Change) : Json :=
  Json.mkObj ([("id", toJson c.rule.id), ("radek", toJson c.row), ("presne", exactNumber c.exact),
    ("podleFormulare", exactNumber c.adjusted), ("duvod", toJson c.rule.reason),
    ("doklad", toJson (c.rule.evidence p.year)), ("overenoProObdobi", toJson c.rule.periods),
    ("overeno", toJson (verifiedFor p c.rule))] ++
    c.state.toList.map (("stat", toJson ·)) ++ c.index.toList.map (("polozka", toJson ·)))

/-- Dopad vykladu pred souhrnnym omezenim za staty i po nem, i kdyz ho prekryji slevy. -/
private def Assessment.viewJson (r : Assessment) (p : Params) (view : ViewInput.Record) : Json := Id.run do
  unless view.spec.question == "foreignCredit.rounding" do return view.json
  let v := r.variant
  let detail (kind : String) (liability base : Rat) (ratio : Rat → Rat) (cap : Rat → Rat → Rat) (s : CreditSource) :=
    let f := s.toForeignIncome
    let share := if base ≤ 0 then 0 else ratio ((f.income : Rat) / base)
    Json.mkObj [("stat", toJson s.state), ("zaklad", toJson kind), ("koeficientPct", exactNumber (share * 100)),
      ("ceskyStrop", exactNumber (CzViews.Zdp.Dpfo.ForeignCredit.limit liability base f.income cap)),
      ("uznatelnaDan", exactNumber f.eligibleTax), ("zapocetPredOmezenim", exactNumber (simpleCredit liability base f cap))]
  let sources := r.tax.toList.flatMap fun t =>
    let liability := beforeCredit p { v.taxpayer with employment := v.annualEmployment p }
    v.foreignGeneral.map (detail "obecny" liability t.taxBase (if v.forms then roundedRatio else id) v.generalCap) ++
    v.foreignSeparate.map (detail "samostatny" (separateTax v.separateIncome) v.separateIncome id (v.separateCap p))
  let total := (r.credit.map (fun x => x.1 + x.2.1)).getD 0
  return (view.json.setObjVal! "zapocty" (toJson sources)).setObjVal! "zapocet" (exactNumber total)

def assessmentData (p : Params) (vs : List Assessment) : Json :=
  Json.mkObj ([("korekce", toJson (if vs.any (·.variant.forms) then "formulare" else "zadne"))] ++
    (estimateJson p).toList.map (("odhad", ·)) ++ [("rok", toJson p.year), ("varianty", toJson (vs.map fun r =>
    let base := match baseDifference vs r with
      | some (name, total, cash) => [("zaklad", toJson name),
          ("rozdilProtiZakladu", Json.mkObj [("odvody", toJson total), ("tokPoOdvodech", toJson cash)])]
      | none => []
    Json.mkObj ([("nazev", toJson r.variant.name), ("korekce", toJson (r.variant.changes.map (changeJson p))),
      ("omezeniKorekci", Json.arr #[]), ("castky", r.amounts), ("platby", r.paymentAmounts p),
      ("skupiny", toJson (r.groups p)), ("meze", r.limits p), ("mesicuCinnosti", toJson r.healthActivity),
      ("hranice", toJson ((r.boundaries p).map Boundary.json)),
      ("radky", r.rowsJson p)] ++ r.variant.broker.toList.map (("broker", ·)) ++
      r.variant.view.toList.map (fun v => ("pouziteVyklady", toJson [r.viewJson p v])) ++
      r.settlement.toList.map (("rocniZuctovani", ·.json)) ++
      (if r.variant.insurance.isEmpty then [] else [("prace", r.variant.payrollJson p)]) ++ base)))])

end CzTax
