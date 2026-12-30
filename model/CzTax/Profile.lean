import CzTax.Employment
import CzTax.ViewInput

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
  active : Nat
  minimumMonths : Nat
  credited : Int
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
  let postponed := CzLaw.ZdravotniPojistne.Osvc.postponed p
  let credited := (advances.zipIdx 1 |>.map fun (amount, month) =>
    if postponed month then CzLaw.ZdravotniPojistne.Osvc.creditedAdvance p amount else 0).sum
  let advances := advances.zipIdx 1 |>.map fun (amount, month) => if postponed month then 0 else amount
  return some { active := active.length, minimumMonths := required.length, advances, credited, paid := ← optionalAmount a "zaplaceno" }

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
  reliefMain : Nat := 0
  reliefSecondary : Nat := 0
  healthCredit : Int := 0
  startHistory : Option CzLaw.SocialniPojistne.Osvc.StartHistory := none
  employeeBase : Nat := 0
  retirementMonths : Option Nat := none
  healthSchedule : Option HealthSchedule := none
  pensionSchedule : Option PensionSchedule := none
  choices : CzLaw.SocialniPojistne.Osvc.Choices := {}

-- MODEL: [employee-insurance.concurrent] bez udaje ve vstupu odvodime z rozpisu mezd a dohod uhrn vymerovacich zakladu
-- ze zamestnani pro spolecne maximum (§ 15a odst. 6 zakona c. 589/1992 Sb.) a pro rozpis zdravotnich zaloh mesice,
-- ve kterych zaklad vcetne doplatku dosahuje minimalni mzdy (§ 3 odst. 6 a § 3a odst. 3 pism. b) zakona c. 592/1992 Sb.).
def parsePremiums (p : Params) (j : InputObj) (wageBase : Nat := 0) (jobMonths : List (Fin 12) := []) : Except String Premiums := do
  let o ← j.object "pojistne" ["zdravotniMinimumMesicu", "duchodoveHlavniMesicu", "duchodoveVedlejsiMesicu",
    "ulevaHlavniMesicu", "ulevaVedlejsiMesicu", "ulevaZdravotniMesicu",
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
  let relief (key : String) (months : Nat) : Except String Nat := do
    let value ← optionalAmount o key
    if value.isSome && (!p.superGross || months == 0) then
      throw s!"{o.path}.{key} vyžaduje příslušnou činnost v roce 2020"
    if !p.superGross || months == 0 then return 0
    if months != 12 && value.isNone then throw s!"{o.path}.{key}: zadejte počet měsíců od března do srpna 2020"
    let count := (value.getD 6).toNat
    unless count ≤ min 6 months && months ≤ count + 6 do
      throw s!"{o.path}.{key}: počet měsíců od března do srpna neodpovídá ročnímu počtu"
    return count
  -- MODEL: [pension-2020.relief] podle pokynu CSSZ k r. 23 a 34 kontrolujeme mesice ulevy proti
  -- mesicum po vylouceni celych mesicu s davkou (r. 22), i kdyz cinnost trvala cely rok (r. 21).
  let mainMonths := (main.map (·.forBase)).getD 0
  let secondaryMonths := (secondary.map (·.forBase)).getD 0
  let reliefMain ← relief "ulevaHlavniMesicu" mainMonths
  let reliefSecondary ← relief "ulevaVedlejsiMesicu" secondaryMonths
  if reliefMain + reliefSecondary > 6 || (p.superGross && mainMonths + secondaryMonths > reliefMain + reliefSecondary + 6) then
    throw s!"{o.path}: měsíce hlavní a vedlejší činnosti se překrývají"
  -- MODEL: [health.annual-relief] ve zkracenem vstupu plati minimalni zaloha prave v mesicich s minimem.
  let healthCredit ← if let some schedule := healthSchedule then do
    if (o.fields.get? "ulevaZdravotniMesicu").isSome then
      throw s!"{o.path}.ulevaZdravotniMesicu nahrazuje rozpis zdravotniZalohy"
    pure schedule.credited
  else do
    let count ← relief "ulevaZdravotniMesicu" (health.getD 0)
    pure (CzLaw.ZdravotniPojistne.Osvc.ordinaryAdvance p true none * count)
  return { health, pension, reliefMain, reliefSecondary, healthCredit, startHistory, retirementMonths, healthSchedule, pensionSchedule, choices, employeeBase }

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
  if p.period == .tax2020 then throw s!"{j.path}.pausalniRezim je dostupný od roku 2021"
  let o ← j.object "pausalniRezim" ["pasmo", "mesicu", "oznamenePasmo", "zaplaceneZalohy", "prirazka"]
  let band (key : String) : Except String Zdp.PausalniRezim.Band := match natValue (o.field key .null) with
    | some 1 => pure Zdp.PausalniRezim.Band.first
    | some 2 => pure .second
    | some 3 => pure .third
    | _ => throw s!"{o.path}.{key} musí být 1, 2 nebo 3"
  let chosen ← band "pasmo"
  let notified ← if (o.fields.get? "oznamenePasmo").isSome then some <$> band "oznamenePasmo" else pure none
  if p.period.year < 2023 && (chosen != .first || notified.isSome) then
    throw s!"{o.path}: do roku 2022 zadejte pasmo 1 bez oznamenePasmo"
  let some months := (natValue (o.field "mesicu" (toJson 12))).filter (fun m => 1 ≤ m && m ≤ 12)
    | throw s!"{o.path}.mesicu musí být počet měsíců 1 až 12"
  let surcharge ← flag o "prirazka"
  if surcharge && !p.period.from2027 then throw s!"{o.path}.prirazka je dostupná od roku 2027"
  if surcharge && chosen != .first then throw s!"{o.path}.prirazka vyžaduje první pásmo"
  return some { chosen, months, notified, paid := ← parsePaidAdvances o, surcharge }

def parseObzp (p : Params) (j : InputObj) (work : Employment) : Except String (Option (List Int)) := do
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
    CzLaw.ZdravotniPojistne.Obzp.monthlyPremium p resident (employee.contains m || work.insurance.any (fun i =>
      i.month == m.val + 1 && !i.covered.isEmpty)) (selfEmployed.contains m || work.coverage.any (fun c =>
      c.month == m.val + 1 && c.business)) (state.contains m || work.coverage.any (fun c =>
      c.month == m.val + 1 && !c.state.isEmpty)))

/-- Polozka zapoctu vcetne puvodu ve vstupnim seznamu pred rozdelenim podle zakladu. -/
structure CreditSource extends GeneralSource where
  state : String
  index : Nat

/-- Priznani vedle rocniho zuctovani. -/
inductive ReturnChoice where
  | none | instead | later
  deriving BEq

/-- § 38ch a § 38k odst. 7: co poplatnik dolozil poslednimu platci do 15. unora. -/
structure SettlementRequest where
  requested : Bool
  documents : Bool
  /-- Platci s dodatecnym prohlasenim. -/
  late : List Nat
  filing : ReturnChoice

def parseSettlement (j : InputObj) : Except String (Option SettlementRequest) := do
  if (j.fields.get? "rocniZuctovani").isNone then return none
  let a ← j.object "rocniZuctovani" ["zadost", "doklady", "dodatecneProhlaseni", "priznani"]
  let .arr payers := a.field "dodatecneProhlaseni" (.arr #[]) | throw s!"{a.path}.dodatecneProhlaseni musí být seznam plátců"
  let late ← payers.toList.mapM fun v => do
    let some id := natValue v | throw s!"{a.path}.dodatecneProhlaseni: plátce je nezáporné celé číslo"
    pure id
  if late.eraseDups.length != late.length then throw s!"{a.path}.dodatecneProhlaseni: plátce je uveden dvakrát"
  let filing ← match a.field "priznani" (.str "zadne") with
    | .str "zadne" => pure ReturnChoice.none
    | .str "misto" => pure .instead
    | .str "pozdeji" => pure .later
    | _ => throw s!"{a.path}.priznani musí být zadne, misto nebo pozdeji"
  return some { requested := ← requiredFlag a "zadost", late, filing
                documents := ← if (a.fields.get? "doklady").isSome then flag a "doklady" else pure true }

structure Variant where
  name : String
  /-- Misto zadani poplatnika ve vstupu, u spolupracujici osoby v bloku spoluprace. -/
  path : String
  input : Json
  view : Option ViewInput.Record := none
  broker : Option Json := none
  /-- Sloupec zakladni varianty, proti ktere tabulka vypise rozdil. -/
  base : Option Nat := none
  cooperation : Bool := false
  /-- § 13: prijmy z vlastni cinnosti pred rozdelenim. Obrat podle zakona o DPH spoluprace nedeli. -/
  ownIncome : Option Rat := none
  forms : Bool := false
  changes : List Change := []
  separateIncome : Int := 0
  taxpayer : Taxpayer
  flow : Option CashFlow
  premiums : Premiums
  flat : Option FlatRegime
  payments : Option TaxPayments
  settlement : Option SettlementRequest := none
  employment : Employment
  includeWithholding : Bool
  /-- § 4 odst. 1 pism. a) a b): datovane prodeje nemovitych veci pro vypis dne osvobozeni. -/
  properties : List PropertySale := []
  /-- § 38f: zahranicni prijmy pro prosty zapocet v obecnem a v samostatnem zakladu dane. -/
  foreignGeneral : List CreditSource := []
  foreignSeparate : List CreditSource := []
  obzp : Option (List Int)
  concurrent : Option Bool
  signed : Option Bool

def Variant.wages (v : Variant) := v.employment.wages
def Variant.agreements (v : Variant) := v.employment.agreements
def Variant.insurance (v : Variant) := v.employment.insurance

/-- § 38k odst. 7: poplatnik u platce doplnil prohlaseni po skonceni roku. -/
def Variant.signedLater (v : Variant) (payer : Option Nat) : Bool :=
  payer.any ((v.settlement.map (·.late)).getD []).contains

/-- § 6 odst. 4: mzdy a DPP se srazkou nebo samostatnou zalohou. -/
structure SeparatePay where
  income : Int
  premium : Int
  wageTax : Int
  agreementTax : Int

def SeparatePay.tax (s : SeparatePay) : Int := s.wageTax + s.agreementTax

def Variant.separatePay (v : Variant) (p : Params) (later : Bool) : SeparatePay :=
  let wages := v.wages.filter fun w => w.separate p && v.signedLater w.payer == later
  let agreements := v.agreements.filter fun g => g.finalWithholding p && v.signedLater (some g.payer) == later
  { income := (wages.map (·.gross)).sum + (agreements.map (·.earnings.sum)).sum
    premium := (wages.map (·.employerPremium)).sum + (agreements.map (·.employerPremium)).sum
    wageTax := (wages.map (·.withheld p)).sum, agreementTax := (agreements.map (·.withheld p)).sum }

/-- § 6 odst. 4 a § 38k odst. 7: po dodatecnem prohlaseni patri i tyto prijmy do obecneho zakladu. -/
def Variant.baseEmployment (v : Variant) (p : Params) : Int :=
  v.taxpayer.employment + agreementWages v.agreements false p + (v.separatePay p true).income

/-- § 6 odst. 4: mzdy a DPP se srazkou nebo samostatnou zalohou zahrnute rocni volbou do priznani. -/
def Variant.includedSeparate (v : Variant) (p : Params) : Int :=
  if v.includeWithholding then (v.separatePay p false).income else 0

def Variant.annualEmployment (v : Variant) (p : Params) : Int := v.baseEmployment p + v.includedSeparate p

/-- § 38a odst. 5: podil zamestnani pro zalohy bez prijmu, ze kterych platce nemel srazet zalohy. -/
def Variant.employmentShare (v : Variant) (p : Params) (t : Taxpayer) : Rat :=
  let premium := if v.includeWithholding then (v.separatePay p false).premium else 0
  advanceShare t (withoutAdvanceDuty p (v.includedSeparate p + premium)) p

/-- § 38g a § 7a: prijmy v samostatnem zakladu zustavaji zdanitelnymi prijmy § 8. -/
def Variant.forIncomeTests (v : Variant) : Taxpayer :=
  { v.taxpayer with capital := { v.taxpayer.capital with other := v.taxpayer.capital.other + v.separateIncome } }

end CzTax
