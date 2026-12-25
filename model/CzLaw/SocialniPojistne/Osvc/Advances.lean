import CzLaw.SocialniPojistne.Osvc.Model
import CzLaw.DanovyRad.Deadlines.Model

/-!
# CzLaw.SocialniPojistne.Osvc.Advances — zalohy podle podaneho prehledu (§ 14)

Mesicni zaloha na duchodove pojistne v bezicim roce: do mesice podani prehledu dosavadni zaloha,
od nasledujiciho mesice zaloha z danoveho zakladu predchoziho roku. V obou obdobich aspon zaloha
z nejnizsiho mesicniho vymerovaciho zakladu.
-/

namespace CzLaw.SocialniPojistne.Osvc

open CzLaw.Zdp.Dpfo

/-- § 14 odst. 2: danovy zaklad podle § 5b odst. 1 za predchozi kalendarni rok a pocet mesicu,
v nichz byla aspon po cast mesice vykonavana samostatna vydelecna cinnost. -/
structure PreviousReport where
  taxBase : Rat
  worked : Nat
  deriving Repr

/-- § 14 odst. 2 a 13: mesicni vymerovaci zaklad je do konce roku 2023 50 %, potom 55 % prumeru danoveho zakladu na mesic vykonu,
zaokrouhleny na cele koruny nahoru. -/
def reportedMonthlyBase (p : Params) (r : PreviousReport) : Int :=
  (percent (baseSharePct p.wageYear) (r.taxBase / (r.worked : Nat))).ceil

/-- § 14 odst. 1, 2, 5 a 6: zaloha za kalendarni mesic. Za mesice po mesici podani prehledu se plati
zaloha z mesicniho vymerovaciho zakladu podle prehledu, do te doby dosavadni zaloha. Do konce roku 2023 plati dosavadni zaloha az do prehledu, nizsi nova zaloha uz v mesici podani. Od roku 2024 zaklad nesmi
klesnout pod nejnizsi mesicni vymerovaci zaklad platny pro dany mesic. -/
-- MODEL: [pension-schedule.report] prehled byl podan v zadanem mesici bezneho roku a dosavadni zalohu prebirame ze vstupu.
-- Bez ni plati do podani prehledu minimalni zaloha. Snizeni zalohy na zadost (§ 14 odst. 4 a 7), zprosteni pri
-- maximu v zamestnani (§ 15a odst. 7) a slevu pracujiciho duchodce v zalohach (§ 14 odst. 1) nepocitame.
-- MODEL: [pension-schedule.months] mesice, za ktere se zaloha plati, prebirame ze vstupu. U vedlejsi cinnosti
-- zaklada povinnost ucast z prijmu predchoziho roku (§ 13a odst. 1), mesice s narokem na davky vylucuje § 14 odst. 8.
def scheduledAdvance (p : Params) (a : Activity) (reduced : Bool) (month : Nat)
    (report : Option (Nat × PreviousReport)) (previous : Int) : Int :=
  -- § 1 odst. 1 zakona c. 136/2020 Sb.
  if p.period == .tax2020 && 3 ≤ month && month ≤ 8 then 0 else
  let minimum := if reduced then monthlyMinimumBase p a true else advanceMinimumBase p a month
  let prior := if p.period.year ≤ 2023 && previous > 0 then previous else max previous (advanceFor minimum)
  match report with
  | some (filed, r) =>
    let next := advanceFor (max (reportedMonthlyBase p r) minimum)
    if filed < month || (p.period.year ≤ 2023 && month == filed && next < prior) then next else prior
  | none => prior

theorem scheduled_advance_2026 :
    reportedMonthlyBase p2026 ⟨600000, 12⟩ = 27500 ∧ reportedMonthlyBase p2026 ⟨300000, 12⟩ = 13750 ∧
    scheduledAdvance p2026 .main false 5 (some (4, ⟨600000, 12⟩)) 7000 = 8030 ∧
    scheduledAdvance p2026 .main false 4 (some (4, ⟨600000, 12⟩)) 7000 = 7000 ∧
    scheduledAdvance p2026 .main false 4 (some (4, ⟨600000, 12⟩)) 0 = 5720 ∧
    scheduledAdvance p2026 .main false 6 (some (4, ⟨300000, 12⟩)) 0 = 5720 ∧
    scheduledAdvance p2026 .main false 7 (some (4, ⟨300000, 12⟩)) 0 = 5005 ∧
    scheduledAdvance p2026 .secondary false 7 (some (4, ⟨300000, 12⟩)) 0 = 4015 := by decide +kernel

attribute [law_rule] PreviousReport reportedMonthlyBase scheduledAdvance

/-- § 1 odst. 2 zakona c. 136/2020 Sb.: snizeni za mesic hlavni a vedlejsi cinnosti. -/
def mainRelief : Int := 2544
def secondaryRelief : Int := 1018

/-- § 1 odst. 2 zakona c. 136/2020 Sb.: mesice vykonu od brezna do srpna. -/
def pandemicReduction (p : Params) (main secondary : Nat) (premium : Int) : Int :=
  if p.period == .tax2020 then min premium (mainRelief * main + secondaryRelief * secondary) else 0

attribute [law_rule] mainRelief secondaryRelief pandemicReduction

theorem relief_2020 :
    pandemicReduction p2020 6 0 31000 = 15264 ∧ pandemicReduction p2020 0 6 0 = 0 ∧
    pandemicReduction p2020 2 4 20000 = 9160 ∧ pandemicReduction p2021 6 0 31000 = 0 := by decide +kernel

/-- § 14a odst. 1 a § 23 odst. 3: zaloha je splatna do posledniho dne mesice, za ktery se plati. -/
-- MODEL: [calendar.start] bez mesice zahajeni cinnosti a mesice prihlasky k ucasti, jejichz zaloha je splatna do konce
-- nasledujiciho mesice.
def advanceDueDay (year : Int) (month : Nat) : DanovyRad.Deadlines.Deadline :=
  .of (DanovyRad.Deadlines.monthDay year month 31)

/-- § 15 odst. 1 a § 23 odst. 2 a 3: prehled se podava do jednoho mesice ode dne uplynuti lhuty pro podani priznani. -/
-- § 23a: bez povinnosti podat priznani plati pevny termin nasledujiciho roku.
def reportDeadline (filing : Std.Time.PlainDate) (noReturn : Bool := false) : DanovyRad.Deadlines.Deadline :=
  .of (if noReturn then DanovyRad.Deadlines.monthDay filing.year.toInt 7 31 else filing.addMonthsClip 1)

/-- § 14a odst. 3, § 14b odst. 1 a § 23 odst. 1 a 3: doplatek je splatny do osmi dnu po dni, kdy byl nebo mel byt podan prehled. -/
-- § 15 odst. 1: po neuspesnem pausalnim rezimu se i drivejsi podani pocita k poslednimu dni lhuty.
def balanceDueDay (report : Std.Time.PlainDate) (failedFlatDeadline : Option Std.Time.PlainDate := none) :
    DanovyRad.Deadlines.Deadline :=
  .of ((failedFlatDeadline.getD report).addDays 8)

/-- Priznani za rok 2026 podane elektronicky ma lhutu do 3. kvetna 2027, prehled do 3. cervna 2027 a doplatek
po podani prehledu v posledni den lhuty do 11. cervna 2027. Zaloha za rijen 2026 je splatna az v pondeli
2. listopadu, protoze 31. rijen je sobota. -/
theorem report_deadline_2026 :
    let report := (reportDeadline (DanovyRad.Deadlines.filingDeadline 2026 4).last).last
    (DanovyRad.Deadlines.ymd report, DanovyRad.Deadlines.ymd (balanceDueDay report).last,
     DanovyRad.Deadlines.ymd (advanceDueDay 2026 10).last) = ((2027, 6, 3), (2027, 6, 11), (2026, 11, 2)) := by
  decide +kernel

attribute [law_rule] advanceDueDay reportDeadline balanceDueDay

end CzLaw.SocialniPojistne.Osvc
