import CzLaw.Zdp.Dpfo.Agreements
import CzLaw.SocialniPojistne.Zamestnanec.Activities
import CzLaw.SocialniPojistne.Zamestnanec.Discounts
import CzLaw.SporeniNaStari.PovinnyPrispevek.Model
import CzLaw.ZdravotniPojistne.Zamestnanec.Model

namespace CzLaw.Zdp.Mzdy

open Dpfo
open ZdravotniPojistne.Zamestnanec (Contribution TopUpPayer)
open SocialniPojistne.Zamestnanec (Activity ActivityHours Bases DiscountClaim DiscountObstacle Hours Position)
open SporeniNaStari.PovinnyPrispevek (Shift)

inductive Kind where
  | regular | dpp | dpc
  deriving BEq

/-- Povinny prispevek na sporeni (`mandatorySavings`) stoji zvlast. Osvobozeni ma spolecne s dobrovolnym, naklad
zamestnavatele ale patri do mesice, za ktery povinnost vznikla. -/
inductive Item where
  | salary | reward | sickness | severance | taxableBenefit | medical | leisure | savings | mandatorySavings
  deriving BEq

structure Component where
  kind : Item
  value : Int
  entitlement : Int := 0

/-- § 6 odst. 9 pism. m) ZDP: spolecny rocni limit prispevku zamestnavatele. -/
def savingsLimit : Int := 50000

/-- § 6 odst. 9 pism. d) bod 1 do konce roku 2023 a bod 3 od roku 2027: rekreace a zajezdy. -/
def holidayLimit : Int := 20000

/-- § 6 odst. 9 pism. d), m) a p) ZDP. Narok na zakonnou nahradu je vstupem.
-- MODEL: [employment.benefits] cerpani vedeme po zamestnavatelich, od ledna vcetne vsech drivejsich plneni.
-- Oceneni a splneni podminek osvobozeni doklada uzivatel. -/
def exempt (p : Params) (c : Component) (used : Int) : Rat :=
  if p.period.year ≤ 2023 && c.kind == .medical then c.value else
  let limit : Rat := match c.kind with
    | .sickness => c.entitlement
    | .medical => if p.period == .tax2024 then (p.averageWage : Rat) / 2 else p.averageWage
    | .leisure => if p.period.year ≤ 2023 || p.period.from2027 then holidayLimit else (p.averageWage : Rat) / 2
    | .savings | .mandatorySavings => savingsLimit
    | _ => 0
  min (c.value : Rat) (max 0 (limit - if c.kind == .sickness then 0 else (used : Rat)))

/-- Zvlastni cinnost ve vztahu za mesic. Bez hodin zamestnanec jinou praci nedelal. -/
structure SpecialWork where
  activity : Activity
  hours : Option ActivityHours := none

structure Job where
  payer : Option Nat
  contract : Nat
  month : Nat
  days : List Nat
  ended : Option Nat := none
  kind : Kind
  agreed : Option Int
  insuredSalary : Bool := false
  signed : Bool
  claim : Bool
  personal : Personal := {}
  items : List Component
  hours : Hours := {}
  special : Option SpecialWork := none
  shifts : List Shift := []

structure Part extends Component where
  free : Rat
  taxable : Rat
  base : Rat
  cash : Int

/-- § 6 odst. 3 a 9 ZDP, § 5 odst. 1 a 2 zakona c. 589/1992 Sb., § 3 odst. 1 az 3
zakona c. 592/1992 Sb. Zakonne odstupne zvysuje jen danovy zaklad. -/
def component (p : Params) (c : Component) (used : Int) : Part :=
  let free := exempt p c used
  let taxable := c.value - free
  let cash := if [Item.salary, .reward, .severance, .sickness].contains c.kind then c.value else 0
  ⟨c, free, taxable, if c.kind == .severance then 0 else taxable, cash⟩

structure Earnings extends Job where
  parts : List Part

def Earnings.base (e : Earnings) := (e.parts.map (·.base)).sum
def Earnings.taxable (e : Earnings) := (e.parts.map (·.taxable)).sum

/-- § 6 odst. 9 pism. d): v roce 2024 sdileji zdravotni a volnocasova plneni jeden limit. Pism. m): povinny
i dobrovolny prispevek na sporeni maji jeden limit. -/
def earnings (p : Params) (jobs : List Job) : List Earnings := Id.run do
  let bucket (kind : Item) := if p.period == .tax2024 && kind == .medical then Item.leisure
    else if kind == .mandatorySavings then .savings else kind
  let mut history : List (Option Nat × Component) := []
  let mut result := []
  for j in sortBy (fun a b => a.month ≤ b.month) jobs do
    let mut parts := []
    for c in j.items do
      let used := ((history.filter fun (k, i) => k == j.payer && bucket i.kind == bucket c.kind).map (·.2.value)).sum
      parts := component p c used :: parts
      history := (j.payer, c) :: history
    result := (⟨j, parts.reverse⟩ : Earnings) :: result
  return result.reverse

/-- § 6 odst. 1 a § 7 odst. 1 zakona c. 187/2006 Sb. -/
def small (p : Params) (j : Job) : Bool :=
  !j.insuredSalary && j.kind != .dpp && j.agreed.getD 0 < wageThreshold p

/-- § 7 odst. 2 az 4 a § 7a zakona c. 187/2006 Sb. Dodatecny prijem vracime pro
test ucasti do mesice skonceni, danove ho ponechame v mesici zuctovani. -/
def social (p : Params) (all : List Earnings) (e : Earnings) : Bool :=
  let dpp := e.kind == .dpp
  let group := all.filter fun a => a.payer == e.payer && a.ended.getD a.month == e.ended.getD e.month &&
    (if dpp then a.kind == .dpp else small p a.toJob)
  if !dpp && !small p e.toJob then true else
    let income := (group.map Earnings.base).sum
    if dpp then agreementInsured p income else income ≥ wageThreshold p

/-- § 5 pism. a) body 3 a 6 zakona c. 48/1997 Sb. U DPC rozhoduje skutecny prijem
ze vsech DPC, bez ohledu na sjednanou castku. -/
def health (p : Params) (all : List Earnings) (e : Earnings) : Bool :=
  let group := all.filter fun a => a.payer == e.payer && a.kind == e.kind &&
    a.ended.getD a.month == e.ended.getD e.month
  let income := (group.map Earnings.base).sum
  e.kind == .regular || (if e.kind == .dpp then agreementInsured p income else income ≥ wageThreshold p)

/-- § 38k odst. 3 a 6 ZDP. -/
def declarations (a b : Job) : Bool :=
  a.month != b.month || (!(a.claim && b.claim) &&
    (a.payer == b.payer || !a.signed || !b.signed || !a.days.any b.days.contains))

structure Group where
  payer : Option Nat
  month : Nat
  lines : List Earnings
  wage : Int
  agreement : Int
  socialBase : Int
  healthBase : Int
  covered : List Nat
  signed : Bool
  claim : Bool
  personal : Personal

/-- § 6 odst. 4 a § 38h odst. 1 ZDP. Oddelene testy srazky, jeden soucet pro zalohu.
-- MODEL: [employment.units] rozhrani rocni mzdy je v celych Kc. Pripadny zlomek z limitu zaokrouhlujeme nahoru az v mesicnim uhrnu platce. -/
def groups (p : Params) (all : List Earnings) : List Group :=
  ((all.map fun e => (e.payer, e.month)).eraseDups).map fun (payer, m) =>
    let rows := all.filter fun e => e.payer == payer && e.month == m
    let wage := ((rows.filter (·.kind != .dpp)).map Earnings.taxable).sum.ceil
    let agreement := ((rows.filter (·.kind == .dpp)).map Earnings.taxable).sum.ceil
    let covered := rows.filter (health p all)
    let claim := rows.find? (·.claim)
    ⟨payer, m, rows, wage, agreement, ((rows.filter (social p all)).map Earnings.base).sum.ceil,
     (covered.map Earnings.base).sum.ceil, (covered.flatMap (·.days)).eraseDups, rows.any (·.signed),
     claim.isSome, (claim.map (·.personal)).getD {}⟩

def Group.hasWage (g : Group) := g.lines.any (·.kind != .dpp)
def Group.hasAgreement (g : Group) := g.lines.any (·.kind == .dpp)
def Group.cash (g : Group) := (g.lines.flatMap (·.parts) |>.map (·.cash)).sum
/-- Hodnota plneni zuctovanych v mesici. Povinny prispevek na sporeni je nakladem mesice, za ktery se plati. -/
def Group.value (g : Group) := ((g.lines.flatMap (·.items)).filter (·.kind != .mandatorySavings) |>.map (·.value)).sum

/-- § 38g odst. 2 ZDP. Doplatek po skonceni sam o sobe neznamena soubeh. -/
def concurrent (p : Params) (gs : List Group) : Bool :=
  let regular := gs.filter fun g => wageForReturn p g.wage g.signed false > 0 ||
    (g.agreement > 0 && (g.signed || agreementInsured p g.agreement))
  regular.any fun g => regular.any fun h => g.month == h.month && g.payer != h.payer &&
    (g.lines.flatMap (·.days)).any (h.lines.flatMap (·.days)).contains

structure Coverage where
  month : Nat
  days : Nat
  excluded : List Nat := []
  state : List Nat := []
  business : Bool := false
  via : Option Nat := none
  obstacle : Bool := false
  legacy : Option TopUpPayer := none

/-- § 3 odst. 6, 8 a 9 zakona c. 592/1992 Sb. Jeden kalendarni den se pocita nejvyse
jednou. Neplacene volno ani prekazka zamestnavatele nesnizuji pocet dni. -/
def minimum (p : Params) (c : Coverage) (gs : List Group) : Rat :=
  let days := (gs.flatMap (·.covered)).eraseDups.filter fun d => !c.excluded.contains d && !c.state.contains d
  if c.business || c.legacy == some .none then 0 else
    (p.minimumWage : Rat) * days.length / c.days

/-- § 3 odst. 10 zakona c. 592/1992 Sb. Jediny doplatek ze spolecneho rozdilu. -/
def supplement (target : Rat) (bases : List Int) : Int :=
  (percent ZdravotniPojistne.Osvc.ratePct (max 0 (target - bases.sum))).ceil

/-- Rozdeleni castky mezi platce. -/
def allocate (amount : Int) (index count : Nat) : List Int :=
  (List.range count).map fun n => if n == index then amount else 0

theorem allocate_once (amount : Int) (i n : Nat) (h : i < n) :
    (allocate amount i n).sum = amount := by
  unfold allocate
  induction n with
  | zero => omega
  | succ n ih =>
    rw [List.range_succ, List.map_append, List.sum_append, List.map_singleton, List.sum_singleton]
    by_cases hi : i = n
    · subst i
      have hz : ∀ a ∈ List.range n, (if a == n then amount else 0) = 0 := by
        intro a ha
        simp [Nat.ne_of_lt (List.mem_range.mp ha)]
      rw [List.map_congr_left hz]
      simp [List.map_const', List.sum_replicate_int]
    · rw [ih (by omega)]
      simp [Ne.symm hi]

/-! ## Slevy na socialnim pojistnem -/

/-- Posouzeni jednoho naroku v mesici. Bez prekazek nese zaklad, z nehoz se sleva pocita. -/
structure AppliedDiscount where
  claim : DiscountClaim
  obstacles : List DiscountObstacle
  base : Int := 0

private def AppliedDiscount.of (claim : DiscountClaim) (obstacles : List DiscountObstacle) (base : Int) : AppliedDiscount :=
  let found := obstacles ++ if base ≤ 0 then [.noBase] else []
  ⟨claim, found, if found.isEmpty then base else 0⟩

private def AppliedDiscount.refuse (x : AppliedDiscount) : AppliedDiscount :=
  if x.obstacles.isEmpty then { x with obstacles := [.used], base := 0 } else x

/-- Slevu nese prvni narok bez prekazek v poradi, ktere zvolil uplatnujici. -/
private def once : List AppliedDiscount → List AppliedDiscount
  | [] => []
  | x :: xs => if x.obstacles.isEmpty then x :: xs.map (·.refuse) else x :: once xs

private def earned (month : Nat) (e : Job) : Nat := e.ended.getD month

/-- § 7a odst. 2 a 3: pracovni pomery u platce. Dohody ani odmeny z nich podminky slevy nemeni. -/
def Group.positions (g : Group) (p : Params) (all : List Earnings) : List Position :=
  (g.lines.filter (·.kind == .regular)).map fun e =>
    ⟨e.contract, e.days, if social p all e then e.base else 0, e.hours⟩

private def running (p : Params) (c : DiscountClaim) (g : Group) : Bool :=
  c.kind.isEmployer && c.touches p.year g.month && g.payer == some c.payer &&
    g.lines.any fun e => e.kind == .regular && some e.contract == c.contract && !e.days.isEmpty

private def noticed (c : DiscountClaim) : Int := (c.notice.getD c.first).toEpochDay.val

/-- § 7a odst. 4 a 5: za tehoz zamestnance ma slevu jen zamestnavatel, ktery zamer oznamil jako prvni.
-- MODEL: [discount.first] oznameni rozlisujeme podle dnu. Pri stejnem dni ma prednost narok zadany drive. -/
def firstEmployer (p : Params) (rows : List Group) (claims : List DiscountClaim) : Option Nat :=
  let live := claims.filter fun c => rows.any (running p c)
  (live.foldl (fun best c => if best.all (noticed c < noticed ·) then some c else best) none).map (·.payer)

/-- § 7a a § 7b odst. 2 a 3: sleva zamestnavatele v jednom mesici, nejvyse z jednoho pomeru a jednoho duvodu. -/
-- MODEL: [discount.maximum] po dosazeni maximalniho vymerovaciho zakladu (§ 15a odst. 4) se sleva pocita nejvyse z castky,
-- z niz se pojistne jeste plati (doc/otazky.md, otazka 43). Stejne se omezi obe slevy zamestnance.
def employerRelief (p : Params) (all : List Earnings) (days : Nat) (rows : List Group) (claims : List DiscountClaim)
    (g : Group) (charged : Int) : List AppliedDiscount :=
  let positions := g.positions p all
  let first := firstEmployer p rows claims
  once <| (claims.filter (running p · g)).filterMap fun a =>
    match a.kind, positions.find? (some ·.contract == a.contract) with
    | .employer ground, some q =>
      let found := SocialniPojistne.Zamestnanec.employerObstacles p g.month days a ground positions q
      some (.of a (found ++ if first == g.payer then [] else [.otherEmployer]) (min q.base.ceil charged))
    | _, _ => none

/-- § 7f a § 7g: sezonni dohody u jednoho platce. Doplatek po skonceni se posuzuje podle mesice skonceni. -/
def seasonalRelief (p : Params) (all : List Earnings) (claims : List DiscountClaim) (g : Group) (charged : Int) :
    List AppliedDiscount :=
  let own := claims.filter fun a => a.kind == .seasonal && some a.payer == g.payer
  let lines := g.lines.filter fun e => e.kind == .dpp && own.any (·.contract == some e.contract)
  let income := (lines.map Earnings.base).sum
  let days (e : Earnings) := if e.ended.isNone then e.days else
    (all.filter fun b => b.payer == e.payer && b.contract == e.contract && b.month == earned g.month e.toJob).flatMap (·.days)
  own.flatMap fun a =>
    (lines.filter fun e => a.contract == some e.contract && a.touches p.year (earned g.month e.toJob)).map fun e =>
      .of a (SocialniPojistne.Zamestnanec.seasonalObstacles p g.month (earned g.month e.toJob) (days e) income a)
        (min (if social p all e then e.base else 0).ceil charged)

/-- § 7d a § 7e: sleva starobniho duchodce z prijmu u jednoho platce, jejichz mesic splnuje podminky. -/
def pensionerRelief (p : Params) (all : List Earnings) (claims : List DiscountClaim) (g : Group) (charged : Int) :
    List AppliedDiscount :=
  let own := claims.filter fun a => a.kind == .pensioner && some a.payer == g.payer &&
    g.lines.any fun e => a.touches p.year (earned g.month e.toJob)
  once <| own.map fun a =>
    let judged := (g.lines.filter (social p all)).map fun e =>
      (e.base, SocialniPojistne.Zamestnanec.pensionerObstacles p g.month (earned g.month e.toJob) a)
    let fit := judged.filter (·.2.isEmpty)
    -- Bez jedineho vyhovujiciho prijmu nese vysledek jen duvody, castka se do slevy nedostane.
    let found := if fit.isEmpty then (judged.flatMap (·.2)).eraseDups else []
    .of a found (min ((if fit.isEmpty then judged else fit).map Prod.fst).sum.ceil charged)

/-- § 23o: zamestnanec ma u platce jen jednu slevu, a to u sezonni dohody. -/
-- MODEL: [discount.once] v mesici se slevou u sezonni dohody nepocitame slevu starobniho duchodce ani z ostatnich prijmu
-- u tehoz platce. Sezonni slevy se lze vzdat (§ 23n), pak ji staci nezadat.
-- MODEL: [discount.overpayment] pri sleve zamestnance zakon neurcuje, ze kterych zakladu se vraci preplatek nad rocnim maximem.
-- Rozhrani takovou kombinaci odmitne.
def employeeRelief (p : Params) (all : List Earnings) (claims : List DiscountClaim) (g : Group) (charged : Int) :
    List AppliedDiscount :=
  let seasonal := seasonalRelief p all claims g charged
  let pension := pensionerRelief p all claims g charged
  seasonal ++ if seasonal.any (·.obstacles.isEmpty) then pension.map (·.refuse) else pension

/-- Zaklad, z nehoz se pocita jedna mesicni sleva daneho druhu. -/
def discountBase (kind : SocialniPojistne.Zamestnanec.Discount → Bool) (charged : Int) (xs : List AppliedDiscount) : Int :=
  min ((xs.filter (kind ·.claim.kind)).map (·.base)).sum charged

/-! ## Zvlastni cinnosti a povinny prispevek na sporeni -/

/-- § 5a odst. 2 zakona c. 589/1992 Sb.: cinnost a hodiny, podle kterych se deli zaklad vztahu v mesici. Doplatek po
skonceni vztahu je take mesicem bez odpracovane hodiny.
-- MODEL: [activity.blank] mesic bez udaje o zvlastni cinnosti povazujeme za mesic, ve kterem zamestnanec delal jen jinou praci. -/
def specialWork (all : List Earnings) (e : Earnings) : Option SpecialWork :=
  let own := all.filter fun b => b.payer == e.payer && b.contract == e.contract && b.month ≤ e.month && b.ended.isNone
  let months := sortBy (fun a b => b.month ≤ a.month) own
  (SocialniPojistne.Zamestnanec.governing (fun b => b.special.bind (·.hours)) months).bind (·.special)

/-- § 5a odst. 2: cast zakladu jednoho vztahu prevede na zvlastni cinnost. Stav nese zbytek zakladu pod rocnim stropem.
Dokud pro cinnost zvysena sazba neplatila, zakon zaklad nedelil a pojistne se zaokrouhlilo jednou. -/
def splitBase (year : Nat) (all : List Earnings) (state : Rat × Bases) (e : Earnings) : Rat × Bases :=
  let base := min e.base state.1
  let part (w : SpecialWork) := match w.hours with
    | none => base.ceil
    | some h => SocialniPojistne.Zamestnanec.raisedPart base h
  (state.1 - base, match (specialWork all e).filter (·.activity.since ≤ (year : Int)) with
    | none => state.2
    | some w => state.2.move w.activity (part w))

/-- § 5a odst. 1 az 3: zaklady jednoho zamestnance u platce podle sazeb. Vznikla-li za mesic povinnost platit prispevek
na sporeni, plati ze vseho bezna sazba.
-- MODEL: [activity.maximum] rocni strop omezi vztahy u platce v poradi, v jakem jsou zadany. Zakon poradi neurcuje. -/
def bases (p : Params) (all : List Earnings) (g : Group) (charged savings : Int) : Bases :=
  if savings > 0 then ⟨charged, 0, 0⟩ else
    ((g.lines.filter (social p all)).foldl (splitBase p.year all) ((charged : Rat), (⟨charged, 0, 0⟩ : Bases))).2

/-- Povinny prispevek jednoho zamestnance za mesic u jednoho platce. -/
structure Savings where
  shifts : Rat
  base : Int
  obstacles : List SporeniNaStari.PovinnyPrispevek.Obstacle
  amount : Int

/-- § 3 odst. 1 zakona c. 324/2025 Sb.: smeny i zaklad vsech vztahu u platce, bez rocniho stropu.
-- MODEL: [savings.employer] zakon pri vice vztazich u tehoz zamestnavatele zpusob souctu neuvadi, smeny i zaklady scitame.
-- MODEL: [savings.maximum] maximalni vymerovaci zaklad se podle MPSV a MF na prispevek nevztahuje. -/
def savings (p : Params) (claims : List SporeniNaStari.PovinnyPrispevek.Claim) (g : Group) : Option Savings :=
  (claims.find? (some ·.payer == g.payer)).map fun c =>
    let shifts := g.lines.flatMap (·.shifts)
    ⟨SporeniNaStari.PovinnyPrispevek.credited shifts, g.socialBase,
      SporeniNaStari.PovinnyPrispevek.obstacles c p.year g.month shifts g.socialBase,
      SporeniNaStari.PovinnyPrispevek.due c p.year g.month shifts g.socialBase⟩

/-- Zaplaceny prispevek pripise k prvnimu vztahu platce v mesici platby. Kdyz uz zadny netrva, vznikne prijem po skonceni. -/
def receiveSavings (jobs : List Job) (payer : Option Nat) (month : Nat) (amount : Int) : List Job :=
  let item : Component := ⟨.mandatorySavings, amount, 0⟩
  match jobs.findIdx? fun j => j.payer == payer && j.month == month with
  | some i => jobs.modify i fun j => { j with items := j.items ++ [item] }
  | none => match jobs.find? fun j => j.payer == payer && j.month + 1 == month with
    | some j =>
      let late : Job := {
        payer, contract := j.contract, month, days := [], ended := some (j.ended.getD j.month), kind := j.kind,
        agreed := j.agreed, signed := false, claim := false, items := [item] }
      jobs ++ [late]
    | none => jobs

/-- § 3 odst. 3 zakona c. 324/2025 Sb. a § 6 odst. 9 pism. m) ZDP: prispevek za mesic je prijmem zamestnance v mesici
platby. Cast nad rocnim limitem zvysi tehdejsi zaklad, a tedy i dalsi prispevek.
-- MODEL: [savings.payment] zamestnavatel plati prispevek v mesici splatnosti, tedy hned v nasledujicim mesici. -/
def withSavings (p : Params) (claims : List SporeniNaStari.PovinnyPrispevek.Claim) (jobs : List Job) : List Job :=
  if claims.isEmpty then jobs else
    (List.range' 1 11).foldl (fun jobs m =>
      ((groups p (earnings p jobs)).filter (·.month == m)).foldl (fun jobs g =>
        let amount := ((savings p claims g).map (·.amount)).getD 0
        if amount > 0 then receiveSavings jobs g.payer (m + 1) amount else jobs) jobs) jobs

structure Insurance extends Group where
  socialCharged : Int
  /-- Pojistne po sleve. -/
  companySocial : Int
  employeeSocial : Int
  health : Contribution
  minimumBase : Rat
  companyDiscount : Int := 0
  employeeDiscount : Int := 0
  discounts : List AppliedDiscount := []
  /-- § 5a odst. 1: zaklady zamestnavatele podle sazeb. -/
  bases : Bases := ⟨socialCharged, 0, 0⟩
  savings : Option Savings := none

def Insurance.employee (i : Insurance) := i.employeeSocial + i.health.employee
def Insurance.company (i : Insurance) := i.companySocial + i.health.employer
/-- Povinny prispevek, ktery zamestnavatel za mesic dluzi penzijni spolecnosti. -/
def Insurance.savingsDue (i : Insurance) : Int := (i.savings.map (·.amount)).getD 0
def Insurance.cost (i : Insurance) := i.value + i.company + i.savingsDue

/-- § 7b odst. 1: zaklad pro spolecnou slevu zamestnavatele za vsechny zamestnance. -/
def Insurance.employerDiscountBase (i : Insurance) : Int := discountBase (·.isEmployer) i.socialCharged i.discounts

/-- § 15a odst. 1 a 2 zakona c. 589/1992 Sb. Strop sleduje kazdy platce samostatne.
§ 7c odst. 1 a § 7e odst. 2: slevy se odectou od pojistneho za tentyz mesic.
§ 3 odst. 10 zakona c. 592/1992 Sb. Doplatek dostane prave zvoleny zamestnavatel.
-- MODEL: [social-maximum.employers] platce, u ktereho mzda presahne maximum, prestane srazet i odvadet, i kdyz ma
-- zamestnanec v roce dalsiho zamestnavatele (doc/otazky.md, otazka 42). -/
def contributions (p : Params) (gs : List Group) (claims : List DiscountClaim) (c : Coverage)
    (savingsClaims : List SporeniNaStari.PovinnyPrispevek.Claim := []) : Except String (List Insurance) := do
  let rows := gs.filter (·.month == c.month)
  let target := minimum p c rows
  let total := (rows.map (·.healthBase)).sum
  let extra := supplement target (rows.map (·.healthBase))
  let employers := rows.filter (!·.covered.isEmpty)
  if extra > 0 && employers.length > 1 && c.via.isNone then
    throw s!"měsíc {c.month}: zvolte plátce doplatku zdravotního pojistného"
  if c.via.isSome && !employers.any (·.payer == c.via) then
    throw s!"měsíc {c.month}: zvolený plátce není zdravotně pojištěným zaměstnáním"
  let via := c.via.orElse fun _ => employers.head?.bind (·.payer)
  let index := rows.findIdx (·.payer == via)
  let all := gs.flatMap (·.lines)
  let split := allocate extra index rows.length
  return (rows.zip split).map fun (g, top) =>
    let previous := ((gs.filter fun a => a.payer == g.payer && a.month < c.month).map (·.socialBase)).sum
    let left := pos (SocialniPojistne.Osvc.maximumBase p - previous)
    let es := (SocialniPojistne.Zamestnanec.month p g.socialBase left).2
    let (ch, eh) := ZdravotniPojistne.Zamestnanec.month g.healthBase
    let gap := if top > 0 then target.ceil - total else 0
    let employer := c.obstacle || c.legacy == some .employer
    let charged := min g.socialBase left
    let sv := savings p savingsClaims g
    let split := bases p all g charged ((sv.map (·.amount)).getD 0)
    let cs := SocialniPojistne.Zamestnanec.employerPremium p.year [split]
    let company := employerRelief p all c.days rows claims g charged
    let worker := employeeRelief p all claims g charged
    let cd := SocialniPojistne.Zamestnanec.employerDiscount [discountBase (·.isEmployer) charged company]
    let ed := SocialniPojistne.Zamestnanec.pensionerDiscount (discountBase (· == .pensioner) charged worker) +
      SocialniPojistne.Zamestnanec.seasonalDiscount (discountBase (· == .seasonal) charged worker)
    ⟨g, charged, cs - cd, es - ed, ⟨g.healthBase + gap, ch + (if employer then top else 0),
      eh + (if employer then 0 else top), top⟩, target, cd, ed, company ++ worker, split, sv⟩

/-- § 15a odst. 2 pism. b) a § 17 odst. 3 zakona c. 589/1992 Sb. Vratka vyzaduje zadost. -/
def overpayment (p : Params) (rows : List Insurance) : Int :=
  let excess := pos ((rows.map (·.socialCharged)).sum - SocialniPojistne.Osvc.maximumBase p)
  min (rows.map (·.employeeSocial)).sum (percent (SocialniPojistne.Zamestnanec.employeeRate p.period) excess).ceil

attribute [law_rule] earnings holidayLimit savingsLimit exempt component small social health declarations groups concurrent
  minimum supplement contributions overpayment Group.positions firstEmployer employerRelief seasonalRelief pensionerRelief employeeRelief
  specialWork splitBase bases savings receiveSavings withSavings Insurance.employerDiscountBase

private theorem split_total (year : Nat) (all : List Earnings) (rows : List Earnings) (state : Rat × Bases) :
    let b := (rows.foldl (splitBase year all) state).2
    b.ordinary + b.rescue + b.hazardous = state.2.ordinary + state.2.rescue + state.2.hazardous := by
  induction rows generalizing state with
  | nil => rfl
  | cons e es ih =>
    simp only [List.foldl_cons] at ih ⊢
    rw [ih]
    unfold splitBase
    cases (specialWork all e).filter (·.activity.since ≤ (year : Int)) with
    | none => rfl
    | some w => exact SocialniPojistne.Zamestnanec.Bases.move_total ..

/-- § 5a: rozdeleni mezi sazby zadnou korunu zakladu neprida ani neztrati. -/
theorem bases_total (p : Params) (all : List Earnings) (g : Group) (charged savings : Int) :
    let b := bases p all g charged savings
    b.ordinary + b.rescue + b.hazardous = charged := by
  by_cases h : savings > 0
  · simp [bases, h]
  · have := split_total p.year all (g.lines.filter (social p all)) ((charged : Rat), (⟨charged, 0, 0⟩ : Bases))
    simpa [bases, h] using this

/-- Do roku 2022 zadna zvysena sazba neplatila a zaklad zustava cely v bezne sazbe. -/
theorem bases_before (p : Params) (all : List Earnings) (g : Group) (charged savings : Int) (h : p.year < 2023) :
    bases p all g charged savings = ⟨charged, 0, 0⟩ := by
  have keep (rows : List Earnings) (state : Rat × Bases) : (rows.foldl (splitBase p.year all) state).2 = state.2 := by
    induction rows generalizing state with
    | nil => rfl
    | cons e es ih =>
      rw [List.foldl_cons, ih]
      have skip : (specialWork all e).filter (·.activity.since ≤ (p.year : Int)) = none := by
        cases specialWork all e with
        | none => rfl
        | some w =>
          have late : ¬ w.activity.since ≤ (p.year : Int) := by
            cases w.activity <;> simp only [SocialniPojistne.Zamestnanec.Activity.since] <;> omega
          simp only [Option.filter, decide_eq_true_eq, late, ite_false]
      unfold splitBase
      simp only [skip]
  simp [bases, keep]

/-- § 5a odst. 3: vznikne-li povinnost platit prispevek na sporeni, plati ze vseho bezna sazba. -/
theorem savings_ordinary (p : Params) (all : List Earnings) (g : Group) (charged savings : Int) (h : 0 < savings) :
    bases p all g charged savings = ⟨charged, 0, 0⟩ := by simp [bases, h]

/-- Narok zamestnavatele nemeni slevu zamestnance, a tedy ani jeho pojistne a cistou vyplatu. -/
theorem employer_claims_keep_employee (p : Params) (all : List Earnings) (claims : List DiscountClaim) (g : Group)
    (charged : Int) :
    employeeRelief p all (claims.filter (!·.kind.isEmployer)) g charged = employeeRelief p all claims g charged := by
  have keep (f : DiscountClaim → Bool) (h : ∀ a, a.kind.isEmployer = true → f a = false) :
      (claims.filter (!·.kind.isEmployer)).filter f = claims.filter f := by
    rw [List.filter_filter]
    refine List.filter_congr fun a _ => ?_
    cases e : a.kind.isEmployer
    · simp
    · simp [h a e]
  have seasonal : seasonalRelief p all (claims.filter (!·.kind.isEmployer)) g charged =
      seasonalRelief p all claims g charged := by
    unfold seasonalRelief
    rw [keep _ fun a h => by cases e : a.kind <;> simp_all [SocialniPojistne.Zamestnanec.Discount.isEmployer]]
  have pension : pensionerRelief p all (claims.filter (!·.kind.isEmployer)) g charged =
      pensionerRelief p all claims g charged := by
    unfold pensionerRelief
    rw [keep _ fun a h => by cases e : a.kind <;> simp_all [SocialniPojistne.Zamestnanec.Discount.isEmployer]]
  rw [employeeRelief, employeeRelief, seasonal, pension]

end CzLaw.Zdp.Mzdy
