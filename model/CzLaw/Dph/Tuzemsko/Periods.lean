import CzLaw.Dph.Tuzemsko.Model

namespace CzLaw.Dph.Tuzemsko

open Std.Time DanovyRad.Deadlines

structure Period where
  start : PlainDate
  finish : PlainDate
  deriving Repr

def Period.contains (p : Period) (d : PlainDate) : Bool := day p.start ≤ day d && day d ≤ day p.finish

def containing (d : PlainDate) (quarterly : Bool) : Period :=
  let width := if quarterly then 3 else 1
  let m := (d.month.val.toNat - 1) / width * width + 1
  let start := monthDay d.year.toInt m 1
  ⟨start, (start.addMonthsClip (Month.Offset.ofNat width)).addDays (-1)⟩

/-- § 99a odst. 1 pism. a). -/
def quarterLimit : Int := 15000000

/-- § 99a odst. 1 pism. a) ve zneni pro volbu ctvrtleti do konce roku 2024. -/
def quarterLimit2024 : Int := 10000000

structure Regime where
  year : Int
  quarterly : Bool := false
  turnover : Rat := 0
  notified : Option PlainDate := none
  kept : Bool := false
  group : Bool := false
  unreliable : Option PlainDate := none
  exception : Bool := false
  /-- Posledni den platcovstvi pri zruseni registrace. -/
  ended : Option PlainDate := none
  /-- § 79c: odpocet se pri zruseni registrace nesnizuje, protoze v cinnosti pokracuje nastupce. -/
  succeeded : Bool := false

/-- § 99a odst. 1 az 4. Rozhodnuti o vyjimce doklada vstup, zadost o ni plati za oznameni.
Kdo ctvrtleti teprve voli, nesmi byt nespolehlivy ani v den oznameni. -/
def admissible (regime : Regime) (registered : PlainDate) : Bool :=
  let y := regime.year
  let limit := if y ≤ 2024 then quarterLimit2024 else quarterLimit
  !regime.quarterly || (regime.turnover ≤ (limit : Rat) && !regime.group &&
    (regime.kept || regime.exception || regime.notified.any fun n =>
      day n ≤ day (lastDay (dayOf y 1 31)) && !regime.unreliable.any (day · ≤ day n)) &&
    (registered.year.toInt + 1 < y || (regime.exception && registered.year.toInt + 1 == y)) &&
    !(regime.unreliable.any (day · < day (dayOf y 1 1))))

/-- § 99 a § 99a odst. 4. Po vzniku nespolehlivosti zmena od pristiho ctvrtleti. -/
def quarterlyAt (r : Regime) (d : PlainDate) : Bool :=
  r.quarterly && !(r.unreliable.any fun u => day (containing u true).finish < day d)

/-- § 99 az 101. Pocet priznani se ridi dobou platcovstvi, ne poctem dokladu. Posledni obdobi registrace je mesic nebo
ctvrtleti, ve kterem platcovstvi skoncilo. -/
def periods (r : Regime) (start : Option PlainDate) : List Period :=
  (List.range 12).filterMap fun m => do
    let d := monthDay r.year (m + 1) 1
    let p := containing d (quarterlyAt r d)
    let s ← start
    guard (p.start == d && day s ≤ day p.finish && !r.ended.any (day · < day p.start))
    return { p with start := later s d }

/-- § 136 odst. 4 a § 135 odst. 3 danoveho radu. -/
def deadline (p : Period) : Deadline := .of (p.finish.addDays 25)

/-- § 73 odst. 3 a cl. II bod 1 zakona c. 461/2024 Sb.
-- MODEL: [vat.claim] jen tuzemska plneni od jineho platce. Dan, kterou priznal prijemce, ma vlastni pravidlo.
-- U naroku do konce roku 2024 je rozhodna tehdejsi delka zdanovaciho obdobi.
-- MODEL: [vat.claim-year] konec druheho roku z vikendu ani svatku neposouvame, posun podle § 33 odst. 4 danoveho radu by
-- pridal i posledni obdobi roku (doc/otazky.md, otazka 40). -/
def claimLimit (taxDay : PlainDate) (oldQuarter : Bool) : PlainDate :=
  if taxDay.year.toInt < 2025 then
    lastDay (monthsAfter (containing taxDay oldQuarter).finish 36)
  else dayOf (taxDay.year.toInt + 2) 12 31

/-- § 73 odst. 2 a 3. Radne priznani lze podat az po konci obdobi.
U pozdejsiho podani overujeme i den skutecneho uplatneni. -/
def latestPeriod (limit : PlainDate) (quarter : Bool) : Period :=
  containing ((containing limit quarter).start.addDays (-1)) quarter

/-- § 72 odst. 1, 5, 6 a 8 a § 73 odst. 1, 2 a 6 ve zneni pro rok 2026. -/
def entitlement (start : Option PlainDate) (d : PlainDate) (eligible : Bool) (tax charged : Rat) : Rat :=
  if active start d && eligible then min tax charged else 0

/-- § 73 odst. 1 az 3. Pozde doruceny doklad nesmi zalozit drivejsi uplatneni. -/
def permitted (p : Period) (limit : PlainDate) (document submitted : Option PlainDate) : Bool :=
  document.any (day · ≤ day p.finish) && day p.finish < day limit &&
  submitted.all (fun d => day p.finish < day d && day d ≤ day limit)

/-- § 42 odst. 1, 3, 5 az 8, § 43 a § 74. U chyby puvodni obdobi,
u zmeny ceny odlisne dny dodavatele a odberatele.
-- MODEL: [vat.correction] tuzemske doklady mezi platci, povinnost vystavit opravny doklad.
-- Snizeni odpoctu podle dne, kdy se o zmene odberatel dozvedel ci dozvedet mel a mohl. -/
def correctionDates (original fact effort learned receipt : PlainDate) (error decrease : Bool) :
    PlainDate × PlainDate :=
  if error then (original, original)
  else if decrease then (effort, learned) else (fact, receipt)

/-- § 42 odst. 8 do konce roku 2024 a § 43 odst. 4, § 33 odst. 1 danoveho radu: tri roky od konce zdanovaciho obdobi. -/
def threeYears (original : Period) : PlainDate := monthsAfter original.finish 36

/-- § 42 odst. 8 a cl. II bod 1 zakona c. 461/2024 Sb.: rozhoduje puvodni obdobi
dodavatele. Kontrolujeme den zmeny ceny, nikoli datum doruceni dokladu.
-- MODEL: [vat.price-limit] jen uskutecnena plneni, bez leasingu a staveni lhuty. -/
def priceLimit (original : Period) : PlainDate :=
  if original.finish.year.toInt < 2025 then threeYears original
  else dayOf (original.finish.year.toInt + 7) 12 31

/-- § 43 odst. 4, § 141 odst. 1 danoveho radu. U snizeni chybne priznane
dane rozhoduje lhuta od konce puvodniho obdobi. U zvyseni dane je rozhodne zjisteni chyby. -/
def errorLimit (original : Period) (discovered : PlainDate) (higher : Bool) : Deadline :=
  if higher then .of ((containing discovered false).finish.addMonthsClip 1 |>
    fun d => (containing d false).finish)
  else .of (threeYears original)

/-- § 73 odst. 6. Pri chybne nizke castce se zvyseni odpoctu doklada opravenym dokladem. -/
def inputCorrectionDay (original received : PlainDate) (increase : Bool) :=
  if increase then received else original

/-- § 42 odst. 5. -/
def effortLimit (fact : PlainDate) : Deadline := .of (fact.addDays 15)

/-- § 42 odst. 7 pism. a), § 43 odst. 3. Pri stornu se vrati i halerovy zbytek. -/
def correction (rate : Int) (openAmount : Amount) (value : Rat) (decrease : Bool) : Amount :=
  let change := invoiced false (price rate false value 0 0)
  if !decrease then change else if value == openAmount.base then openAmount.neg else change.neg

/-- Ktere radky priznani plneni pouzije. Tuzemske plneni, sluzba podle § 9 odst. 1 od osoby registrovane k dani
v jinem clenskem state a ostatni sluzby od osoby neusazene v tuzemsku, ze kterych dan priznava prijemce.
V tuzemskem preneseni danove povinnosti je `assumed` strana prijemce a `transferred` strana dodavatele.
Vlastni sluzby s mistem plneni mimo tuzemsko jsou `reported` v souhrnnem hlaseni a `abroad` ostatni. Osvobozena plneni
jsou `credited` s narokem na odpocet a `exempt` bez nej. Rocni oprava pomerneho odpoctu je `revision`.
Zbozi porizene z jineho clenskeho statu je `acquired`, dovezene ze treti zeme `imported`, dodane do jineho clenskeho statu
`shipped` a vyvezene `exported`. -/
inductive Scope where
  | domestic | member | foreign | assumed | acquired | imported | transferred | reported | abroad | selected | shipped | exported
  | credited | exempt | revision
  deriving DecidableEq, Repr

/-- Dan priznava prijemce plneni. -/
def Scope.selfAssessed (s : Scope) : Bool := s == .member || s == .foreign || s == .assumed || s == .acquired || s == .imported

/-- Vlastni plneni, ze ktereho dodavatel ceskou dan nepriznava. -/
def Scope.untaxed (s : Scope) : Bool :=
  s == .transferred || s == .reported || s == .abroad || s == .selected || s == .shipped || s == .exported || s == .credited || s == .exempt

/-- Danovy doklad, ze ktereho zaznam vychazi. Priznani ho nepotrebuje, kontrolni hlaseni podle nej zaznamy radi. -/
structure Paper where
  /-- Zaznamy se stejnym klicem jsou na jednom dokladu. -/
  key : String := ""
  /-- Den povinnosti priznat dan, pokud se lisi od dne, podle ktereho zaznam patri do priznani. -/
  taxDay : Option PlainDate := none
  /-- Den v mesici, za ktery odpocet hlasi pravnicka osoba se ctvrtletnim priznanim. -/
  claimed : Option PlainDate := none
  /-- Den doruceni dokladu, ktery vystavila protistrana. -/
  received : Option PlainDate := none
  /-- Den, ktery u opravy odpoctu plati do doruceni opravneho dokladu. -/
  interim : Option PlainDate := none
  /-- Den zjisteni chyby, od ktereho zaznam nahrazuje doklad `replaces`. -/
  found : Option PlainDate := none
  replaces : Option String := none
  /-- Protistrana DIC nema nebo ho nesdelila. -/
  unidentified : Bool := false
  /-- Kod predmetu plneni v rezimu preneseni danove povinnosti. -/
  subject : Option String := none
  /-- Zaklad i dan jsou jen pomerna cast dokladu podle § 75. -/
  proportional : Bool := false
  /-- Oprava kvuli nezaplacenemu nakupu podle § 74b nebo prodeji podle § 46. V hlaseni ma priznak P. -/
  overdue : Bool := false
  deriving Repr

structure Record extends Posting where
  id : String
  input : Bool := false
  original : Option String := none
  scope : Scope := .domestic
  /-- DIC protistrany pro souhrnne a kontrolni hlaseni. -/
  partner : Option String := none
  paper : Paper := {}
  /-- Odpocet patri do sloupce, ktery se krati koeficientem podle § 76. -/
  reduced : Bool := false
  /-- Vlastni plneni, ktere do koeficientu podle § 76 odst. 4 nevstupuje. -/
  uncounted : Bool := false
  deriving Repr

/-- § 100 a § 101. Radky 1, 2, 40 a 41 tuzemskych plneni, 3 a 4 porizeni zbozi z jineho clenskeho statu, 7 a 8 dovozu, 5 a 6 sluzeb podle § 9 odst. 1 od osoby registrovane
k dani v jinem clenskem state, 12 a 13 od ostatnich neusazenych osob a 43 a 44 odpoctu dane, kterou priznal prijemce.
Na radku 20 je dodani zbozi do jineho clenskeho statu a na radku 22 vyvoz. Na radky 21 a 26 patri vlastni sluzby s mistem plneni mimo tuzemsko, na radek 26 i tuzemska plneni osvobozena s narokem
na odpocet. V tuzemskem preneseni ma prijemce radky 10 a 11, dodavatel jen hodnotu na radku 25. Na radku 45 je oprava
pomerneho odpoctu a na radku 50 plneni osvobozena bez naroku.
-- MODEL: [vat.lines] samostatne soucty po sazbach. Nove dopravni prostredky, tristranny obchod a rezim jednoho spravniho mista
-- na radcich 9, 23, 24, 30 a 31 evidence nezna.
-- Cele koruny podle pokynu k priznani DPHDP3, matematicky po secteni radku. -/
def line (r : Record) : Nat :=
  let shift := if r.rate == standardRate then 0 else 1
  match r.scope, r.input with
  | .shipped, _ => 20
  | .reported, _ => 21
  | .exported, _ => 22
  | .selected, _ => 24
  | .transferred, _ => 25
  | .abroad, _ | .credited, _ => 26
  | .revision, _ => 45
  | .exempt, _ => 50
  | .domestic, false => 1 + shift
  | .acquired, false => 3 + shift
  | .member, false => 5 + shift
  | .imported, false => 7 + shift
  | .assumed, false => 10 + shift
  | .foreign, false => 12 + shift
  | .domestic, true => 40 + shift
  | _, true => 43 + shift

/-- Radky dane na vystupu v poradi tiskopisu. -/
def outputLines : List Nat := [1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13]
/-- Radky hodnoty plneni bez dane v poradi tiskopisu. -/
def valueLines : List Nat := [20, 21, 22, 24, 25, 26, 50]
/-- Radky naroku na odpocet v poradi tiskopisu. -/
def inputLines : List Nat := [40, 41, 43, 44, 45]

/-- Kazdy doklad patri prave na jeden ze sledovanych radku podle druhu plneni a sveho smeru. -/
theorem line_known (r : Record) :
    line r ∈ if r.scope.untaxed then valueLines
      else if r.input || r.scope == .revision then inputLines else outputLines := by
  unfold line Scope.untaxed valueLines inputLines outputLines
  cases r.scope <;> cases r.input <;> by_cases h : r.rate == standardRate <;> simp [h]

def lineAmount (rs : List Record) (n : Nat) : Amount :=
  sum ((rs.filter (fun r => line r == n)).map (·.amount))

structure Balance where
  output : Int
  /-- Radek 46 v plne vysi. -/
  full : Int
  /-- Radek 46 ve sloupci kraceneho odpoctu. -/
  reducible : Int
  /-- Radek 52. -/
  reduced : Int
  deducted : Int
  own : Int
  excess : Int

/-- Radek 46: soucet zaokrouhlenych radku odpoctu v jednom ze dvou sloupcu. -/
def deductions (rs : List Record) (reduced : Bool) : Int :=
  (inputLines.map fun n => rounded (lineAmount (rs.filter (·.reduced == reduced)) n).tax).sum

/-- § 4 odst. 1, § 72, § 76 odst. 2 a § 101. Rady 46, 52 a 62 az 65. `settled` jsou radky 53 a 60. -/
def balance (rs : List Record) (coefficient : Int := 100) (settled : Int := 0) : Balance :=
  let output := (outputLines.map fun n => rounded (lineAmount rs n).tax).sum
  let reducible := deductions rs true
  let reduced := rounded ((reducible : Rat) * coefficient / 100)
  let deducted := deductions rs false + reduced + settled
  ⟨output, deductions rs false, reducible, reduced, deducted, pos (output - deducted), pos (deducted - output)⟩

theorem exclusive (rs : List Record) (coefficient settled : Int) :
    (balance rs coefficient settled).own = 0 ∨ (balance rs coefficient settled).excess = 0 := by
  simp only [balance, pos]
  omega

/-- Plneni, ze ktereho dodavatel dan nepriznava, mu v priznani nemeni dan ani odpocet pri danem koeficientu.
Samotny koeficient ale zmenit muze. -/
theorem untaxed_neutral (r : Record) (rs : List Record) (coefficient settled : Int) (h : r.scope.untaxed = true) :
    balance (r :: rs) coefficient settled = balance rs coefficient settled := by
  have known := line_known r
  simp only [h, ite_true, valueLines, List.mem_cons, List.not_mem_nil, or_false] at known
  have skip (l : List Record) (n : Nat) (hn : n ≠ 20 ∧ n ≠ 21 ∧ n ≠ 22 ∧ n ≠ 24 ∧ n ≠ 25 ∧ n ≠ 26 ∧ n ≠ 50) :
      lineAmount (r :: l) n = lineAmount l n := by
    have : (line r == n) = false := by
      rcases known with k | k | k | k | k | k | k <;> simp [k] <;> omega
    simp [lineAmount, this]
  have same (reduced : Bool) : deductions (r :: rs) reduced = deductions rs reduced := by
    unfold deductions
    by_cases hr : (r.reduced == reduced) = true <;> simp [hr, inputLines, skip]
  simp [balance, outputLines, same, skip]

/-- § 2a odst. 1 pism. a) bod 3 a § 7a odst. 1 pism. c) ZDP. Jen tuzemska registrace k DPH. -/
def flatAllowed (s : Status) (year : Int) : Bool :=
  !active s.start (dayOf year 12 31) && s.first.isNone

attribute [law_rule] quarterLimit quarterLimit2024 threeYears priceLimit admissible quarterlyAt periods deadline claimLimit latestPeriod
  entitlement permitted correctionDates errorLimit inputCorrectionDay effortLimit correction line balance flatAllowed

end CzLaw.Dph.Tuzemsko
