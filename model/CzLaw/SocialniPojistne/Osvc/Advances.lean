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

/-- § 15 odst. 1: po neuspesnem pausalnim rezimu se prehled podany pred koncem lhuty bere, jako by prisel v jeji posledni den. Za rok
2021 rozhodovala lhuta pro podani priznani, od roku 2022 lhuta samotneho prehledu. -/
def failedFlatDay (year : Int) (filing report : Std.Time.PlainDate) : Std.Time.PlainDate :=
  if year < 2022 then filing else report

/-- § 15 odst. 1: den, ke kteremu se podany prehled pocita. -/
def countedReport (report : Std.Time.PlainDate) (earliest : Option Std.Time.PlainDate) : Std.Time.PlainDate :=
  match earliest with
  | some day => if report.toEpochDay.val < day.toEpochDay.val then day else report
  | none => report

/-- § 14a odst. 3, § 14b odst. 1 a § 23 odst. 1 a 3: doplatek je splatny do osmi dnu po dni, kdy byl nebo mel byt podan prehled. -/
-- § 15 odst. 1: po neuspesnem pausalnim rezimu se drivejsi podani pocita az k zadanemu dni.
def balanceDueDay (report : Std.Time.PlainDate) (earliest : Option Std.Time.PlainDate := none) :
    DanovyRad.Deadlines.Deadline :=
  .of ((countedReport report earliest).addDays 8)

/-- Priznani za rok 2026 podane elektronicky ma lhutu do 3. kvetna 2027, prehled do 3. cervna 2027 a doplatek
po podani prehledu v posledni den lhuty do 11. cervna 2027. Zaloha za rijen 2026 je splatna az v pondeli
2. listopadu, protoze 31. rijen je sobota. -/
theorem report_deadline_2026 :
    let report := (reportDeadline (DanovyRad.Deadlines.filingDeadline 2026 4).last).last
    (DanovyRad.Deadlines.ymd report, DanovyRad.Deadlines.ymd (balanceDueDay report).last,
     DanovyRad.Deadlines.ymd (advanceDueDay 2026 10).last) = ((2027, 6, 3), (2027, 6, 11), (2026, 11, 2)) := by
  decide +kernel

open DanovyRad.Deadlines (dayOf ymd) in
/-- § 15 odst. 1: po neuspesnem pausalnim rezimu se drivejsi prehled pocita k poslednimu dni lhuty. Za rok 2021 to byla lhuta
pro priznani, a tak pozdejsi prehled plati ke dni podani. Od roku 2022 rozhoduje lhuta samotneho prehledu. -/
theorem balance_due_after_failed_flat :
    [dayOf 2022 3 10, dayOf 2022 4 15].map (fun d =>
      ymd (balanceDueDay d (some (failedFlatDay 2021 (dayOf 2022 4 1) (dayOf 2022 5 2)))).last) = [(2022, 4, 11), (2022, 4, 25)] ∧
    ymd (balanceDueDay (dayOf 2023 3 10) (some (failedFlatDay 2022 (dayOf 2023 4 3) (dayOf 2023 5 3)))).last = (2023, 5, 11) := by
  decide +kernel

attribute [law_rule] advanceDueDay reportDeadline failedFlatDay countedReport balanceDueDay

/-! ## Vlastnosti zaloh -/

/-- § 14 odst. 1: z vyssiho mesicniho zakladu neni zaloha nikdy nizsi. -/
theorem advanceFor_mono {a b : Int} (h : a ≤ b) : advanceFor a ≤ advanceFor b := by
  have cast : (a : Rat) ≤ b := by exact_mod_cast h
  unfold advanceFor percent ratePct
  exact ceil_mono (by grind)

/-- § 14 odst. 6: prehled zmeni zalohu nejdriv v mesici, ve kterem byl podan. -/
theorem report_leaves_earlier_months (p : Params) (a : Activity) (reduced : Bool) {month filed : Nat} (h : month < filed)
    (r : PreviousReport) (previous : Int) :
    scheduledAdvance p a reduced month (some (filed, r)) previous = scheduledAdvance p a reduced month none previous := by
  have later : ¬ filed < month := by omega
  have other : (month == filed) = false := by simp; omega
  simp [scheduledAdvance, later, other]

/-- § 14 odst. 5 a 6: od roku 2024 neklesne zaloha pod zalohu z nejnizsiho zakladu platneho v danem mesici, a to ani podle
prehledu. -/
theorem advance_at_least_minimum (p : Params) (recent : 2024 ≤ p.period.year) (a : Activity) (month : Nat)
    (report : Option (Nat × PreviousReport)) (previous : Int) :
    minimumAdvance p a month ≤ scheduledAdvance p a false month report previous := by
  have late : ¬ p.period.year ≤ 2023 := by omega
  have pandemic : (p.period == .tax2020) = false := by
    cases h : p.period <;> simp_all <;> first | rfl | (exact absurd recent (by decide))
  unfold scheduledAdvance minimumAdvance
  simp only [pandemic, late, Bool.false_and, decide_false, Bool.false_eq_true, ↓reduceIte, Bool.or_false]
  cases report with
  | none => simp only; omega
  | some pair =>
    obtain ⟨filed, r⟩ := pair
    simp only
    split
    · exact advanceFor_mono (by omega)
    · omega

/-- § 1 zakona c. 136/2020 Sb.: za brezen az srpen 2020 se zaloha neplati. Rocni pojistne se za kazdy z techto mesicu snizi
presne o minimalni zalohu. -/
theorem advances_2020 :
    [2, 3, 8, 9].map (scheduledAdvance p2020 .main false · none 3000) = [3000, 0, 0, 3000] ∧
    [2, 3, 8, 9].map (scheduledAdvance p2020 .secondary false · none 0) = [1018, 0, 0, 1018] ∧
    scheduledAdvance p2021 .main false 5 none 3000 = 3000 ∧
    minimumAdvance p2020 .main 1 = mainRelief ∧ minimumAdvance p2020 .secondary 1 = secondaryRelief := by decide +kernel

/-- § 14 odst. 5: do konce roku 2023 zustala minimalni zaloha z prosince v platnosti az do prehledu, i kdyz minimum v lednu
stouplo. Od roku 2024 plati nove minimum uz od ledna. -/
theorem january_minimum :
    [scheduledAdvance p2023 .main false 1 none 2841, scheduledAdvance p2023 .main false 1 none 0,
     scheduledAdvance p2024 .main false 1 none 2944] = [2841, 2944, 3852] := by
  decide +kernel

/-- § 14 odst. 6: vyssi zaloha podle prehledu plati od mesice po jeho podani. Nizsi platila do konce roku 2023 uz v mesici
podani, od roku 2024 take az od dalsiho. -/
theorem report_month :
    let months (p : Params) (profit : Rat) := [3, 4, 5].map fun month =>
      scheduledAdvance p .main false month (some (4, ⟨profit, 12⟩)) 5000
    months p2023 300000 = [5000, 3650, 3650] ∧ months p2023 600000 = [5000, 5000, 7300] ∧
    months p2024 300000 = [5000, 5000, 4015] ∧ months p2024 600000 = [5000, 5000, 8030] := by decide +kernel

/-- § 14 odst. 2, 5 a 13: prumer pripada jen na mesice vykonu a zaokrouhli se nahoru. Pri zahajeni cinnosti staci minimum
25 % prumerne mzdy. -/
theorem reported_base_examples :
    [reportedMonthlyBase p2026 ⟨100000, 3⟩, reportedMonthlyBase p2023 ⟨100000, 3⟩] = [18334, 16667] ∧
    [true, false].map (scheduledAdvance p2026 .main · 8 none 0) = [3575, 5005] := by decide +kernel

/-- § 15 odst. 1, § 23 a § 23a: bez povinnosti podat priznani se prehled podava do konce cervence, jinak do mesice po lhute
pro priznani. Z 31. ledna vyjde posledni den unora. -/
theorem report_deadlines :
    let day (d : DanovyRad.Deadlines.Deadline) := (DanovyRad.Deadlines.ymd d.nominal, DanovyRad.Deadlines.ymd d.last)
    let on (y : Int) (m : Std.Time.Month.Ordinal) (d : Std.Time.Day.Ordinal) := DanovyRad.Deadlines.dayOf y m d
    day (reportDeadline (on 2027 5 3) true) = ((2027, 7, 31), (2027, 8, 2)) ∧
    day (reportDeadline (on 2026 5 4)) = ((2026, 6, 4), (2026, 6, 4)) ∧
    day (reportDeadline (on 2027 1 31)) = ((2027, 2, 28), (2027, 3, 1)) := by decide +kernel

end CzLaw.SocialniPojistne.Osvc
