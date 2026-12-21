import CzLaw.Zdp.Dpfo.Agreements
import CzLaw.SocialniPojistne.Zamestnanec.Model
import CzLaw.ZdravotniPojistne.Zamestnanec.Model

namespace CzLaw.Zdp.Mzdy

open Dpfo
open ZdravotniPojistne.Zamestnanec (Contribution TopUpPayer)

inductive Kind where
  | regular | dpp | dpc
  deriving BEq

inductive Item where
  | salary | reward | sickness | severance | taxableBenefit | medical | leisure | savings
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
    | .savings => savingsLimit
    | _ => 0
  min (c.value : Rat) (max 0 (limit - if c.kind == .sickness then 0 else (used : Rat)))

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

/-- § 6 odst. 9 pism. d): v roce 2024 sdileji zdravotni a volnocasova plneni jeden limit. -/
def earnings (p : Params) (jobs : List Job) : List Earnings := Id.run do
  let bucket (kind : Item) := if p.period == .tax2024 && kind == .medical then Item.leisure else kind
  let mut history : List (Option Nat × Component) := []
  let mut result := []
  for j in jobs.mergeSort (fun a b => a.month ≤ b.month) do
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
def Group.value (g : Group) := (g.lines.flatMap (·.items) |>.map (·.value)).sum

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

structure Insurance extends Group where
  socialCharged : Int
  companySocial : Int
  employeeSocial : Int
  health : Contribution
  minimumBase : Rat

def Insurance.employee (i : Insurance) := i.employeeSocial + i.health.employee
def Insurance.company (i : Insurance) := i.companySocial + i.health.employer
def Insurance.cost (i : Insurance) := i.value + i.company

/-- § 15a odst. 1 a 2 zakona c. 589/1992 Sb. Strop sleduje kazdy platce samostatne.
§ 3 odst. 10 zakona c. 592/1992 Sb. Doplatek dostane prave zvoleny zamestnavatel. -/
def contributions (p : Params) (gs : List Group) (c : Coverage) : Except String (List Insurance) := do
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
  let split := allocate extra index rows.length
  return (rows.zip split).map fun (g, top) =>
    let previous := ((gs.filter fun a => a.payer == g.payer && a.month < c.month).map (·.socialBase)).sum
    let left := pos (SocialniPojistne.Osvc.maximumBase p - previous)
    let (cs, es) := SocialniPojistne.Zamestnanec.month p g.socialBase left
    let (ch, eh) := ZdravotniPojistne.Zamestnanec.month g.healthBase
    let gap := if top > 0 then target.ceil - total else 0
    let employer := c.obstacle || c.legacy == some .employer
    ⟨g, min g.socialBase left, cs, es, ⟨g.healthBase + gap, ch + (if employer then top else 0),
      eh + (if employer then 0 else top), top⟩, target⟩

/-- § 15a odst. 2 pism. b) a § 17 odst. 3 zakona c. 589/1992 Sb. Vratka vyzaduje zadost. -/
def overpayment (p : Params) (rows : List Insurance) : Int :=
  let excess := pos ((rows.map (·.socialCharged)).sum - SocialniPojistne.Osvc.maximumBase p)
  min (rows.map (·.employeeSocial)).sum (percent (SocialniPojistne.Zamestnanec.employeeRate p.period) excess).ceil

attribute [law_rule] earnings holidayLimit savingsLimit exempt component small social health declarations groups concurrent
  minimum supplement contributions overpayment

end CzLaw.Zdp.Mzdy
