import CzLaw.Zdp.Dpfo.TaxBase

/-!
# CzLaw.Zdp.Dpfo.Credits — slevy na dani a danove zvyhodneni
-/

namespace CzLaw.Zdp.Dpfo

/-- § 35ba odst. 3 a § 35c odst. 10: za kazdy mesic naroku prislusi jedna dvanactina. -/
def prorate (amount : Int) (months : ClaimMonths) : Int :=
  match months with
  | none => amount
  | some ms => amount / 12 * (ms.eraseDups.length : Int)

attribute [law_rule] prorate

/-! ## Slevy podle § 35ba -/

/-- § 35ba odst. 1 pism. b), od roku 2024 § 35bb odst. 1 a 2: narok a vyse slevy na manzela. -/
def spouseCredit (x : Personal) : Int :=
  if x.claimSpouse ∧ x.spouseIncome ≤ spouseIncomeLimit then
    prorate (if x.spouseZtpp then 2 * creditSpouse else creditSpouse) x.spouseMonths
  else 0

/-- § 35ba odst. 1 pism. f) a odst. 3, od roku 2027 i § 35bc: sleva na studenta za mesice studia. -/
def studentCredit (p : Params) (x : Personal) : Int :=
  if p.period.studyAndPreschool then prorate creditStudent x.studentMonths else 0

/-- § 35bd odst. 1 a 2: nejvyssi sleva poplatnika na jedno dite. Zije-li dite ve vice domacnostech, vydeli se minimalni
mzda jejich poctem a zaokrouhli na cele Kc dolu, nebo plati pisemna dohoda. Do konce roku 2023 podle § 35bb odst. 4 vzdy
cela minimalni mzda. -/
-- MODEL: [preschool.agreement] ze dohodnute castky vsech poplatniku daji dohromady minimalni mzdu, potvrzuje vstup.
def preschoolMaximum (p : Params) (x : PreschoolPlacement) : Int :=
  if p.period.from2027 then
    match x.agreedMaximum with
    | some amount => min amount p.minimumWage
    | none => p.minimumWage / x.households
  else p.minimumWage

/-- § 35ba odst. 1 pism. g), § 35bd od roku 2027 a § 35bb do konce roku 2023: sleva se omezi za kazde dite zvlast. -/
def preschoolCredit (p : Params) (x : Personal) : Int :=
  if p.period.studyAndPreschool then (x.preschool.map fun c => min (pos c.expenses) (preschoolMaximum p c)).sum else 0

/-- § 35ba odst. 1 pism. c) a d) a odst. 3: sleva na invaliditu za mesice, na jejichz pocatku byl duchod priznan.
-- MODEL: [personal.invalidity] za jeden rok pocitame jediny stupen. Pri zmene mezi druhym a tretim stupnem behem roku by
-- kazda cast roku mela vlastni castku. -/
def invalidityCredit (x : Personal) : Int :=
  match x.invalidity with
  | .none => 0
  | .firstOrSecond => prorate creditInvalidity12 x.invalidityMonths
  | .third => prorate creditInvalidity3 x.invalidityMonths

/-- § 35ba odst. 1 pism. e) a odst. 3: sleva na drzitele prukazu ZTP/P. -/
def ztppCredit (x : Personal) : Int := if x.ztpp then prorate creditZtpp x.ztppMonths else 0

/-- § 35ba odst. 1 pism. a) az g): slevy podle osobnich pomeru. Na prijmech poplatnika nezavisi. -/
def personalCredits (x : Personal) (p : Params := p2026) : Int :=
  taxpayerCredit p + spouseCredit x + invalidityCredit x + ztppCredit x + studentCredit p x + preschoolCredit p x

/-- § 35ba odst. 1 pism. h) a § 35be od roku 2027: o co 15 % dilciho zakladu § 7 presahuje zakladni slevu na poplatnika,
nejvyse 5 000 Kc. -/
-- MODEL: [sales-registration.rounding] zaokrouhleni slevy zakon neurcuje. Cele Kc dolu daji stejnou dan jako presna sleva
-- a dan zaokrouhlena az nakonec nahoru podle § 146 danoveho radu, viz `sales_registration_rounding`.
def salesRegistrationCredit (p : Params) (t : Taxpayer) : Int :=
  if p.period.from2027 && t.selfEmployed.firstRegisteredSale then
    min creditSalesRegistration (pos (percent salesRegistrationPct (partial7 t) - taxpayerCredit p).floor)
  else 0

/-- § 35ba odst. 1: soucet slev na dani. -/
def credits35ba (p : Params) (t : Taxpayer) : Int := personalCredits t.personal p + salesRegistrationCredit p t

attribute [law_rule] spouseCredit studentCredit preschoolMaximum preschoolCredit invalidityCredit
  ztppCredit personalCredits salesRegistrationCredit credits35ba

/-! ## Danove zvyhodneni a bonus podle § 35c -/

/-- § 35c odst. 1 a 7: castka zvyhodneni na dite podle poradi v domacnosti (1 = prvni). -/
def childAmount (c : Child) (earlier : Bool := false) : Int :=
  let a := if c.order.val = 1 then childFirst else
    if c.order.val = 2 then (if earlier then earlierSecond else childSecond)
    else (if earlier then earlierThird else childThird)
  if c.ztpp then 2 * a else a

/-- § 35c odst. 1 a 7: soucet naroku podle poradi a ZTP/P. -/
def childrenBenefit (children : List Child) (earlier : Bool := false) : Int :=
  (children.map fun c => prorate (childAmount c earlier) c.months).sum

/-- § 35c odst. 1: celkove zvyhodneni poplatnika. -/
def childBenefit (x : Personal) (earlier : Bool := false) : Int := childrenBenefit x.children earlier

/-- Prijmy rozhodne pro narok na danovy bonus (§ 35c odst. 4).
-- MODEL: [children.income] "prijem podle § 6 nebo 7" chapeme jako soucet prijmu z obou paragrafu.
Vstup je po vylouceni osvobozenych, vyjmutych a konecne srazkove zdanenych prijmu. -/
def bonusIncome (t : Taxpayer) : Rat := (pos t.employment : Rat) + max t.selfEmployed.income 0

/-- § 35c odst. 3: rocni omezeni se naposledy pouzilo za rok 2020. -/
def cappedBonus (p : Params) (raw : Int) : Int :=
  if p.superGross then min raw annualBonusMaximum else raw

attribute [law_rule] childAmount childrenBenefit childBenefit bonusIncome cappedBonus

end CzLaw.Zdp.Dpfo
