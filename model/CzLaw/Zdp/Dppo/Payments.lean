import CzLaw.Zdp.Dppo.Model
import CzLaw.Zdp.Dpfo.ForeignCredit

/-! Podily uvnitr skupiny a postupne cerpani penez ze sverenskeho fondu. -/

namespace CzLaw.Zdp.Dppo

open Std.Time

/-- § 19 odst. 3 pism. b) a c) ZDP, procenta zakladniho kapitalu. -/
def minimumParticipation : Int := 10

/-- § 19 odst. 3 a 4 ZDP, nepretrzita drzba od dne dosazeni pozadovane ucasti. -/
def holdingAnniversary (since : PlainDate) : PlainDate := since.addMonthsClip 12

inductive Relief where
  | exempt | conditional | taxable | unknown | breached
  deriving DecidableEq, Inhabited

/-- § 19 odst. 1 pism. ze), odst. 2 az 4, 6, 9 a 11 ZDP.
-- MODEL: [holding.domestic] prima ucast k rozhodnemu dni, bezna ceska s.r.o., prijemce je ceska s.r.o.
-- nebo sverensky fond. Skutecne vlastnictvi a ostatni podminky prebirame z podkladu.
-- Budouci splneni nelze predpokladat. Vcasne uplatneni je vyslovna volba platce. -/
def parentRelief (capital : Option Int) (since recordDay : Option PlainDate)
    (eligible : Option Bool) (early : Bool) (completed : Option Bool) : Relief := Id.run do
  if capital.any (· < minimumParticipation) || eligible == some false then return .taxable
  let some start := since | return .unknown
  let some day := recordDay | return .unknown
  if capital.isNone || eligible.isNone then return .unknown
  if (holdingAnniversary start).toEpochDay.val ≤ day.toEpochDay.val then return .exempt
  if !early then return .taxable
  return match completed with
    | some true => .exempt
    | some false => .breached
    | none => .conditional

/-- Doplneni chybejiciho udaje. Udaj, ktery uz zname, zustava stejny. -/
def Fills {α : Type} (known filled : Option α) : Prop := known = none ∨ filled = known

/-- Jakmile je osvobozeni rozhodnute, doplneni chybejicich udaju vysledek nezmeni.
Zmenit se smi jen `unknown` (chybi podklady) a `conditional` (ceka se na splneni doby drzby). -/
theorem parentRelief_settled {capital capital' : Option Int} {since since' recordDay recordDay' : Option PlainDate}
    {eligible eligible' completed completed' : Option Bool} (early : Bool)
    (hc : Fills capital capital') (hs : Fills since since') (hd : Fills recordDay recordDay')
    (he : Fills eligible eligible') (hf : Fills completed completed')
    (known : parentRelief capital since recordDay eligible early completed ≠ .unknown)
    (settled : parentRelief capital since recordDay eligible early completed ≠ .conditional) :
    parentRelief capital' since' recordDay' eligible' early completed' =
      parentRelief capital since recordDay eligible early completed := by
  unfold Fills at *
  cases capital <;> cases since <;> cases recordDay <;> cases eligible <;> cases completed <;>
    simp_all [parentRelief, Id.run, pure] <;> grind

/-- § 25 odst. 1 pism. zk) ZDP, procenta prijatych podilu. -/
def indirectRate : Int := 5

/-- § 25 odst. 1 pism. zk) ZDP. Prokazana nizsi rezie nahradi pausal. -/
def holdingCosts (income direct : Int) (proven : Option Int) : Rat :=
  let limit := (income : Rat) * indirectRate / 100
  direct + min limit ((proven.map fun n => (n : Rat)).getD limit)

/-- § 38d odst. 2 ZDP, jeden podil v s.r.o. bez cenneho papiru. -/
def withholdingDay (approved decided paid : PlainDate) : PlainDate :=
  let start := if approved.toEpochDay.val ≤ decided.toEpochDay.val then decided else approved
  let last := (PlainDate.ofYearMonthDayClip start.year start.month 1 |>.addMonthsClip 4).addDays (-1)
  if paid.toEpochDay.val ≤ last.toEpochDay.val then paid else last

/-- § 38d odst. 3 ZDP a § 33 odst. 4 danoveho radu. Bez priznani behem obdobi. -/
def remittanceDue (day : PlainDate) : PlainDate :=
  DanovyRad.Deadlines.lastDay ((PlainDate.ofYearMonthDayClip day.year day.month 1 |>.addMonthsClip 2).addDays (-1))

/-- § 38s a § 36 odst. 3 ZDP. U cele vyplacene castky v Kc zaokrouhlime zaklad dolu.
-- MODEL: [holding.gross] bez dodatecne srazky, jedna tuzemska vyplata bez cenneho papiru. -/
def restoredBase (paid : Int) : Int := pos paid * 100 / (100 - dividendRate)

/-- § 17 odst. 1 pism. f), § 20b odst. 1, § 23 odst. 4, § 38f odst. 2 a 8 ZDP.
-- MODEL: [holding.foreign] vstup doklada osvobozeni nebo samostatny zaklad, smluvni sazbu
-- a zaplacenou dan. Pro samostatny zaklad bez souvisejicich vydaju pocitame prosty zapocet po statech. -/
def linkedAssessment (period : Dpfo.Period) (profit : Int) (policy : Policy) (excluded : Int) (costs : Rat)
    (foreign : List Dpfo.ForeignIncome) : Assessment × Rat :=
  let separate := (foreign.map (·.income)).sum
  let r := assess profit { policy with
    adjustment := policy.adjustment + costs - excluded
    separate := policy.separate + separate } period
  let credit := Dpfo.foreignCredit r.separate (policy.separate + separate) foreign
  let due := ((r.separate : Rat) - credit).ceil
  ({ r with separate := due, tax := r.ordinary + due }, credit)

/-- § 21c odst. 1 ZDP. Cast plneni ze zisku pred cerpanim ostatniho majetku. -/
def trustProfit (balance payment : Nat) : Nat := min balance payment

theorem trust_conservation (balance payment : Nat) :
    trustProfit balance payment + (payment - trustProfit balance payment) = payment ∧
    balance - trustProfit balance payment + trustProfit balance payment = balance := by
  unfold trustProfit
  omega

/-- § 8 odst. 1 pism. i), § 36 odst. 2 pism. a) a odst. 3 ZDP, ceska fyzicka osoba. -/
def trustWithholding (profit : Nat) : Int := dividendWithholding profit

/-- § 4a pism. b) a § 10 odst. 3 pism. c) body 1 az 3 ZDP.
-- MODEL: [trust.origin] kazdou cast majetku sledujeme k dolozenemu vkladateli.
-- Dalsi pribuzenske vztahy a peci ve spolecne domacnosti doklada uzivatel. -/
def trustFree (owner recipient : String) (parents ofOwner : List String)
    (death relative household : Bool) : Bool :=
  death || owner == recipient || parents.contains owner || ofOwner.contains recipient || relative || household

/-- § 1454 obcanskeho zakoniku. Spolecne jednani dokladaji spravci. -/
def validManagers (founder : String) (beneficiaries managers : List String) (joint : Bool) : Bool :=
  let interested := fun id => id == founder || beneficiaries.contains id
  !managers.any interested || (joint && managers.any (!interested ·))

attribute [law_rule] minimumParticipation holdingAnniversary parentRelief indirectRate holdingCosts
  remittanceDue restoredBase linkedAssessment withholdingDay trustProfit trustWithholding trustFree validManagers

end CzLaw.Zdp.Dppo
