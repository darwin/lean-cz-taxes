import CzLaw.ZdravotniPojistne.Osvc.Model
import CzLaw.DanovyRad.Deadlines.Model

namespace CzLaw.ZdravotniPojistne.Osvc

open CzLaw.Zdp.Dpfo

/-- § 8 odst. 2: posledni prehled a pocet mesicu s vykonem alespon po cast mesice. -/
structure PreviousReport where
  annualBase : Rat
  worked : Nat
  deriving Repr

/-- § 7 odst. 2 a § 8 odst. 1 az 3: povinnost platit zalohu a dolni mez v danem mesici. -/
inductive AdvanceDuty where
  | exempt | fromReport | withMinimum
  deriving DecidableEq

def advanceDuty (p : Params) (minimum starting state secondaryToJob unableToWork : Bool) : AdvanceDuty :=
  if unableToWork then .exempt else
    match p.period with
    | .tax2026 | .tax2027 => if minimum then .withMinimum else .exempt
    | .tax2020 | .tax2021 | .tax2022 | .tax2023 | .tax2024 | .tax2025 =>
      if secondaryToJob || (starting && state) then .exempt
      else if minimum || starting then .withMinimum else .fromReport

/-- § 8 odst. 1 a 2: vyse zalohy z prehledu a pripadneho minima.
-- MODEL: [health-advance.minimum] § 8 odst. 2 vychazi jen z lonskeho vymerovaciho zakladu. Kdyz pro mesic plati minimalni
-- zaklad, pocitame zalohu aspon z letosniho minima, jak ji pozaduji pojistovny (doc/otazky.md, otazka 44). -/
def ordinaryAdvance (p : Params) (minimum : Bool) (report : Option PreviousReport) : Int :=
  if p.period.year ≥ 2026 && !minimum then 0 else
    let mean := report.elim 0 fun r => r.annualBase / (r.worked : Nat)
    (percent ratePct (max (if minimum then minimumBase p 1 else 0) mean)).ceil

/-- § 28c odst. 3 az 6: cast zalohy, ktera se povazuje za zaplacenou. -/
def creditedAdvance (p : Params) (amount : Int) : Int :=
  if p.period == .tax2020 then min amount (ordinaryAdvance p true none) else 0

/-- § 28c odst. 3 az 5: odklad rozdilu do doplatku. -/
def postponed (p : Params) (month : Nat) : Bool :=
  p.period == .tax2020 && 3 ≤ month && month ≤ 8

attribute [law_rule] creditedAdvance postponed

theorem credited_2020 :
    creditedAdvance p2020 1000 = 1000 ∧ creditedAdvance p2020 4000 = 2352 ∧
    creditedAdvance p2021 4000 = 0 := by decide +kernel

/-- § 8 odst. 5: k vyporadani se pouziji skutecne platby na tento rok. -/
def advanceBalance (annual paid : Int) : Int := annual - paid

attribute [law_rule] advanceDuty ordinaryAdvance advanceBalance

/-- § 7 odst. 2: zaloha je splatna do osmeho dne nasledujiciho kalendarniho mesice. -/
-- MODEL: [calendar.health-shift] zakon c. 592/1992 Sb. posun splatnosti ani pocitani lhut neupravuje. Splatnost
-- pripadajici na sobotu, nedeli nebo svatek posouvame podle § 607 obcanskeho zakoniku a mesicni lhutu prehledu
-- pocitame podle jeho § 605 odst. 2.
def advanceDueDay (year : Int) (month : Nat) : DanovyRad.Deadlines.Deadline :=
  .of (DanovyRad.Deadlines.monthDay year (month + 1) 8)

/-- § 24 odst. 2: prehled se predklada do jednoho mesice ode dne uplynuti lhuty pro podani priznani. -/
-- § 24 odst. 2: bez povinnosti podat priznani plati pevny termin nasledujiciho roku.
def reportDeadline (filing : Std.Time.PlainDate) (noReturn : Bool := false) : DanovyRad.Deadlines.Deadline :=
  -- § 28d: zvlastni lhuta pro prehled za rok 2020.
  .of (if filing.year.toInt = 2021 then DanovyRad.Deadlines.monthDay 2021 8 2 else if noReturn then DanovyRad.Deadlines.monthDay filing.year.toInt 4 8 else filing.addMonthsClip 1)

/-- § 24 odst. 2: po neuspesnem pausalnim rezimu se prehled podany pred koncem lhuty bere, jako by prisel v jeji posledni den. Za rok
2021 rozhodovala lhuta pro podani priznani, od roku 2022 lhuta samotneho prehledu. -/
def failedFlatDay (year : Int) (filing report : Std.Time.PlainDate) : Std.Time.PlainDate :=
  if year < 2022 then filing else report

/-- § 24 odst. 2: den, ke kteremu se podany prehled pocita. -/
def countedReport (report : Std.Time.PlainDate) (earliest : Option Std.Time.PlainDate) : Std.Time.PlainDate :=
  match earliest with
  | some day => if report.toEpochDay.val < day.toEpochDay.val then day else report
  | none => report

/-- § 8 odst. 5: doplatek je splatny do 8 dnu po dni, kdy byl nebo mel byt podan prehled. -/
-- § 24 odst. 2: po neuspesnem pausalnim rezimu se drivejsi podani pocita az k zadanemu dni.
def balanceDueDay (report : Std.Time.PlainDate) (earliest : Option Std.Time.PlainDate := none) :
    DanovyRad.Deadlines.Deadline :=
  .of ((countedReport report earliest).addDays 8)

/-- Zaloha za prosinec 2026 je splatna do 8. ledna 2027, zaloha za kveten 2026 az v pondeli 8. cervna 2026
a zaloha za cervenec 2026 v pondeli 10. srpna 2026, protoze 8. srpen je sobota. -/
theorem advance_due_2026 :
    [12, 5, 7].map (fun m => DanovyRad.Deadlines.ymd (advanceDueDay 2026 m).last) =
      [(2027, 1, 8), (2026, 6, 8), (2026, 8, 10)] := by
  decide +kernel

attribute [law_rule] advanceDueDay reportDeadline failedFlatDay countedReport balanceDueDay

end CzLaw.ZdravotniPojistne.Osvc
