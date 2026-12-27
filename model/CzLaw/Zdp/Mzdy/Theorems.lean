import CzLaw.Zdp.Mzdy.Cost
import CzLaw.Zdp.Mzdy.Remittance
import CzLaw.Zdp.Mzdy.Settlement

/-! Mesicni mzdy: limity benefitu, ucast na pojisteni, prohlaseni, doplatek do zdravotniho minima, slevy na pojistnem, prispevek
na sporeni a rocni zuctovani. Ktere zmeny vypoctu vety odmitnou, overuje `tools/mutate_rules.py`. -/

namespace CzLaw.Zdp.Mzdy

open Dpfo
open SocialniPojistne.Zamestnanec (Activity ActivityHours Bases Discount DiscountClaim DiscountObstacle Hours Position)
open SporeniNaStari.PovinnyPrispevek (Shift)
open DanovyRad.Deadlines (dayOf ymd)

private def pay (value : Int) : List Component := [⟨.salary, value, 0⟩]

private def job (payer contract month : Nat) (kind : Kind) (items : List Component) : Job :=
  { payer := some payer, contract, month, days := List.range' 1 28, kind, agreed := none, signed := false, claim := false, items }

/-! ## Osvobozena plneni a zaklady -/

/-- § 6 odst. 9 pism. d): rekreace ma do roku 2023 a od roku 2027 limit 20 000 Kc, mezitim polovinu prumerne mzdy.
Zdravotni plneni limit do roku 2023 nema, v roce 2024 je to polovina prumerne mzdy a pak cela. -/
theorem benefit_limits :
    let free (p : Params) (kind : Item) := exempt p ⟨kind, 100000, 0⟩ 0
    [p2020, p2021, p2022, p2023, p2024, p2025, p2026, p2027].map (free · .leisure) =
      [20000, 20000, 20000, 20000, 21983.5, 23278.5, 24483.5, 20000] ∧
    [p2020, p2021, p2022, p2023, p2024, p2025, p2026, p2027].map (free · .medical) =
      [100000, 100000, 100000, 100000, 21983.5, 46557, 48967, 51663] := by decide +kernel

/-- § 6 odst. 9 pism. d), m) a p): osvobozena cast nezavisi na tom, do kolika plneni se castka rozdeli. -/
theorem exempt_split (p : Params) (kind : Item) (plain : (kind == .sickness) = false) {a b used : Int} (ha : 0 ≤ a) (hb : 0 ≤ b) :
    exempt p ⟨kind, a, 0⟩ used + exempt p ⟨kind, b, 0⟩ (used + a) = exempt p ⟨kind, a + b, 0⟩ used := by
  have key (limit u x y : Rat) (hx : 0 ≤ x) (hy : 0 ≤ y) :
      min x (max 0 (limit - u)) + min y (max 0 (limit - (u + x))) = min (x + y) (max 0 (limit - u)) := by grind
  have ha' : (0 : Rat) ≤ a := by exact_mod_cast ha
  have hb' : (0 : Rat) ≤ b := by exact_mod_cast hb
  unfold exempt
  simp only [plain, Bool.false_eq_true, ↓reduceIte, Rat.intCast_add]
  split
  · rfl
  · exact key _ _ _ _ ha' hb'

/-- § 6 odst. 9 pism. d), m) a p) za rok 2026: rozpis plneni na osvobozenou cast, zaklad dane, zaklad pojistneho a vyplatu. Zakonne
odstupne se dani, pojistne se z nej neplati. Nahrada v nemoci je osvobozena do zakonneho naroku bez ohledu na drivejsi cerpani. -/
theorem component_examples_2026 :
    let split (c : Component) (used : Int) := let x := component p2026 c used; (x.free, x.taxable, x.base, x.cash)
    [split ⟨.salary, 40000, 0⟩ 0, split ⟨.reward, 1000, 0⟩ 0, split ⟨.severance, 40000, 0⟩ 0, split ⟨.sickness, 5000, 3000⟩ 9999,
     split ⟨.taxableBenefit, 1000, 0⟩ 0] =
      [(0, 40000, 40000, 40000), (0, 1000, 1000, 1000), (0, 40000, 0, 40000), (3000, 2000, 2000, 5000), (0, 1000, 1000, 0)] ∧
    [split ⟨.savings, 10000, 0⟩ 45000, split ⟨.mandatorySavings, 10000, 0⟩ 60000, split ⟨.leisure, 10000, 0⟩ 20000] =
      [(5000, 5000, 5000, 0), (0, 10000, 10000, 0), (4483.5, 5516.5, 5516.5, 0)] := by decide +kernel

/-- § 6 odst. 9 pism. d) a m): limit se cerpa u kazdeho platce zvlast podle mesicu a v jednom mesici podle poradi zadani.
V roce 2024 maji zdravotni plneni a rekreace spolecny limit 21 983,50 Kc. Povinny prispevek na sporeni cerpa stejny limit jako
dobrovolny. -/
theorem shared_limits :
    let taxed (p : Params) (jobs : List Job) := (earnings p jobs).map fun e => (e.month, e.contract, e.parts.map (·.taxable))
    let year := [job 1 1 1 .regular [⟨.salary, 30000, 0⟩, ⟨.medical, 15000, 0⟩], job 1 1 2 .regular [⟨.leisure, 10000, 0⟩]]
    taxed p2026 [job 1 1 2 .regular [⟨.leisure, 20000, 0⟩], job 1 2 1 .regular [⟨.leisure, 20000, 0⟩],
        job 1 3 1 .dpp [⟨.leisure, 10000, 0⟩], job 2 4 1 .regular [⟨.leisure, 20000, 0⟩]] =
      [(1, 2, [0]), (1, 3, [5516.5]), (1, 4, [0]), (2, 1, [20000])] ∧
    taxed p2024 year = [(1, 1, [30000, 0]), (2, 1, [3016.5])] ∧ taxed p2025 year = [(1, 1, [30000, 0]), (2, 1, [0])] ∧
    taxed p2026 [job 1 1 1 .regular [⟨.mandatorySavings, 30000, 0⟩], job 1 1 2 .regular [⟨.savings, 30000, 0⟩]] =
      [(1, 1, [0]), (2, 1, [10000])] := by decide +kernel

/-! ## Ucast na pojisteni -/

/-- § 7 odst. 1 zakona c. 187/2006 Sb.: zamestnani maleho rozsahu ma v roce 2026 sjednano mene nez 4 500 Kc za mesic, nebo
nema prijem sjednany vubec. Dohoda o provedeni prace mezi ne nepatri. -/
theorem small_employment_2026 :
    let check (kind : Kind) (agreed : Option Int) (insuredSalary := false) :=
      small p2026 { job 1 1 1 kind [] with agreed, insuredSalary }
    [check .dpc none, check .dpc (some 4499), check .dpc (some 4500), check .regular (some 4499)] = [true, true, false, true] ∧
    [check .dpp none, check .dpp (some 4499), check .dpc none (insuredSalary := true)] = [false, false, false] := by
  decide +kernel

/-- § 7 odst. 2 az 4 a § 7a zakona c. 187/2006 Sb., § 5 pism. a) body 3 a 6 zakona c. 48/1997 Sb.: ucast na socialnim a zdravotnim
pojisteni v roce 2026. U platce se scitaji dohody o provedeni prace (hranice 12 000 Kc) a zvlast ostatni zamestnani maleho rozsahu
(4 500 Kc). Zdravotni pojisteni z DPC se k malemu pracovnimu pomeru neprihlizi a pracovni pomer ho zaklada vzdy. -/
theorem participation_2026 :
    let rows := earnings p2026 [
      job 1 1 1 .dpp (pay 7000), job 1 2 1 .dpp (pay 5000), job 1 3 1 .dpc (pay 2500), job 1 4 1 .regular (pay 2000),
      job 2 5 1 .dpp (pay 11999), job 2 6 1 .dpc (pay 4499), { job 3 7 1 .regular [] with agreed := some 40000 },
      job 3 8 1 .dpc (pay 4500)]
    rows.map (fun e => (e.contract, social p2026 rows e, health p2026 rows e)) =
      [(1, true, true), (2, true, true), (3, true, false), (4, true, true), (5, false, false), (6, false, false),
       (7, true, true), (8, true, true)] := by decide +kernel

/-- § 7 odst. 3 a § 7a odst. 2 zakona c. 187/2006 Sb.: odmena zuctovana po skonceni dohody se pocita do mesice, ve kterem skoncila. -/
theorem late_reward_2026 :
    let rows := earnings p2026 [job 1 1 3 .dpp (pay 8000), { job 1 2 4 .dpp (pay 4000) with days := [], ended := some 3 },
      job 1 3 4 .dpp (pay 8000)]
    rows.map (fun e => (e.contract, social p2026 rows e, health p2026 rows e)) = [(1, true, true), (2, true, true), (3, false, false)] := by
  decide +kernel

/-! ## Prohlaseni, mesicni zaklady a soubeh platcu -/

/-- § 38k odst. 3 a 6: na stejne dny ma prohlaseni jen jeden platce a mesicni slevu uplatni v mesici jediny. U navazujicich
zamestnani lze podepsat obe prohlaseni, slevu ale pouzije jen jedno. -/
theorem declaration_examples :
    let first := { job 1 1 1 .regular [] with days := List.range' 1 15, signed := true, claim := true }
    let next (payer day : Nat) (signed claim : Bool) := { job payer 2 1 .regular [] with days := List.range' day 28, signed, claim }
    [next 2 16 true false, next 2 16 true true, next 2 10 true false, next 2 10 false false, next 1 10 true false, next 1 10 true true,
      { next 2 10 true true with month := 2 }].map (fun b => (declarations first b, declarations b first)) =
      [(true, true), (false, false), (false, false), (true, true), (true, true), (false, false), (true, true)] := by
  decide +kernel

/-- § 6 odst. 4 a § 38h odst. 1: mesicni soucty jednoho platce. Dohody o provedeni prace stoji zvlast. Pul koruny nad limitem rekreace
zaokrouhli zaklad nahoru. Bez uplatnene slevy nese skupina prazdne osobni udaje. -/
theorem group_example_2026 :
    let rows := earnings p2026 [
      { job 1 1 1 .regular [⟨.salary, 30000, 0⟩, ⟨.leisure, 24484, 0⟩] with
        agreed := some 30000, signed := true, claim := true, personal := { ztpp := true } },
      { job 1 2 1 .dpp (pay 5000) with days := [29, 30] },
      job 2 3 1 .dpp [⟨.reward, 12000, 0⟩, ⟨.leisure, 24484, 0⟩], { job 1 1 2 .regular (pay 31000) with agreed := some 30000 }]
    let gs := groups p2026 rows
    gs.map (fun g => (g.payer, g.month)) = [(some 1, 1), (some 2, 1), (some 1, 2)] ∧
    gs.map (fun g => (g.wage, g.agreement)) = [(30001, 5000), (0, 12001), (31000, 0)] ∧
    gs.map (fun g => (g.socialBase, g.healthBase)) = [(30001, 30001), (12001, 12001), (31000, 31000)] ∧
    gs.map (·.covered) = [List.range' 1 28, List.range' 1 28, List.range' 1 28] ∧
    gs.map (fun g => (g.signed, g.claim, g.personal.ztpp, g.personal.spouseIncome)) =
      [(true, true, true, 0), (false, false, false, 0), (false, false, false, 0)] := by decide +kernel

/-- § 38g odst. 2 za rok 2026: soubeh je mzda od dvou platcu za tytez dny. Navazujici zamestnani, dva vztahy u jednoho platce ani
prijem zdaneny srazkou podle § 6 odst. 4 ho nezalozi. S prohlasenim staci koruna. -/
theorem concurrent_2026 :
    let main := { job 1 1 1 .regular (pay 40000) with days := List.range' 1 15, signed := true }
    let second (payer : Nat) (kind : Kind) (value : Int) (signed := false) (day := 10) (month := 1) :=
      { job payer 2 month kind (pay value) with days := List.range' day 10, signed }
    let check (b : Job) := let rows := earnings p2026 [main, b]; concurrent p2026 (groups p2026 rows)
    [check (second 2 .regular 40000), check (second 2 .regular 40000 (day := 16)), check (second 1 .regular 40000),
     check (second 2 .regular 40000 (month := 2))] = [true, false, false, false] ∧
    [check (second 2 .dpp 11999), check (second 2 .dpp 12000), check (second 2 .dpc 4499), check (second 2 .dpc 4500)] =
      [false, true, false, true] ∧
    [check (second 2 .dpp 0 (signed := true)), check (second 2 .dpp 1 (signed := true)), check (second 2 .regular 1 (signed := true))] =
      [false, true, true] := by decide +kernel

private def monthly (p : Params) (jobs : List Job) : List Group := groups p (earnings p jobs)

/-! ## Pojistne za mesic -/

/-- § 3 odst. 6, 8 a 9 zakona c. 592/1992 Sb.: minimum 22 400 Kc v roce 2026 se krati na pojistene dny. Soubezne dny u dvou platcu
se pocitaji jednou, vyjmute dny a dny s platbou statu vypadnou. OSVC se zalohami z minima ho v zamestnani nema. -/
theorem minimum_2026 :
    let work (payer first count : Nat) := { job payer payer 4 .regular [] with days := List.range' first count, agreed := some 30000 }
    let low (jobs : List Job) (c : Coverage) := minimum p2026 c (monthly p2026 jobs)
    let april : Coverage := { month := 4, days := 30 }
    [low [work 1 1 30] april, low [work 1 1 15] april, low [work 1 1 20, work 2 11 20] april] = [22400, 11200, 22400] ∧
    [low [work 1 1 30] { april with excluded := List.range' 1 6 }, low [work 1 1 30] { april with state := List.range' 1 15 },
     low [work 1 1 30] { april with excluded := List.range' 10 11, state := List.range' 16 15 }] = [17920, 11200, 6720] ∧
    [low [work 1 1 30] { april with business := true }, low [work 1 1 30] { april with legacy := some .none },
     low [work 1 1 30] { april with legacy := some .employee }] = [0, 0, 22400] := by decide +kernel

/-- § 3 odst. 10 zakona c. 592/1992 Sb.: doplatek je 13,5 % z jedineho spolecneho rozdilu, zaokrouhlene nahoru. -/
theorem supplement_examples :
    [supplement 22400 [10000, 5001], supplement 22400 [12400, 10000], supplement 22400 [30000]] = [999, 0, 0] := by decide +kernel

private def may : Coverage := { month := 5, days := 31 }

private def wage (payer : Nat) (value : Int) (days := 31) : Job :=
  { job payer payer 5 .regular (pay value) with days := List.range' 1 days, agreed := some 30000 }

/-- Pojistne firmy, pojistne zamestnance, zaklad zdravotniho pojisteni a doplatek u kazdeho platce. Odmitnuty vstup da prazdny
seznam. -/
private def topUps (jobs : List Job) (c : Coverage) : List (Int × Int × Int × Int) :=
  match contributions p2026 (monthly p2026 jobs) [] c with
  | .ok rows => rows.map fun i => (i.company, i.employee, i.health.base, i.health.topUp)
  | .error _ => []

/-- § 3 odst. 10 zakona c. 592/1992 Sb. za kveten 2026: doplatek do minima plati zamestnanec, pri prekazce na strane zamestnavatele
zamestnavatel. U dvou platcu ho odvede ten zvoleny. Bez volby a s cizim platcem se nepocita nic. -/
theorem health_top_up_2026 :
    let alone (c : Coverage) := topUps [wage 1 15000] c
    [alone may, alone { may with obstacle := true }, alone { may with legacy := some .employer },
     alone { may with legacy := some .none }] =
      [[(5070, 2739, 22400, 999)], [(6069, 1740, 22400, 999)], [(6069, 1740, 22400, 999)], [(5070, 1740, 15000, 0)]] ∧
    [none, some 2, some 3].map (fun via => topUps [wage 1 10000, wage 2 5000] { may with via }) =
      [[], [(3380, 1160, 10000, 0), (1690, 1579, 12400, 999)], []] := by decide +kernel

/-- Mzdy, ktere dohromady dosahnou minima, doplatek nemaji a platce se nevoli. Chybi-li koruna, doplati se koruna. Kdo nastoupil
na 17 dnu z 31, ma minimum 12 283,87 Kc, zaklad se zaokrouhli nahoru. -/
theorem health_top_up_limits_2026 :
    [topUps [wage 1 12400, wage 2 10000] may, topUps [wage 1 12399, wage 2 10000] may] =
      [[(4192, 1439, 12400, 0), (3380, 1160, 10000, 0)], []] ∧
    [topUps [wage 1 22399] may, topUps [wage 1 30000] may, topUps [wage 1 10000 (days := 17)] may] =
      [[(7571, 2600, 22400, 1)], [(10140, 3480, 30000, 0)], [(3380, 1469, 12284, 309)]] := by decide +kernel

/-- § 15a odst. 1 a odst. 2 pism. a) zakona c. 589/1992 Sb.: rocni maximum 2 350 416 Kc se u kazdeho platce nacita zvlast. Nad nim
se socialni pojistne neplati. -/
theorem annual_cap_2026 :
    let wage (payer month : Nat) (value : Int) := { job payer payer month .regular (pay value) with agreed := some 30000 }
    let jobs := [wage 1 1 2350000, wage 1 2 1000, wage 2 2 1000, wage 1 3 1000]
    let run (month : Nat) := (contributions p2026 (monthly p2026 jobs) [] { month, days := 28, business := true }).toOption.map
      (·.map fun i => (i.socialCharged, i.companySocial, i.employeeSocial))
    [run 1, run 2, run 3] =
      [some [(2350000, 582800, 166850)], some [(416, 104, 30), (1000, 248, 71)], some [(0, 0, 0)]] := by decide +kernel

/-- § 15a odst. 2 pism. b) zakona c. 589/1992 Sb.: u vice platcu je preplatkem pojistne zamestnance z castky nad rocni maximum,
do roku 2023 sazbou 6,5 %. -/
theorem overpayment_examples :
    let wage (payer : Nat) (value : Int) := { job payer payer 1 .regular (pay value) with agreed := some 30000 }
    let refund (p : Params) (a b : Int) :=
      (contributions p (monthly p [wage 1 a, wage 2 b]) [] { month := 1, days := 31, business := true }).toOption.map (overpayment p)
    [refund p2026 2350416 10001, refund p2026 2000000 300000, refund p2023 1935552 10001] = [some 711, some 0, some 651] := by
  decide +kernel

/-- § 5a odst. 1 az 3 zakona c. 589/1992 Sb. a § 3 odst. 1 zakona c. 324/2025 Sb.: zachranar odpracoval v kvetnu 2026 polovinu hodin
jako zachranar, z poloviny mzdy se plati 29,8 %. Vznikne-li za mesic povinny prispevek 4 %, plati se vsude 24,8 %. -/
theorem raised_rate_2026 :
    let work := { job 1 1 5 .regular (pay 10000) with
      agreed := some 30000, special := some ⟨.rescue, some ⟨50, 100⟩⟩, shifts := [⟨8, 8, 3⟩] }
    [[], [⟨1, dayOf 2026 1 15⟩]].map (fun claims =>
      (contributions p2026 (monthly p2026 [work]) [] { month := 5, days := 31, business := true } claims).toOption.map
        (·.map fun i => (i.companySocial, i.employeeSocial, i.savingsDue))) = [some [(2730, 710, 0)], some [(2480, 710, 400)]] := by
  decide +kernel

/-! ## Slevy na socialnim pojistnem -/

private def claim (kind : Discount) (payer : Nat) (contract : Option Nat) (first : Std.Time.PlainDate)
    (last notice : Option Std.Time.PlainDate := none) : DiscountClaim :=
  { kind, payer, contract, first, last, notice }

private def judged (xs : List AppliedDiscount) : List (List DiscountObstacle × Int) := xs.map fun x => (x.obstacles, x.base)

/-- § 7b, § 7e a § 7g zakona c. 589/1992 Sb. za kveten 2026 z prijmu 20 000 Kc: pojistne firmy a zamestnance po sleve a obe slevy. -/
theorem discounts_2026 :
    let work (kind : Kind) := { job 1 1 5 kind (pay 20000) with
      days := List.range' 1 31, agreed := some 20000, hours := { weekly := 20, paid := 80, worked := 80 } }
    let run (kind : Kind) (claims : List DiscountClaim) :=
      (contributions p2026 (monthly p2026 [work kind]) claims { month := 5, days := 31, business := true }).toOption.map
        (·.map fun i => (i.companySocial, i.employeeSocial, i.companyDiscount, i.employeeDiscount))
    let may := dayOf 2026 5 1
    [run .regular [], run .regular [claim (.employer .child) 1 (some 1) may], run .regular [claim .pensioner 1 none may],
     run .dpp [claim .seasonal 1 (some 1) may]] =
      [some [(4960, 1420, 0, 0)], some [(3960, 1420, 1000, 0)], some [(4960, 120, 0, 1300)], some [(4960, 0, 0, 1420)]] := by
  decide +kernel

/-- § 7b odst. 1 zakona c. 589/1992 Sb.: slevu za firmu pocita jen ze zamestnancu, za ktere ji uplatnuje. Sleva samotneho duchodce
do spolecneho zakladu nepatri. -/
theorem employer_discount_base_2026 :
    let work := { job 1 1 5 .regular (pay 20000) with
      days := List.range' 1 31, agreed := some 20000, hours := { weekly := 20, paid := 80, worked := 80 } }
    let run (claims : List DiscountClaim) :=
      (contributions p2026 (monthly p2026 [work]) claims { month := 5, days := 31, business := true }).toOption.map
        (·.map (·.employerDiscountBase))
    let may := dayOf 2026 5 1
    [run [], run [claim (.employer .child) 1 (some 1) may], run [claim .pensioner 1 none may]] =
      [some [0], some [20000], some [0]] := by
  decide +kernel

/-- § 7a odst. 4 a 5 zakona c. 589/1992 Sb.: slevu za zamestnance ma jen zamestnavatel, ktery zamer oznamil drive. Pri stejnem dni
rozhoduje poradi zadani, narok mimo posuzovany mesic se nepocita. -/
theorem first_employer_2026 :
    let work (payer : Nat) := { job payer payer 6 .regular (pay 20000) with agreed := some 20000 }
    let from_ (payer : Nat) (notice : Std.Time.PlainDate) (last : Option Std.Time.PlainDate := none) :=
      claim (.employer .child) payer (some payer) (dayOf 2026 6 1) last (some notice)
    let first (claims : List DiscountClaim) := firstEmployer p2026 (monthly p2026 [work 1, work 2]) claims
    let (early, late) := (dayOf 2026 5 10, dayOf 2026 5 20)
    [first [from_ 1 late, from_ 2 early], first [from_ 2 early, from_ 1 late], first [from_ 1 early, from_ 2 early],
     first [from_ 1 late, from_ 2 early (some (dayOf 2026 5 31))], first []] = [some 2, some 2, some 1, some 1, none] := by
  decide +kernel

/-- § 7a odst. 2 a 4 a § 7b odst. 2 a 3 zakona c. 589/1992 Sb.: sleva za zamestnance se pocita jednou, nejvyse ze zakladu, ze ktereho
se pojistne plati. Pracovni pomer bez ucasti na pojisteni zaklad neda. -/
theorem employer_relief_2026 :
    let work (payer : Nat) (items : List Component) (agreed : Int) := { job payer payer 6 .regular items with
      agreed := some agreed, hours := { weekly := 20, paid := 80, worked := 80 } }
    let from_ (ground : SocialniPojistne.Zamestnanec.Ground) (payer : Nat) (notice : Std.Time.PlainDate) :=
      claim (.employer ground) payer (some payer) (dayOf 2026 6 1) none (some notice)
    let (early, late) := (dayOf 2026 5 10, dayOf 2026 5 20)
    let run (jobs : List Job) (claims : List DiscountClaim) (charged : Int) :=
      let rows := earnings p2026 jobs; let gs := groups p2026 rows
      gs.map fun g => judged (employerRelief p2026 rows 30 gs claims g charged)
    let part := work 1 [⟨.salary, 20000, 0⟩, ⟨.leisure, 24484, 0⟩] 20000
    [run [part] [from_ .child 1 late, from_ .over55 1 late] 20001, run [part] [from_ .child 1 late] 5000,
     run [work 1 (pay 2000) 2000] [from_ .child 1 late] 2000] = [[[([], 20001), ([.used], 0)]], [[([], 5000)]], [[([.noBase], 0)]]] ∧
    run [part, work 2 (pay 10000) 20000] [from_ .child 1 late, from_ .child 2 early] 20001 = [[([.otherEmployer], 0)], [([], 10000)]] := by
  decide +kernel

/-- § 7f a § 7g zakona c. 589/1992 Sb.: kazda sezonni dohoda ma vlastni slevu a do limitu 48 500 Kc se pocitaji jen ony. Doplatek
v cervenci se posuzuje podle dnu dohody v cervnu, kdy skoncila. Dohoda bez ucasti na pojisteni slevu neda ani vedle pojisteneho
pomeru. -/
theorem seasonal_relief_2026 :
    let june (contract : Nat) (items : List Component) (count := 28) :=
      { job 1 contract 6 .dpp items with days := List.range' 1 count }
    let late := { job 1 1 7 .dpp (pay 2000) with days := [], ended := some 6 }
    let rows := earnings p2026 [{ job 1 1 5 .dpp (pay 10000) with days := List.range' 1 31 }, june 1 (pay 10000) 20,
      june 2 [⟨.reward, 5000, 0⟩, ⟨.leisure, 24484, 0⟩], june 3 (pay 40000), late, job 2 4 6 .dpp (pay 8000),
      { job 2 5 6 .regular (pay 30000) with agreed := some 30000 }]
    let season (payer contract : Nat) (last : Option Std.Time.PlainDate := none) :=
      claim .seasonal payer (some contract) (dayOf 2026 4 1) last
    let run (payer month : Nat) (claims : List DiscountClaim) (charged : Int) :=
      ((groups p2026 rows).filter fun g => g.payer == some payer && g.month == month).map fun g =>
        judged (seasonalRelief p2026 rows claims g charged)
    let own := [season 1 1 (some (dayOf 2026 6 20)), season 1 2, claim (.employer .child) 1 (some 1) (dayOf 2026 4 1)]
    [run 1 6 own 55001, run 1 6 own 3000, run 1 6 [season 1 1, season 1 3] 55001] =
      [[[([], 10000), ([], 5001)]], [[([], 3000), ([], 3000)]], [[([.income], 0), ([.income], 0)]]] ∧
    [run 1 7 own 2000, run 1 7 [season 1 1 (some (dayOf 2026 6 15))] 2000, run 2 6 [season 2 4] 30000] =
      [[[([], 2000)]], [[([.conditions], 0)]], [[([.noBase], 0)]]] := by decide +kernel

/-- § 7d a § 7e zakona c. 589/1992 Sb.: sleva starobniho duchodce se pocita ze vsech prijmu u platce, jejichz mesic splnuje podminky.
Prijem po skonceni zamestnani se posuzuje podle mesice skonceni. -/
theorem pensioner_relief_2026 :
    let rows := earnings p2026 [{ job 1 1 7 .regular (pay 30000) with agreed := some 30000 },
      { job 1 2 7 .regular [⟨.salary, 5000, 0⟩, ⟨.leisure, 24484, 0⟩] with agreed := some 30000, days := [], ended := some 6 },
      job 2 3 7 .dpp (pay 5000)]
    let run (payer : Nat) (firsts : List Std.Time.PlainDate) (charged : Int) :=
      ((groups p2026 rows).filter (·.payer == some payer)).map fun g =>
        judged (pensionerRelief p2026 rows (firsts.map (claim .pensioner payer none ·)) g charged)
    [run 1 [dayOf 2026 1 1, dayOf 2026 7 1] 35001, run 1 [dayOf 2026 7 1] 35001, run 1 [dayOf 2026 1 1] 1000,
     run 1 [dayOf 2026 7 10] 35001, run 2 [dayOf 2026 1 1] 0] =
      [[[([], 35001), ([.used], 0)]], [[([], 30000)]], [[([], 1000)]], [[([.conditions], 0)]], [[([.noBase], 0)]]] := by
  decide +kernel

/-- § 23o zakona c. 589/1992 Sb.: vedle slevy u sezonni dohody uz sleva starobniho duchodce u platce nenalezi. Kdyz sezonni
sleva neprojde, sleva starobniho duchodce zustane. -/
theorem employee_relief_2026 :
    let run (season : Int) :=
      let rows := earnings p2026 [{ job 1 1 6 .regular (pay 30000) with agreed := some 30000 }, job 1 2 6 .dpp (pay season)]
      (groups p2026 rows).map fun g =>
        judged (employeeRelief p2026 rows [claim .pensioner 1 none (dayOf 2026 1 1), claim .seasonal 1 (some 2) (dayOf 2026 4 1)]
          g g.socialBase)
    [run 20000, run 48501] = [[[([], 20000), ([.used], 0)]], [[([.income], 0), ([], 78501)]]] := by decide +kernel

/-! ## Zvlastni cinnosti a prispevek na sporeni -/

/-- § 5a odst. 2 zakona c. 589/1992 Sb.: mesic bez odpracovane hodiny a doplatek po skonceni prebiraji pomer z posledniho mesice
s praci v temze vztahu. Pozdejsi mesice ani jine vztahy se nepouziji. -/
theorem special_work_months :
    let work (payer contract month : Nat) (hours : Option (Rat × Rat)) := { job payer contract month .regular (pay 30000) with
      special := hours.map fun (special, worked) => ⟨.rescue, some ⟨special, worked⟩⟩ }
    let rows := earnings p2026 [work 1 1 3 (some (40, 160)), work 1 1 4 (some (0, 0)), work 1 1 6 (some (80, 100)), work 1 2 4 none,
      work 2 3 4 none, { work 1 1 5 none with days := [], ended := some 4 }]
    rows.map (fun e => (e.month, e.contract, (specialWork rows e).bind (·.hours) |>.map fun h => (h.special, h.worked))) =
      [(3, 1, some (40, 160)), (4, 1, some (40, 160)), (4, 2, none), (4, 3, none), (5, 1, some (40, 160)), (6, 1, some (80, 100))] := by
  decide +kernel

/-- § 5a odst. 1 az 3 a § 15a odst. 4 zakona c. 589/1992 Sb.: rozdeleni zakladu mezi beznou sazbu, zachranare a ctvrtou kategorii.
Rocni maximum omezi vztahy v poradi zadani. Zvysena sazba plati u zachranaru od roku 2023, u ctvrte kategorie od roku 2025
a s povinnym prispevkem na sporeni se neplati. -/
theorem bases_examples :
    let work (contract : Nat) (special : Option Activity) (items := pay 8000) : Job :=
      { job 1 contract 1 .regular items with agreed := some 30000, special := special.map (⟨·, none⟩) }
    let run (p : Params) (jobs : List Job) (charged savings : Int) :=
      let rows := earnings p jobs
      (groups p rows).map fun g => let b := bases p rows g charged savings; (b.ordinary, b.rescue, b.hazardous)
    let mixed := [work 1 none, work 2 (some .rescue)]
    [run p2026 mixed 16000 0, run p2026 mixed 10000 0, run p2026 mixed 16000 1] =
      [[(8000, 8000, 0)], [(8000, 2000, 0)], [(16000, 0, 0)]] ∧
    run p2026 [work 1 (some .hazardous) [⟨.salary, 30000, 0⟩, ⟨.leisure, 24484, 0⟩]] 30001 0 = [(0, 0, 30001)] ∧
    [p2022, p2023].map (run · [work 1 (some .rescue)] 8000 0) = [[(8000, 0, 0)], [(0, 8000, 0)]] ∧
    [p2024, p2025].map (run · [work 1 (some .hazardous)] 8000 0) = [[(8000, 0, 0)], [(0, 0, 8000)]] := by decide +kernel

/-- § 3 odst. 3 zakona c. 324/2025 Sb.: prispevek je prijmem u prvniho vztahu s platcem v mesici platby. Kdyz uz zadny netrva,
vznikne prijem po skonceni vztahu z minuleho mesice. -/
theorem receive_savings_examples :
    let jobs := [job 1 1 1 .regular (pay 1000), job 2 2 3 .regular (pay 2000), job 1 3 3 .dpc (pay 5000)]
    let paid (month : Nat) := ((receiveSavings jobs (some 1) month 700).map fun j => (j.contract, j.month, j.ended, j.items.map (·.value)))
    [paid 1, paid 4, paid 6] =
      [[(1, 1, none, [1000, 700]), (2, 3, none, [2000]), (3, 3, none, [5000])],
       [(1, 1, none, [1000]), (2, 3, none, [2000]), (3, 3, none, [5000]), (3, 4, some 3, [700])],
       [(1, 1, none, [1000]), (2, 3, none, [2000]), (3, 3, none, [5000])]] := by decide +kernel

/-- Prispevek zaplaceny po skonceni vztahu nema dny, hodiny, prohlaseni ani osobni udaje. -/
theorem late_savings_plain :
    let last := { job 1 3 3 .dpc (pay 5000) with
      agreed := some 5000, signed := true, claim := true, personal := { spouseIncome := 9 }
      hours := { weekly := 20, paid := 80, worked := 80 } }
    let late := (receiveSavings [last] (some 1) 4 700).drop 1
    late.map (fun j => (j.payer, j.kind == .dpc, j.agreed)) = [(some 1, true, some 5000)] ∧
    late.map (fun j => (j.days, j.signed, j.claim, j.personal.spouseIncome)) = [([], false, false, 0)] ∧
    late.map (fun j => (j.hours.weekly, j.hours.paid, j.hours.worked)) = [(0, 0, 0)] ∧
    late.map (·.items.map (·.entitlement)) = [[0]] := by decide +kernel

/-- § 3 odst. 1 a 3 zakona c. 324/2025 Sb.: prispevek 4 % za leden az listopad 2027 prijde zamestnanci v dalsim mesici, prosincovy
az v lednu 2028. Zamestnanci bez naroku nic nepribude. -/
theorem with_savings_2027 :
    let work (payer month : Nat) (value : Int) := { job payer payer month .regular (pay value) with
      agreed := some 40000, shifts := [⟨8, 8, 3⟩] }
    let jobs := [work 1 1 40000, work 1 2 25, work 2 2 20000, work 1 11 40000, work 1 12 40000]
    (withSavings p2027 [⟨1, dayOf 2026 6 1⟩] jobs).map (fun j => (j.payer, j.month, j.ended, j.items.map (·.value))) =
      [(some 1, 1, none, [40000]), (some 1, 2, none, [25, 1600]), (some 2, 2, none, [20000]), (some 1, 11, none, [40000]),
       (some 1, 12, none, [40000, 1600]), (some 1, 3, some 2, [1])] := by decide +kernel

/-! ## Rocni zuctovani -/

/-- § 38ch odst. 1 a § 38g: priznani brani zuctovani jen z duvodu, ktery ho opravdu uklada. -/
theorem filing_blocks_settlement :
    [FilingReason.solidarityTax, .loss, .grossIncome, .otherIncome, .concurrent, .unsigned, .failedFlat].all mustFile = true ∧
    [FilingReason.lowIncome, .employeeExemption, .flatTax, .needEmployers, .needDeclarations].any mustFile = false := by decide

/-- § 38ch odst. 1 a 3: kazda prekazka zuctovani se uvede zvlast. Soubeh a chybejici prohlaseni se neopakuji jako povinnost podat
priznani. -/
theorem settlement_obstacles :
    let fine : SettlementFacts := { wage := 1, concurrent := false, signed := true, filing := .employeeExemption }
    [obstacles fine, obstacles { fine with wage := 0 }, obstacles { fine with concurrent := true, filing := .concurrent },
     obstacles { fine with signed := false, filing := .unsigned }, obstacles { fine with filing := .otherIncome }] =
      [[], [.noWage], [.concurrent], [.unsigned], [.mustFile]] ∧
    [obstacles { fine with willFile := true }, obstacles { fine with requested := false }, obstacles { fine with documents := false }] =
      [[.willFile], [.notRequested], [.noDocuments]] := by decide

/-- § 38k odst. 6: podepsana prohlaseni u dvou platcu na tytez dny. Navazujici dny, jiny mesic, stejny platce ani nepodepsane
prohlaseni nevadi. -/
theorem declared_once :
    let first := { job 1 1 1 .regular (pay 20000) with days := List.range' 1 15, signed := true }
    let check (payer month day : Nat) (signed : Bool) :=
      declaredOnce (monthly p2026 [first, { job payer 2 month .regular (pay 20000) with days := List.range' day 10, signed }])
    [check 2 1 10 true, check 2 1 16 true, check 2 2 10 true, check 1 1 10 true, check 2 1 10 false] = [false, true, true, true, true] := by
  decide +kernel

/-- § 38k odst. 7: dodatecne prohlaseni se prida jen u vyjmenovanych platcu a drivejsi podpis zustane. -/
theorem signed_later :
    let gs := monthly p2026 [job 1 1 1 .regular (pay 20000), job 2 2 1 .regular (pay 20000),
      { job 3 3 1 .regular (pay 20000) with signed := true }]
    [[], [1]].map (fun late => gs.map fun g => (g.signedLater late).signed) = [[false, false, true], [true, false, true]] := by
  decide +kernel

deriving instance DecidableEq for Transition, SelfEmployed, CapitalPayment, Capital, Rent, Transfers, PropertyIncome, DerivativeIncome,
  ReceivedGift, Other, Deductions, PriorLoss, Child, PreschoolPlacement, Personal, Taxpayer

/-- § 38ch odst. 4 a § 35d odst. 6: zuctovani vidi jen mzdu, nezdanitelne casti a osobni udaje. Dalsi prijmy ani ztraty do nej
nevstoupi. -/
theorem settlement_sees_wages :
    wagesOnly {
      employment := 500000, employerPremium := 9, withheld := true, deductions := { gifts := 7000 }, personal := { ztpp := true }
      selfEmployed := { trade := 100000 }, capital := { other := 5000 }, rent := { income := 60000 }, other := { occasional := 9000 } } =
      { employment := 500000, employerPremium := 9, deductions := { gifts := 7000 }, personal := { ztpp := true } } := by
  decide +kernel

/-- § 35d odst. 7 az 9: rozdil na dani a rozdil na bonusu se sectou. Do 50 Kc vcetne se nevyplaci nic, nedoplatek na jednom z nich snizi
druhy. -/
theorem payout_examples :
    [⟨1000, 200⟩, ⟨-100, 400⟩, ⟨400, -100⟩, ⟨30, 20⟩, ⟨31, 20⟩, ⟨-500, 100⟩].map (fun s : Settlement => (s.payout, s.refund, s.topUp)) =
      [(1200, 1000, 200), (300, 0, 300), (300, 300, 0), (0, 0, 0), (51, 31, 20), (0, 0, 0)] := by decide +kernel

/-- § 35d odst. 8 a § 38h odst. 9: po vyplacenem doplatku zbyde poplatnikovi presne rocni dan po bonusu. -/
theorem settled_wage_tax (p : Params) (t : Taxpayer) (withheld bonuses : Int)
    (eligible : bonusIncomeThreshold p ≤ bonusIncome (wagesOnly t)) (paid : 0 < (settle p t withheld bonuses).payout) :
    let r := compute p (wagesOnly t)
    finalWageTax { withheld, bonuses } (settle p t withheld bonuses).payout = r.taxAfterCredits - r.childCredit - r.annualBonus := by
  have total : (settle p t withheld bonuses).payout = (settle p t withheld bonuses).total := by
    revert paid; unfold Settlement.payout; split <;> simp
  rw [total]
  simp only [finalWageTax, Settlement.total, settle, eligible, ite_true]
  omega

/-- Bez priznani a bez doplatku zustanou poplatnikovi srazene zalohy po vsech vyplacenych castkach. -/
theorem final_wage_tax_example : finalWageTax { withheld := 50000, refunded := 1000, bonuses := 2000 } 500 = 46500 := by decide

end CzLaw.Zdp.Mzdy
