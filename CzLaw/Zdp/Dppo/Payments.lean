import CzLaw.Zdp.Dppo.Model

/-! Podily uvnitr skupiny a postupne cerpani penez ze sverenskeho fondu. -/

namespace CzLaw.Zdp.Dppo

open Std.Time

/-- § 19 odst. 3 pism. b) a c) ZDP, procenta zakladniho kapitalu. -/
def minimumParticipation : Int := 10

/-- § 19 odst. 3 a 4 ZDP, nepretrzita drzba od dne dosazeni pozadovane ucasti. -/
def holdingAnniversary (since : PlainDate) : PlainDate := since.addMonthsClip 12

inductive Relief where
  | exempt | conditional | taxable | unknown | breached
  deriving BEq, Inhabited

/-- § 19 odst. 1 pism. ze), odst. 2 az 4, 6, 9 a 11 ZDP.
-- MODEL: [holding.domestic] stala prima ucast, bezna ceska s.r.o., prijemce je ceska s.r.o.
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

/-- § 21c odst. 1 ZDP. Cast plneni ze zisku pred cerpanim ostatniho majetku. -/
def trustProfit (balance payment : Nat) : Nat := min balance payment

theorem trust_conservation (balance payment : Nat) :
    trustProfit balance payment + (payment - trustProfit balance payment) = payment ∧
    balance - trustProfit balance payment + trustProfit balance payment = balance := by
  unfold trustProfit
  omega

/-- § 8 odst. 1 pism. i), § 36 odst. 2 pism. a) a odst. 3 ZDP, ceska fyzicka osoba. -/
def trustWithholding (profit : Nat) : Int := dividendWithholding profit

/-- § 10 odst. 3 pism. c) body 1 a 3 ZDP.
-- MODEL: [trust.origin] jeden dolozeny penezi tvoreny vklad za zivota. Overujeme jen vlastni
-- vklad a primou vazbu rodic-dite. Jine vztahy vyzaduji dalsi posouzeni. -/
def trustFree (owner recipient : String) (parents ofOwner : List String) : Bool :=
  owner == recipient || parents.contains owner || ofOwner.contains recipient

/-- § 1454 obcanskeho zakoniku. Spolecne jednani dokladaji spravci. -/
def validManagers (founder : String) (beneficiaries managers : List String) (joint : Bool) : Bool :=
  let interested := fun id => id == founder || beneficiaries.contains id
  !managers.any interested || (joint && managers.any (!interested ·))

attribute [law_rule] minimumParticipation holdingAnniversary parentRelief indirectRate holdingCosts
  withholdingDay trustProfit trustWithholding trustFree validManagers

end CzLaw.Zdp.Dppo
