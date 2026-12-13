import CzTax.Input

/-! Pojisteni, pausalni rezim, mzdy, dohody a vstup jednoho poplatnika. -/

namespace CzTax

open Lean CzLaw.Zdp.Dpfo CzFixes.Formulare.Zdp.Dpfo
open CzLaw.ZdravotniPojistne.Zamestnanec (TopUpPayer)
open CzLaw.SocialniPojistne.Osvc (ActivityYear ActivityMonths)
open CzLaw (Zdp.PausalniRezim.Band)

/-- Vstup pro jeden druh cinnosti s mesici pro § 5b a § 10. -/
-- MODEL: [pension-counts.worked] bez poctu mesicu vykonu pouzijeme vyssi z poctu pro § 5b a § 10.
def parseActivityMonths (o : InputObj) (baseKey workedKey participationKey : String) :
    Except String (Option ActivityMonths) := do
  if (o.fields.get? baseKey).isNone then
    for key in [workedKey, participationKey] do
      if (o.fields.get? key).isSome then throw s!"{o.path}.{key} vyžaduje {baseKey}"
    return none
  let forBase ← monthsPaid o baseKey
  let forParticipation ← monthsPaid o participationKey forBase
  let worked ← monthsPaid o workedKey (max forBase forParticipation)
  let months : ActivityMonths := { worked, forBase, forParticipation }
  unless months.coversCounts do
    throw s!"{o.path}.{workedKey}: počet měsíců výkonu musí pokrýt měsíce pro § 5b i § 10"
  return some months

/-- Rocni pojistne OSVC, o ktere varianta zada poctem kalendarnich mesicu. Zdravotni pojistne
urcuji mesice, ve kterych pro ni platil minimalni vymerovaci zaklad (§ 3a odst. 3 a 4 zakona
c. 592/1992 Sb.). Duchodove pojistne urcuji mesice hlavni, nebo vedlejsi cinnosti (§ 5b odst. 2
zakona c. 589/1992 Sb.). -/
structure HealthSchedule where
  minimumMonths : Nat
  advances : List Int
  paid : Option Int

def parseHealthSchedule (p : Params) (o : InputObj) (jobMonths : List (Fin 12) := []) : Except String (Option HealthSchedule) := do
  if (o.fields.get? "zdravotniZalohy").isNone then return none
  let a ← o.object "zdravotniZalohy" ["cinnost", "stat", "zamestnaniSMinimem", "jinaVyjimka", "zamestnaniHlavniZdroj", "neschopnost",
    "zahajeni", "dosavadniZaloha", "prehled", "zaplaceno"]
  let active := (← claimMonths a "cinnost" false).getD (List.finRange 12)
  let state := (← claimMonths a "stat" false).getD []
  let job := (← claimMonths a "zamestnaniHlavniZdroj" false).getD []
  let sick := (← claimMonths a "neschopnost" false).getD []
  let exempt := state ++ (← claimMonths a "zamestnaniSMinimem" false).getD jobMonths ++
    (← claimMonths a "jinaVyjimka" false).getD []
  let required := active.filter fun m => !exempt.contains m
  let start ← flag a "zahajeni"
  let previous ← optionalAmount a "dosavadniZaloha"
  let report ← if (a.fields.get? "prehled").isSome then do
    let r ← a.object "prehled" ["mesic", "vymerovaciZaklad", "mesicuVykonu"]
    let since := (← requiredAmount r "mesic").toNat
    let worked := (← requiredAmount r "mesicuVykonu").toNat
    if since < 1 || since > 12 || worked < 1 || worked > 12 then throw s!"{r.path}: neplatné měsíce"
    pure (some (since, (⟨(← requiredAmount r "vymerovaciZaklad"), worked⟩ : CzLaw.ZdravotniPojistne.Osvc.PreviousReport)))
  else pure none
  if start && (report.isSome || previous.isSome) then throw s!"{a.path}: při zahájení není předchozí přehled"
  let advances ← (List.finRange 12).mapM fun m => do
    let advance := CzLaw.ZdravotniPojistne.Osvc.ordinaryAdvance p
    if !active.contains m then return 0
    let duty := CzLaw.ZdravotniPojistne.Osvc.advanceDuty p (required.contains m) start
      (state.contains m) (job.contains m) (sick.contains m)
    if duty == .exempt then return 0
    let minimum := duty == .withMinimum
    if start then return advance minimum none
    if let some (since, r) := report then
      if since ≤ m.val + 1 then return advance minimum (some r)
    let some old := previous | throw s!"{a.path}.dosavadniZaloha je povinná před použitím přehledu"
    return max old (advance minimum none)
  return some { minimumMonths := required.length, advances, paid := ← optionalAmount a "zaplaceno" }

/-- § 14 zakona c. 589/1992 Sb.: povinne mesicni zalohy na duchodove pojistne a skutecne zaplaceny uhrn. -/
structure PensionSchedule where
  advances : List Int
  paid : Option Int

def parsePensionSchedule (p : Params) (o : InputObj) (pension : Option ActivityYear)
    (history : Option CzLaw.SocialniPojistne.Osvc.StartHistory) : Except String (Option PensionSchedule) := do
  if (o.fields.get? "duchodoveZalohy").isNone then return none
  let a ← o.object "duchodoveZalohy" ["mesice", "prehled", "dosavadniZaloha", "zaplaceno"]
  let some (.single activity _) := pension
    | throw s!"{a.path} vyžaduje jeden druh činnosti s počtem měsíců"
  let due := (← claimMonths a "mesice" false).getD (List.finRange 12)
  let previous := (← optionalAmount a "dosavadniZaloha").getD 0
  let report ← if (a.fields.get? "prehled").isSome then do
    let r ← a.object "prehled" ["mesic", "danovyZaklad", "mesicuVykonu"]
    let filed := (← requiredAmount r "mesic").toNat
    let worked := (← requiredAmount r "mesicuVykonu").toNat
    if filed < 1 || filed > 12 || worked < 1 || worked > 12 then throw s!"{r.path}: neplatné měsíce"
    pure (some (filed, (⟨(← requiredAmount r "danovyZaklad"), worked⟩ : CzLaw.SocialniPojistne.Osvc.PreviousReport)))
  else pure none
  let exempt := history.any (·.advanceExempt p false)
  let reduced := history.any (·.reducedMinimum p)
  let advances := (List.finRange 12).map fun m =>
    if exempt || !due.contains m then 0
    else CzLaw.SocialniPojistne.Osvc.scheduledAdvance p activity reduced (m.val + 1) report previous
  return some { advances, paid := ← optionalAmount a "zaplaceno" }

structure Premiums where
  /-- Bez poctu mesicu s minimem se zdravotni pojistne nepocita. -/
  health : Option Nat
  /-- Bez druhu cinnosti a poctu jejich mesicu se duchodove pojistne nepocita. -/
  pension : Option ActivityYear
  startHistory : Option CzLaw.SocialniPojistne.Osvc.StartHistory := none
  employeeBase : Nat := 0
  retirementMonths : Option Nat := none
  healthSchedule : Option HealthSchedule := none
  pensionSchedule : Option PensionSchedule := none
  choices : CzLaw.SocialniPojistne.Osvc.Choices := {}

-- MODEL: [employee-insurance.concurrent] bez udaje ve vstupu odvodime z `mzdyPoMesicich` uhrn vymerovacich zakladu
-- ze zamestnani pro spolecne maximum (§ 15a odst. 6 zakona c. 589/1992 Sb.) a pro rozpis zdravotnich zaloh mesice,
-- ve kterych zaklad vcetne doplatku dosahuje minimalni mzdy (§ 3 odst. 6 a § 3a odst. 3 pism. b) zakona c. 592/1992 Sb.).
def parsePremiums (p : Params) (j : InputObj) (wageBase : Nat := 0) (jobMonths : List (Fin 12) := []) : Except String Premiums := do
  let o ← j.object "pojistne" ["zdravotniMinimumMesicu", "duchodoveHlavniMesicu", "duchodoveVedlejsiMesicu",
    "duchodoveRozhodneMesicu", "duchodoveHlavniRozhodneMesicu", "duchodoveHlavniVykonMesicu",
    "duchodoveVedlejsiVykonMesicu", "zahajeniOsvc", "zakladyZeZamestnani", "starobniDuchodMesicu", "zdravotniZalohy", "duchodoveZalohy", "duchodovaPrihlaska", "duchodovyUrcenyZaklad"]
  let main ← parseActivityMonths o "duchodoveHlavniMesicu" "duchodoveHlavniVykonMesicu" "duchodoveHlavniRozhodneMesicu"
  let secondary ← parseActivityMonths o "duchodoveVedlejsiMesicu" "duchodoveVedlejsiVykonMesicu" "duchodoveRozhodneMesicu"
  let pension ← match main, secondary with
    | some m, some s => do
      if m.worked + s.worked > 12 then throw s!"{o.path}: součet měsíců výkonu hlavní a vedlejší činnosti přesahuje 12"
      if m.worked + s.worked = 0 then throw s!"{o.path}: u obou druhů činnosti chybí měsíce výkonu"
      if m.worked = 0 then pure (some (.single .secondary s))
      else if s.worked = 0 then pure (some (.single .main m))
      else pure (some (.mixed m s))
    | some m, none => pure (some (.single .main m))
    | none, some s => pure (some (.single .secondary s))
    | none, none => pure none
  let health ← if (o.fields.get? "zdravotniMinimumMesicu").isSome then
      some <$> monthsPaid o "zdravotniMinimumMesicu" else pure none
  let startHistory ← if (o.fields.get? "zahajeniOsvc").isSome then do
    let h ← o.object "zahajeniOsvc" ["rok", "posledniPredchoziRok"]
    let start := (← requiredAmount h "rok").toNat
    let previous := (← optionalAmount h "posledniPredchoziRok").map Int.toNat
    if start = 0 || p.year < start || previous.any (fun y => y = 0 || start ≤ y) then
      throw s!"{h.path}: neplatné pořadí roku činnosti"
    pure (some { startYear := start, previousYear := previous })
  else pure none
  let retirementMonths ← if (o.fields.get? "starobniDuchodMesicu").isSome then
    some <$> monthsPaid o "starobniDuchodMesicu" else pure none
  let healthSchedule ← parseHealthSchedule p o jobMonths
  if let some s := healthSchedule then
    if health.any (· != s.minimumMonths) then throw s!"{o.path}.zdravotniMinimumMesicu nesouhlasí s přehledem měsíců"
  let health := health.orElse fun _ => healthSchedule.map (·.minimumMonths)
  let pensionSchedule ← parsePensionSchedule p o pension startHistory
  let choices : CzLaw.SocialniPojistne.Osvc.Choices :=
    { enrolled := ← flag o "duchodovaPrihlaska", chosenBase := ← optionalAmount o "duchodovyUrcenyZaklad" }
  if choices != {} then
    match pension with
    | some (.single ..) => pure ()
    | _ => throw s!"{o.path}: duchodovaPrihlaska a duchodovyUrcenyZaklad vyžadují jeden druh činnosti s počtem měsíců"
  let given ← num o "zakladyZeZamestnani"
  let employeeBase := if (o.fields.get? "zakladyZeZamestnani").isSome then given.toNat else wageBase
  return { health, pension, startHistory, retirementMonths, healthSchedule, pensionSchedule, choices, employeeBase }

/-- § 7a odst. 6 ZDP: zvolene pasmo pro zalohy, pocet mesicu a pripadne pasmo z oznameni za tento rok. -/
structure FlatRegime where
  chosen : Zdp.PausalniRezim.Band
  months : Nat
  notified : Option Zdp.PausalniRezim.Band
  paid : Option CzLaw.Zdp.PausalniRezim.PaidAdvances
  /-- § 2b: poplatnik je po vsechny mesice rezimu prihlasen k prirazce. -/
  surcharge : Bool := false

def parseTaxPayments (a : InputObj) : Except String TaxPayments := do
  let withheld ← num a "srazeneZalohy"
  let refunded ← num a "vracenyPreplatek"
  if refunded > withheld then throw s!"{a.path}.vracenyPreplatek přesahuje sražené zálohy"
  return { withheld, refunded, other := ← num a "ostatniDanoveZalohy", bonuses := ← num a "vyplaceneBonusy" }

def parsePaidAdvances (o : InputObj) : Except String (Option CzLaw.Zdp.PausalniRezim.PaidAdvances) := do
  if (o.fields.get? "zaplaceneZalohy").isNone then return none
  let a ← o.object "zaplaceneZalohy" ["dan", "duchodove", "zdravotni", "srazeneZalohy",
    "ostatniDanoveZalohy", "vyplaceneBonusy", "ostatniDuchodoveZalohy", "ostatniZdravotniZalohy", "vracenyPreplatek"]
  let tax ← parseTaxPayments a
  return some {
    flatTax := ← requiredAmount a "dan", flatPension := ← requiredAmount a "duchodove"
    flatHealth := ← requiredAmount a "zdravotni", withheldTax := tax.withheld, refundedTax := tax.refunded
    otherTax := tax.other, paidBonuses := tax.bonuses
    otherPension := ← num a "ostatniDuchodoveZalohy", otherHealth := ← num a "ostatniZdravotniZalohy" }

def parseFlatRegime (p : Params) (j : InputObj) : Except String (Option FlatRegime) := do
  if (j.fields.get? "pausalniRezim").isNone then return none
  let o ← j.object "pausalniRezim" ["pasmo", "mesicu", "oznamenePasmo", "zaplaceneZalohy", "prirazka"]
  let band (key : String) : Except String Zdp.PausalniRezim.Band := match natValue (o.field key .null) with
    | some 1 => pure Zdp.PausalniRezim.Band.first
    | some 2 => pure .second
    | some 3 => pure .third
    | _ => throw s!"{o.path}.{key} musí být 1, 2 nebo 3"
  let chosen ← band "pasmo"
  let notified ← if (o.fields.get? "oznamenePasmo").isSome then some <$> band "oznamenePasmo" else pure none
  let some months := (natValue (o.field "mesicu" (toJson 12))).filter (fun m => 1 ≤ m && m ≤ 12)
    | throw s!"{o.path}.mesicu musí být počet měsíců 1 až 12"
  let surcharge ← flag o "prirazka"
  if surcharge && !p.period.from2027 then throw s!"{o.path}.prirazka je dostupná od roku 2027"
  if surcharge && chosen != .first then throw s!"{o.path}.prirazka vyžaduje první pásmo"
  return some { chosen, months, notified, paid := ← parsePaidAdvances o, surcharge }

structure MonthlyWage where
  month : Nat
  gross : Int
  healthTopUp : TopUpPayer
  payer : Option Nat
  personal : Personal
  signed : Bool

def MonthlyWage.samePayer (w : MonthlyWage) (payer month : Nat) : Bool :=
  w.month == month && w.payer == some payer

def MonthlyWage.separate (w : MonthlyWage) (p : Params) : Bool := separateWage p w.gross w.signed

def MonthlyWage.withheld (w : MonthlyWage) (p : Params) : Int :=
  if w.separate p then separateWageTax p w.gross else 0

def MonthlyWage.joint (w : MonthlyWage) (p : Params) (g : AgreementMonth) : Bool :=
  w.samePayer g.payer g.month && !w.separate p && !g.finalWithholding p

def MonthlyWage.slip (w : MonthlyWage) (p : Params) (agreements : List AgreementMonth) : Payslip :=
  if w.separate p then ⟨0, 0, 0⟩ else
  match agreements.find? (w.joint p) with
  | some g => g.slipWithWage w.gross w.personal p
  | none => payslip p w.gross w.signed w.personal

/-- Pojistne z jedne mesicni mzdy: cast zamestnavatele a cast zamestnance na socialnim a zdravotnim pojisteni. -/
structure WageInsurance where
  month : Nat
  gross : Int
  companySocial : Int
  employeeSocial : Int
  health : CzLaw.ZdravotniPojistne.Zamestnanec.Contribution

def WageInsurance.employee (w : WageInsurance) : Int := w.employeeSocial + w.health.employee
def WageInsurance.company (w : WageInsurance) : Int := w.companySocial + w.health.employer
def WageInsurance.cost (w : WageInsurance) : Int := w.gross + w.company

/-- § 5 a § 15a zakona c. 589/1992 Sb., § 2 a § 3 zakona c. 592/1992 Sb.: pojistne z mezd v poradi mesicu. -/
-- MODEL: [employee-insurance.scope] pojistne zamestnance pocitame jen z `mzdyPoMesicich` jako u jedineho zamestnavatele
-- v beznem pracovnim pomeru. Doplatek zdravotniho do minima za cely mesic pocitame jen pri zadani platce.
-- Rocni `zamestnani`, dohody, slevy na pojistnem a rozdeleni maxima mezi vice zamestnavatelu nepocitame.
def wageInsurance (p : Params) (wages : List MonthlyWage) : List WageInsurance :=
  let sorted := wages.mergeSort (fun a b => a.month ≤ b.month)
  let social := CzLaw.SocialniPojistne.Zamestnanec.year p (sorted.map (·.gross))
  (sorted.zip social).map fun (w, cs, es) =>
    ⟨w.month, w.gross, cs, es, CzLaw.ZdravotniPojistne.Zamestnanec.withMinimum p w.gross w.healthTopUp⟩

def parseWages (j : InputObj) : Except String (List MonthlyWage) := do
  let some data := j.fields.get? "mzdyPoMesicich" | return []
  if (j.fields.get? "zamestnani").isSome then throw s!"{j.path}: mzdyPoMesicich a zamestnani zadávají stejnou mzdu"
  let .arr entries := data | throw s!"{j.path}.mzdyPoMesicich musí být seznam"
  let mut wages := []
  for (value, i) in entries.toList.zipIdx do
    let a ← inputObj s!"{j.path}.mzdyPoMesicich[{i}]" value
      ["mesic", "hrubaMzda", "osobni", "prohlaseni", "platce", "doplatekZdravotniho"]
    let m ← requiredAmount a "mesic"
    if m < 1 || m > 12 || wages.any (fun (w : MonthlyWage) => w.month = m.toNat) then
      throw s!"{a.path}.mesic musí být jedinečný měsíc 1 až 12"
    let gross ← requiredAmount a "hrubaMzda"
    let healthTopUp ← match a.field "doplatekZdravotniho" (.str "zadny") with
      | .str "zadny" => pure TopUpPayer.none
      | .str "zamestnanec" => pure TopUpPayer.employee
      | .str "zamestnavatel" => pure TopUpPayer.employer
      | _ => throw s!"{a.path}.doplatekZdravotniho musí být zadny, zamestnanec nebo zamestnavatel"
    let signed ← if (a.fields.get? "prohlaseni").isSome then flag a "prohlaseni" else pure true
    let payer := (← optionalAmount a "platce").map Int.toNat
    wages := { month := m.toNat, gross, healthTopUp, payer, signed, personal := ← parsePersonal a true } :: wages
  return wages.reverse

def parseAgreements (j : InputObj) (wages : List MonthlyWage) : Except String (List AgreementMonth) := do
  let .arr entries := j.field "dpp" (.arr #[]) | throw s!"{j.path}.dpp musí být seznam"
  let mut result := []
  for (value, i) in entries.toList.zipIdx do
    let a ← inputObj s!"{j.path}.dpp[{i}]" value ["platce", "mesic", "odmeny", "prohlaseni", "osobni"]
    let payer := (← requiredAmount a "platce").toNat
    let month := (← requiredAmount a "mesic").toNat
    if month < 1 || month > 12 then throw s!"{a.path}.mesic musí být 1 až 12"
    if result.any (fun (g : AgreementMonth) => g.payer == payer && g.month == month) then
      throw s!"{a.path}: všechny odměny jednoho plátce za měsíc patří do jednoho seznamu"
    let wage := wages.find? (fun w => w.samePayer payer month)
    let signed ← if (a.fields.get? "prohlaseni").isSome then flag a "prohlaseni" else pure (wage.any (·.signed))
    if wage.any (fun w => w.signed != signed) then
      throw s!"{a.path}.prohlaseni musí odpovídat prohlášení u mzdy téhož plátce"
    if wage.isSome && (a.fields.get? "osobni").isSome then
      throw s!"{a.path}.osobni: společné měsíční slevy zadejte u mzdy téhož plátce"
    if signed && (result.any (fun (g : AgreementMonth) => g.signed && g.month == month) ||
        wages.any (fun w => w.signed && w.month == month && w.payer != some payer)) then
      throw s!"{a.path}.prohlaseni je již u jiného plátce v tomto měsíci"
    let .arr pay := a.field "odmeny" .null | throw s!"{a.path}.odmeny musí být seznam"
    let earnings ← pay.toList.mapM fun v => do
      let some n := natValue v | throw s!"{a.path}.odmeny musí být v celých nezáporných Kč"
      pure (n : Int)
    result := { payer, month, earnings, signed, personal := ← parsePersonal a true } :: result
  return result.reverse

def parseObzp (p : Params) (j : InputObj) : Except String (Option (List Int)) := do
  if (j.fields.get? "obzp").isNone then return none
  let a ← j.object "obzp" ["trvalyPobyt", "zamestnani", "osvc", "stat"]
  if (a.fields.get? "trvalyPobyt").isNone then throw s!"{a.path}.trvalyPobyt je povinné"
  let resident ← flag a "trvalyPobyt"
  let covered (key : String) : Except String (List (Fin 12)) := do
    let some ms ← claimMonths a key false | throw s!"{a.path}.{key} je povinné i pro prázdný seznam"
    return ms
  let employee ← covered "zamestnani"
  let selfEmployed ← covered "osvc"
  let state ← covered "stat"
  return some ((List.finRange 12).map fun m =>
    CzLaw.ZdravotniPojistne.Obzp.monthlyPremium p resident (employee.contains m) (selfEmployed.contains m) (state.contains m))

/-- Polozka zapoctu vcetne puvodu ve vstupnim seznamu pred rozdelenim podle zakladu. -/
structure CreditSource extends GeneralSource where
  state : String
  index : Nat

structure Variant where
  name : String
  input : Json
  /-- Sloupec zakladni varianty, proti ktere tabulka vypise rozdil. -/
  base : Option Nat := none
  cooperation : Bool := false
  forms : Bool := false
  changes : List Change := []
  separateIncome : Int := 0
  taxpayer : Taxpayer
  flow : Option CashFlow
  premiums : Premiums
  flat : Option FlatRegime
  payments : Option TaxPayments
  wages : List MonthlyWage
  /-- Pojistne z `mzdyPoMesicich`, prazdne pri rocnim udaji `zamestnani`. -/
  insurance : List WageInsurance := []
  agreements : List AgreementMonth
  includeWithholding : Bool
  /-- § 4 odst. 1 pism. a) a b): datovane prodeje nemovitych veci pro vypis dne osvobozeni. -/
  properties : List PropertySale := []
  /-- § 38f: zahranicni prijmy pro prosty zapocet v obecnem a v samostatnem zakladu dane. -/
  foreignGeneral : List CreditSource := []
  foreignSeparate : List CreditSource := []
  obzp : Option (List Int)
  concurrent : Option Bool
  signed : Option Bool

/-- § 6 odst. 4: mzdy a DPP se srazkou nebo samostatnou zalohou zahrnute rocni volbou do priznani. -/
def Variant.includedSeparate (v : Variant) (p : Params) : Int :=
  if v.includeWithholding then
    ((v.wages.filter (·.separate p)).map (·.gross)).sum + agreementWages v.agreements true p - agreementWages v.agreements false p
  else 0

def Variant.annualEmployment (v : Variant) (p : Params) : Int :=
  v.taxpayer.employment + agreementWages v.agreements false p + v.includedSeparate p

/-- § 38a odst. 5: podil zamestnani pro zalohy bez prijmu, ze kterych platce nemel srazet zalohy. -/
def Variant.employmentShare (v : Variant) (p : Params) (t : Taxpayer) : Rat :=
  advanceShare t (withoutAdvanceDuty p (v.includedSeparate p))

/-- § 38g a § 7a: prijmy v samostatnem zakladu zustavaji zdanitelnymi prijmy § 8. -/
def Variant.forIncomeTests (v : Variant) : Taxpayer :=
  { v.taxpayer with capital := { v.taxpayer.capital with other := v.taxpayer.capital.other + v.separateIncome } }

end CzTax
