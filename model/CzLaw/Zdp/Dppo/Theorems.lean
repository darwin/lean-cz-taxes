import CzLaw.Zdp.Dppo.Payments

/-! Co musi platit pro dan firmy, upravy vysledku, ztraty a vyplaty podilu. Ktere zmeny vypoctu vety odmitnou,
overuje `tools/mutate_rules.py`. -/

namespace CzLaw.Zdp.Dppo

open Std.Time DanovyRad.Deadlines

/-! ## Vymereni -/

/-- Upraveny vysledek se rozdeli na zaklad, odecet ztrat a novou ztratu. Zaklad a nova ztrata nevzniknou zaroven. -/
theorem assess_balance (profit : Int) (policy : Policy) (period : Dpfo.Period) :
    let r := assess profit policy period
    r.adjusted = profit + policy.adjustment ∧ r.adjusted = r.base + r.deduction - r.loss ∧
    0 ≤ r.base ∧ 0 ≤ r.loss ∧ 0 ≤ r.deduction ∧ (r.loss = 0 ∨ r.base = 0 ∧ r.deduction = 0) := by
  have h := Dpfo.loss_total_bounds
  simp only [assess]
  generalize (profit : Rat) + policy.adjustment = a
  have h0 : (0 : Rat) ≤ max a 0 := by grind
  have b : 0 ≤ ((forward (max a 0) policy.losses).map (·.used)).sum ∧
      ((forward (max a 0) policy.losses).map (·.used)).sum ≤ max a 0 := h _ _ _ h0
  grind

/-- Dan ze zakladu v celych tisicich. Kazdy cely tisic samostatneho zakladu stoji 150 Kc a zbytek pod tisic nic. -/
theorem assess_tax (profit thousands rest : Int) (policy : Policy) (period : Dpfo.Period)
    (ht : 0 ≤ thousands) (hr : 0 ≤ rest ∧ rest < 1000) (hs : policy.separate = 1000 * thousands + rest) :
    let r := assess profit policy period
    (r.rounded : Rat) ≤ r.base ∧ r.base < r.rounded + 1000 ∧ r.rounded % 1000 = 0 ∧
    100 * r.ordinary = r.rounded * corporateRate period ∧ r.separate = 150 * thousands ∧
    r.tax = r.ordinary + 150 * thousands := by
  have nonneg := (assess_balance profit policy period).2.2.1
  simp only [assess] at nonneg ⊢
  generalize max ((profit : Rat) + policy.adjustment) 0 -
    ((forward (max ((profit : Rat) + policy.adjustment) 0) policy.losses).map (·.used)).sum = b at nonneg ⊢
  have lower : (b.floor : Rat) ≤ b := Rat.floor_le b
  have upper : b < ((b.floor + 1 : Int) : Rat) := Rat.lt_floor_add_one b
  have whole : 0 ≤ b.floor := Rat.le_floor_iff.mpr (by simpa using nonneg)
  have h1 : corporateBase b.floor ≤ b.floor := by simp only [corporateBase, corporateRounding, pos]; omega
  have h2 : b.floor + 1 ≤ corporateBase b.floor + 1000 := by simp only [corporateBase, corporateRounding, pos]; omega
  have h3 : corporateBase b.floor % 1000 = 0 := by simp only [corporateBase, corporateRounding, pos]; omega
  have h4 : 100 * corporateTax b.floor period = corporateBase b.floor * corporateRate period := by
    simp only [corporateTax]
    generalize corporateBase b.floor = c at h3
    cases period <;> simp only [corporateRate] <;> omega
  have h5 : corporateBase policy.separate * separateRate / 100 = 150 * thousands := by
    rw [hs]; simp only [corporateBase, corporateRounding, separateRate, pos]; omega
  have h1' : ((corporateBase b.floor : Int) : Rat) ≤ (b.floor : Rat) := Rat.intCast_le_intCast.mpr h1
  have h2' : ((b.floor + 1 : Int) : Rat) ≤ ((corporateBase b.floor + 1000 : Int) : Rat) := Rat.intCast_le_intCast.mpr h2
  simp only [Rat.intCast_add] at h2' upper
  refine ⟨by grind, by grind, h3, h4, h5, by rw [h5]⟩

/-! ## Mzda spolecnika -/

/-- Mzda 300 000 Kc v roce 2026: rocni maximum 2 350 416 Kc vycerpa v osmem mesici, z nej se plati jen 250 416 Kc.
Zdravotni pojistne strop nema. Zaloha na dan se pocita kazdy mesic stejne. -/
theorem payroll_maximum_2026 :
    let w := payroll Dpfo.p2026 12 300000
    (w.gross, w.companySocial, w.employeeSocial, w.companyHealth, w.employeeHealth, w.withheldAdvances) =
      (12 * 300000, 7 * 74400 + 62104, 7 * 21300 + 17780, 12 * 27000, 12 * 13500, 12 * 54678) := by decide +kernel

/-- V roce 2020 se zaloha pocitala ze superhrube mzdy: 15 % z 66 900 Kc bez slevy 2 070 Kc. -/
theorem payroll_super_gross_2020 :
    let w := payroll Dpfo.p2020 12 50000
    (w.gross, w.companySocial, w.companyHealth, w.withheldAdvances) =
      (12 * 50000, 12 * 12400, 12 * 4500, 12 * (10035 - 2070)) := by decide +kernel

/-- § 3b zakona c. 592/1992 Sb.: kazdy mesic se mzdou usetri jedno mesicni pojistne osoby bez prijmu, cely rok se mzdou vsechno. -/
theorem uncovered_months (p : Dpfo.Params) {m : Nat} (h : m < 12) :
    uncoveredPremium p 12 = 0 ∧
      uncoveredPremium p m = uncoveredPremium p (m + 1) + ZdravotniPojistne.Obzp.monthlyPremium p true false false false := by
  simp only [uncoveredPremium, List.length_range]
  refine ⟨by simp, ?_⟩
  rw [show 12 - m = (12 - (m + 1)) + 1 by omega]
  generalize ZdravotniPojistne.Obzp.monthlyPremium p true false false false = x
  push_cast
  grind

/-! ## Rozdeleni zisku -/

/-- Zisk pred mzdou se beze zbytku rozdeli. Kazda koruna skonci u spolecnika, na jeho dani z prijmu, na srazce z podilu,
na dani firmy nebo na pojistnem ze mzdy, a co se nevyplati, zustane ve firme. Plati i pri ztrate a danovem bonusu. -/
theorem payout_conserved (p : Dpfo.Params) (profit : Int) (w : Payroll) (person : Dpfo.Personal) (policy : Policy) :
    let r := payout p profit w person policy
    profit = r.net + r.personalTaxAfterBonus + r.withholding + r.corporateTax +
      (w.companySocial + w.employeeSocial + w.companyHealth + w.employeeHealth) + r.retained := by
  simp only [payout, distribution, Payroll.cost]
  omega

/-- Totez pro castku, ze ktere si spolecnik v mesicich bez mzdy plati zdravotni pojisteni sam. -/
theorem coverage_conserved (p : Dpfo.Params) (profit : Int) (months : Nat) (wage : Int) (person : Dpfo.Personal)
    (covered : Bool) (policy : Policy) :
    let r := payoutAt p profit months wage person policy
    let w := r.payroll
    profit = netAfterCoverage p profit months wage person covered policy +
      (if covered then 0 else uncoveredPremium p (if wage = 0 then 0 else months)) +
      r.personalTaxAfterBonus + r.withholding + r.corporateTax +
      (w.companySocial + w.employeeSocial + w.companyHealth + w.employeeHealth) + r.retained := by
  have h := payout_conserved p profit (if wage = 0 then {} else payroll p months wage) person policy
  have e : (payoutAt p profit months wage person policy).payroll = if wage = 0 then {} else payroll p months wage := rfl
  simp only [netAfterCoverage, payoutAt] at h e ⊢
  rw [e]
  omega

/-! ## Upravy vysledku -/

/-- Prijem mimo zaklad a neuznany naklad: po uprave zbude vysledek, jako by polozka ve vysledku vubec nebyla.
`rest` je vysledek bez polozky. U odpisu zbude jen uznana cast. -/
theorem adjustment_removes (t : Term) (e : Entry) (rest : Rat) :
    (e.reason ∈ [Reason.outside, .exempt, .separate, .finalTax] → rest + e.amount + adjustment t e = rest) ∧
    (e.reason ∈ [Reason.related, .hospitality, .fine] → rest - e.amount + adjustment t e = rest) ∧
    (e.reason ∈ [Reason.taxable, .allowable] → adjustment t e = 0) ∧
    (e.reason = .depreciation → rest - e.amount + adjustment t e = rest - e.deductible) := by
  obtain ⟨id, reason, amount, origin, paid, linked, deductible⟩ := e
  cases reason <;> simp [adjustment] <;> grind

/-- Pojistne nebo smluvni pokuta zaplacene az v pozdejsim obdobi: vysledek obdobi vzniku se zvysi o celou castku,
vysledek obdobi platby se o ni snizi a jina obdobi se nezmeni. -/
theorem temporary_moves (origin payment other : Term) (e : Entry) (paid : PlainDate)
    (kind : e.reason ∈ [Reason.penalty, .insurance, .withheld]) (day : e.paid = some paid)
    (late : (paymentLimit e).toEpochDay.val < paid.toEpochDay.val)
    (first : e.origin.toEpochDay.val = origin.finish.toEpochDay.val)
    (second : payment.start.toEpochDay.val ≤ paid.toEpochDay.val ∧ paid.toEpochDay.val ≤ payment.finish.toEpochDay.val)
    (later : e.origin.toEpochDay.val ≠ payment.finish.toEpochDay.val)
    (otherOrigin : e.origin.toEpochDay.val ≠ other.finish.toEpochDay.val)
    (outside : paid.toEpochDay.val < other.start.toEpochDay.val ∨ other.finish.toEpochDay.val < paid.toEpochDay.val) :
    adjustment origin e = e.amount ∧ adjustment payment e = -e.amount ∧ adjustment other e = 0 := by
  obtain ⟨id, reason, amount, start, paid', linked, deductible⟩ := e
  simp only at *
  subst day
  have noOther : ¬(other.start.toEpochDay.val ≤ paid.toEpochDay.val ∧ paid.toEpochDay.val ≤ other.finish.toEpochDay.val) := by omega
  have moved := first ▸ later
  have elsewhere := first ▸ otherOrigin
  cases reason <;> simp at kind <;> simp [adjustment, first, second, moved, elsewhere, noOther] <;> grind

/-- Nezaplacene pojistne nebo pokuta zvysi vysledek jen v obdobi vzniku. -/
theorem temporary_unpaid (t : Term) (e : Entry) (kind : e.reason ∈ [Reason.penalty, .insurance, .withheld])
    (unpaid : e.paid = none) :
    adjustment t e = if e.origin.toEpochDay.val = t.finish.toEpochDay.val then e.amount else 0 := by
  obtain ⟨id, reason, amount, start, paid, linked, deductible⟩ := e
  simp only at *
  subst unpaid
  cases reason <;> simp at kind <;> simp [adjustment]

/-- Pojistne za prosinec staci zaplatit do konce ledna, smluvni pokutu jen do konce roku.
Totez plati pro hospodarsky rok, ktery konci 30. 6. -/
theorem temporary_limits :
    let calendar : Term := ⟨dayOf 2025 1 1, dayOf 2025 12 31⟩
    let fiscal : Term := ⟨dayOf 2025 7 1, dayOf 2026 6 30⟩
    let cost (t : Term) (reason : Reason) (paid : PlainDate) :=
      adjustment t { id := "", reason, amount := 5000, origin := t.finish, paid := some paid }
    [cost calendar .insurance (dayOf 2026 1 31), cost calendar .insurance (dayOf 2026 2 1),
     cost calendar .withheld (dayOf 2026 1 31), cost calendar .withheld (dayOf 2026 2 1),
     cost calendar .penalty (dayOf 2025 12 31), cost calendar .penalty (dayOf 2026 1 1),
     cost fiscal .insurance (dayOf 2026 7 31), cost fiscal .insurance (dayOf 2026 8 1)] =
      [0, 5000, 0, 5000, 0, 5000, 0, 5000] := by decide +kernel

/-- Zavazek za rok 2024 zaplaceny prvni nebo posledni den roku 2026 zvysi vysledek roku 2024, snizi vysledek
roku 2026 a jine roky nezmeni. -/
theorem temporary_years :
    let year (y : Int) : Term := ⟨dayOf y 1 1, dayOf y 12 31⟩
    let changes (reason : Reason) (paid : PlainDate) := [2023, 2024, 2025, 2026, 2027].map fun y =>
      adjustment (year y) { id := "", reason, amount := 5000, origin := dayOf 2024 12 31, paid := some paid }
    [changes .insurance (dayOf 2026 1 1), changes .insurance (dayOf 2026 12 31), changes .withheld (dayOf 2026 1 1),
     changes .withheld (dayOf 2026 12 31), changes .penalty (dayOf 2026 1 1), changes .penalty (dayOf 2026 12 31)] =
      List.replicate 6 [0, 5000, 0, -5000, 0] := by decide +kernel

/-! ## Ztraty -/

/-- Kolik z jedne ztraty lze odecist: nezanikla, nevzdana, v peti nasledujicich obdobich, nejvyse zbytek a zadost. -/
def usable (l : Loss) : Int :=
  if l.allowed && !l.waived && 1 ≤ l.distance && l.distance ≤ 5 then
    min (pos (l.assessed - l.spent)) (pos l.request) else 0

/-- Ztraty se odecitaji v zadanem poradi, kazda nejvyse do vyse dosud volneho zakladu. -/
def deductions (capacity : Rat) : List Loss → List Rat
  | [] => []
  | l :: ls => min (max capacity 0) (usable l) :: deductions (capacity - min (max capacity 0) (usable l)) ls

private theorem forward_index (index : Nat) (c : Rat) (ls : List Loss) (h : ∀ l ∈ ls, l.distance ≤ index) :
    (Dpfo.applyLosses index c (ls.map fun l =>
      ⟨index - l.distance, (l.assessed - l.spent).toNat, if l.allowed then l.request.toNat else 0, l.waived⟩)).map (·.used)
      = deductions c ls := by
  induction ls generalizing c with
  | nil => rfl
  | cons l ls ih =>
    have hd := h l (by simp)
    have value : (if (!l.waived && decide (index - l.distance < index) && decide (index ≤ index - l.distance + 5)) = true then
        min (max c 0) ((min (l.assessed - l.spent).toNat (if l.allowed = true then l.request.toNat else 0) : Nat) : Rat) else 0)
        = min (max c 0) (usable l) := by
      have e1 : decide (index - l.distance < index) = decide (1 ≤ l.distance) := by
        apply decide_eq_decide.mpr; omega
      have e2 : decide (index ≤ index - l.distance + 5) = decide (l.distance ≤ 5) := by
        apply decide_eq_decide.mpr; omega
      rw [e1, e2]
      have cast : ∀ n : Nat, ((n : Nat) : Rat) = ((n : Int) : Rat) := fun n => rfl
      have zero : min (max c 0) ((0 : Int) : Rat) = 0 := by
        have : ((0 : Int) : Rat) = 0 := rfl
        grind
      unfold usable
      cases l.waived <;> cases l.allowed <;> by_cases a : 1 ≤ l.distance <;> by_cases b : l.distance ≤ 5 <;>
        simp [a, b, cast] <;> first | (congr 2; simp only [pos]; omega) | grind
    simp only [List.map_cons, Dpfo.applyLosses, deductions]
    rw [value, ih _ (fun x hx => h x (List.mem_cons_of_mem _ hx))]

theorem forward_order (c : Rat) (ls : List Loss) : (forward c ls).map (·.used) = deductions c ls := by
  unfold forward
  apply forward_index
  have bound : ∀ (xs : List Nat) (a : Nat), a ≤ xs.foldl max a ∧ ∀ x ∈ xs, x ≤ xs.foldl max a := by
    intro xs
    induction xs with
    | nil => intro a; simp
    | cons y ys ih =>
      intro a
      have := ih (max a y)
      refine ⟨by simp only [List.foldl_cons]; omega, ?_⟩
      intro x hx
      simp only [List.foldl_cons]
      rcases List.mem_cons.mp hx with rfl | hx
      · omega
      · exact this.2 x hx
  intro l hl
  exact (bound _ 0).2 _ (List.mem_map.mpr ⟨l, hl, rfl⟩)

/-- Zbytek ztraty se prenasi do ctvrteho obdobi po vzniku vcetne. V patem se odecte naposledy a zbytek propada. -/
theorem loss_expires :
    let rest (distance : Nat) := (forward 1000 [{
      term := ⟨dayOf 2020 1 1, dayOf 2020 12 31⟩, distance, assessed := 5000, spent := 500, request := 5000,
      waived := false, allowed := true }]).map fun u => (u.used, u.nextYear)
    [rest 1, rest 4, rest 5, rest 6] = [[(1000, 3500)], [(1000, 3500)], [(1000, 0)], [(0, 0)]] := by decide +kernel

/-- Kolik ztraty lze zpetne odecist v jednom ze dvou predchozich obdobi: nejvyse zaklad a zadost. -/
def usableBack (x : Previous) : Int :=
  if x.allowed && (x.distance == 1 || x.distance == 2) then max 0 (min x.capacity x.request) else 0

/-- Zpetne se ztrata odecita v zadanem poradi: prvnich `n` obdobi dohromady vycerpa vse, co unesou, nejvyse stanovenou ztratu. -/
theorem backward_order (available : Int) (xs : List Previous) (n : Nat) :
    ((backward available xs).take n).sum = min (max available 0) ((xs.take n).map usableBack).sum := by
  have nonneg (ys : List Previous) : 0 ≤ (ys.map usableBack).sum := by
    induction ys with
    | nil => simp
    | cons y ys ih => simp only [List.map_cons, List.sum_cons, usableBack]; split <;> omega
  induction xs generalizing available n with
  | nil => simp [backward]; omega
  | cons x xs ih =>
    cases n with
    | zero => simp; omega
    | succ n =>
      have rest := nonneg (xs.take n)
      have used : (if x.allowed && 1 ≤ x.distance && x.distance ≤ 2 then
          min (pos available) (pos (min x.capacity x.request)) else 0) = min (max available 0) (usableBack x) := by
        have same : (x.allowed && decide (1 ≤ x.distance) && decide (x.distance ≤ 2)) =
            (x.allowed && (x.distance == 1 || x.distance == 2)) := by
          cases x.allowed <;> simp <;> grind
        simp only [usableBack, same]
        split
        · simp only [pos]; omega
        · omega
      have own : 0 ≤ usableBack x := by simp only [usableBack]; split <;> omega
      simp only [backward, used, List.take_succ_cons, List.sum_cons, List.map_cons]
      rw [ih]
      omega

/-- Zmena vlastniku do 25 % zustatek ztraty neohrozi. Nad ni, nebo pri ovladnuti, rozhoduje aspon 80 % trzeb ze stejne cinnosti. -/
theorem continuity_limits :
    [continuity ⟨25, 25, false, none⟩, continuity ⟨25.01, 0, false, none⟩, continuity ⟨0, 25.01, false, none⟩,
     continuity ⟨0, 0, true, none⟩, continuity ⟨100, 100, true, some 80⟩, continuity ⟨100, 100, true, some 79.99⟩,
     continuity ⟨25, 25, false, some 0⟩] = [true, false, false, false, true, false, true] := by decide +kernel

/-! ## Obdobi, priznani a zalohy -/

/-- Dvanact mesicu od ledna je kalendarni rok, od jineho mesice hospodarsky rok a kratsi usek prechodne obdobi. -/
theorem term_kinds :
    [termKind ⟨dayOf 2026 1 1, dayOf 2026 12 31⟩ == .calendar, termKind ⟨dayOf 2026 2 1, dayOf 2027 1 31⟩ == .fiscal,
     termKind ⟨dayOf 2025 12 1, dayOf 2026 11 30⟩ == .fiscal, termKind ⟨dayOf 2026 1 1, dayOf 2026 11 30⟩ == .transition,
     termKind ⟨dayOf 2026 2 1, dayOf 2026 12 31⟩ == .transition] = [true, true, true, true, true] := by decide +kernel

/-- Terminy priznani za rok 2026: papirove 1. 4. 2027, elektronicky po tomto dni do 3. 5. 2027, s poradcem do 1. 7. 2027.
Vcas podane priznani lhutu neprodluzuje, povinny audit ano. Za zkracene obdobi do 30. 6. 2026 je termin 1. 10. 2026
i s poradcem nebo auditem. -/
theorem filing_days :
    let year : Term := ⟨dayOf 2026 1 1, dayOf 2026 12 31⟩
    let part : Term := ⟨dayOf 2026 1 1, dayOf 2026 6 30⟩
    [(year, Filing.ordinary, none), (year, .electronic, none), (year, .advisor, none), (year, .audit, none),
     (year, .electronic, some (dayOf 2027 4 1)), (year, .electronic, some (dayOf 2027 4 2)),
     (year, .advisor, some (dayOf 2027 4 1)), (year, .audit, some (dayOf 2027 4 1)),
     (part, .ordinary, none), (part, .advisor, none), (part, .audit, some (dayOf 2026 9 1))].map
      (fun (t, mode, submitted) => ymd (filing t mode submitted).last) =
    [(2027, 4, 1), (2027, 5, 3), (2027, 7, 1), (2027, 7, 1), (2027, 4, 1), (2027, 5, 3), (2027, 4, 1), (2027, 7, 1),
     (2026, 10, 1), (2026, 10, 1), (2026, 10, 1)] := by decide +kernel

/-- Dan za cast roku se prepocte na dvanact mesicu ve stejnem pomeru. -/
theorem known_tax_ratio (tax : Int) (months : Nat) (h : 0 < months) : knownTax tax months * months = 12 * tax := by
  have : (months : Rat) ≠ 0 := by exact_mod_cast (Nat.pos_iff_ne_zero.mp h)
  unfold knownTax
  rw [Rat.div_mul_cancel this]
  grind

/-- Zalohy po roce 2026, priznani 1. 4. 2027 a dalsi 3. 4. 2028. Brezen 2027 se plati jeste podle stare dane 400 000 Kc,
dalsi ctyri zalohy podle nove dane 1 000 000 Kc. Pri nove dani 100 000 Kc jde o dve zalohy po 40 %. -/
theorem installment_days :
    let row (t : Term) (change next : PlainDate) (old current : Rat) :=
      (installments t change next old current).map fun x => (ymd x.1.last, x.2)
    let year : Term := ⟨dayOf 2026 1 1, dayOf 2026 12 31⟩
    let fiscal : Term := ⟨dayOf 2025 7 1, dayOf 2026 6 30⟩
    row year (dayOf 2027 4 1) (dayOf 2028 4 3) 400000 1000000 =
      [((2027, 3, 15), 100000, false), ((2027, 6, 15), 250000, true), ((2027, 9, 15), 250000, true),
       ((2027, 12, 15), 250000, true), ((2028, 3, 15), 250000, true)] ∧
    row year (dayOf 2027 4 1) (dayOf 2028 4 3) 0 100000 = [((2027, 6, 15), 40000, true), ((2027, 12, 15), 40000, true)] ∧
    row year (dayOf 2027 6 15) (dayOf 2028 7 3) 100000 30000 = [((2027, 6, 15), 40000, false)] ∧
    row year (dayOf 2027 4 1) (dayOf 2028 6 15) 0 100000 =
      [((2027, 6, 15), 40000, true), ((2027, 12, 15), 40000, true), ((2028, 6, 15), 40000, true)] ∧
    row fiscal (dayOf 2026 10 1) (dayOf 2027 10 1) 400000 1000000 =
      [((2026, 9, 15), 100000, false), ((2026, 12, 15), 250000, true), ((2027, 3, 15), 250000, true),
       ((2027, 6, 15), 250000, true), ((2027, 9, 15), 250000, true)] := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;> decide +kernel

/-- Zapocte se zaloha splatna v obdobi od prvniho do posledniho dne, zaplacena nejpozdeji ve lhute pro priznani. -/
theorem credited_limits :
    let year : Term := ⟨dayOf 2026 1 1, dayOf 2026 12 31⟩
    let one (due paid : PlainDate) := credited year (dayOf 2027 4 1) [⟨due, paid, 100⟩]
    [one (dayOf 2026 1 1) (dayOf 2026 1 1), one (dayOf 2026 12 31) (dayOf 2027 4 1), one (dayOf 2026 12 31) (dayOf 2027 4 2),
     one (dayOf 2025 12 31) (dayOf 2025 12 31), one (dayOf 2027 1 1) (dayOf 2027 1 1)] = [100, 100, 0, 0, 0] := by decide +kernel

theorem credited_append (t : Term) (due : PlainDate) (xs ys : List Payment) :
    credited t due (xs ++ ys) = credited t due xs + credited t due ys := by simp [credited]

/-! ## Podil na zisku -/

/-- Cela castka podilu je cela v zakladu, haler se zahodi a zaporna vyplata neni. -/
theorem dividend_base_floor (n : Int) (part : Rat) (hn : 0 ≤ n) (h0 : 0 ≤ part) (h1 : part < 1) :
    dividendBase (n + part) = n ∧ dividendBase (-n) = 0 := by
  have : ((n : Rat) + part).floor = n := by
    have low : n ≤ ((n : Rat) + part).floor := Rat.le_floor_iff.mpr (by grind)
    have high : (((n : Rat) + part).floor : Rat) ≤ n + part := Rat.floor_le _
    have : ((n : Rat) + part).floor < n + 1 := Rat.intCast_lt_intCast.mp (by rw [Rat.intCast_add]; grind)
    omega
  have neg : ((-n : Rat)).floor = -n := by
    rw [show (-n : Rat) = ((-n : Int) : Rat) by simp]
    exact Rat.floor_intCast _
  simp only [dividendBase, this, neg, pos]
  omega

/-- Srazka je 15 % zakladu bez zbytku pod korunu. -/
theorem withholding_share (payout : Int) (h : 0 ≤ payout) :
    100 * dividendWithholding payout ≤ 15 * payout ∧ 15 * payout < 100 * dividendWithholding payout + 100 ∧
    dividendWithholding (-payout) = 0 := by
  simp only [dividendWithholding, dividendRate, pos]
  omega

/-- Ze zpetne dopocteneho zakladu zbude po srazce presne vyplacena castka a zadny vyssi zaklad to nesplni. -/
theorem restored_base_exact (paid : Int) (h : 0 ≤ paid) :
    restoredBase paid - dividendWithholding (restoredBase paid) = paid ∧
    paid < restoredBase paid + 1 - dividendWithholding (restoredBase paid + 1) ∧ restoredBase (-paid) = 0 := by
  simp only [restoredBase, dividendWithholding, dividendRate, pos]
  omega

/-- Srazka se provede pri vyplate, nejpozdeji na konci tretiho mesice po mesici rozhodnuti o rozdeleni zisku. Rozhoduje
pozdejsi z obou dnu, schvaleni zaverky a rozhodnuti. Odvest ji je treba do konce mesice po mesici srazky. -/
theorem withholding_days :
    [withholdingDay (dayOf 2026 5 20) (dayOf 2026 6 10) (dayOf 2026 12 1),
     withholdingDay (dayOf 2026 6 10) (dayOf 2026 5 20) (dayOf 2026 12 1),
     withholdingDay (dayOf 2026 5 31) (dayOf 2026 5 1) (dayOf 2026 8 31),
     withholdingDay (dayOf 2026 5 31) (dayOf 2026 5 1) (dayOf 2026 9 1),
     withholdingDay (dayOf 2024 11 30) (dayOf 2024 11 30) (dayOf 2025 12 1),
     withholdingDay (dayOf 2026 6 10) (dayOf 2026 6 10) (dayOf 2026 6 10)].map ymd =
      [(2026, 9, 30), (2026, 9, 30), (2026, 8, 31), (2026, 8, 31), (2025, 2, 28), (2026, 6, 10)] ∧
    [remittanceDue (dayOf 2026 1 1), remittanceDue (dayOf 2026 1 31), remittanceDue (dayOf 2026 3 31),
     remittanceDue (dayOf 2026 11 15), remittanceDue (dayOf 2026 12 31)].map ymd =
      [(2026, 3, 2), (2026, 3, 2), (2026, 4, 30), (2026, 12, 31), (2027, 2, 1)] := by decide +kernel

theorem withholding_not_later (approved decided paid : PlainDate) :
    (withholdingDay approved decided paid).toEpochDay.val ≤ paid.toEpochDay.val := by
  simp only [withholdingDay]
  split <;> split <;> omega

/-! ## Podily uvnitr skupiny a sverensky fond -/

/-- Rocni drzba konci dnem, ktery se cislem shoduje se dnem nabyti. -/
theorem anniversary_days :
    [dayOf 2025 6 30, dayOf 2024 2 29, dayOf 2025 12 31].map (fun d => ymd (holdingAnniversary d)) =
      [(2026, 6, 30), (2025, 2, 28), (2026, 12, 31)] := by decide +kernel

/-- Podil je osvobozeny prave tehdy, kdyz prijemce drzi aspon desetinu, splnuje ostatni podminky a drzi ji rok,
nebo ji pri vcasnem uplatneni rok dodrzel dodatecne. -/
theorem exempt_iff (capital : Option Int) (since recordDay : Option PlainDate) (eligible : Option Bool) (early : Bool)
    (completed : Option Bool) :
    parentRelief capital since recordDay eligible early completed = .exempt ↔
      (∃ share ∈ capital, 10 ≤ share) ∧ eligible = some true ∧ ∃ start ∈ since, ∃ day ∈ recordDay,
        (holdingAnniversary start).toEpochDay.val ≤ day.toEpochDay.val ∨ early = true ∧ completed = some true := by
  cases capital <;> cases since <;> cases recordDay <;> cases eligible <;> cases completed <;> cases early <;>
    simp [parentRelief, minimumParticipation, Id.run, pure] <;> grind

/-- Mensi nez desetinovy podil nebo nesplnena podminka znamena zdaneni i bez dalsich udaju. Jinak se podil zdani,
jen kdyz drzba jeste netrva rok a platce osvobozeni neuplatni predem. -/
theorem taxable_iff (capital : Option Int) (since recordDay : Option PlainDate) (eligible : Option Bool) (early : Bool)
    (completed : Option Bool) :
    parentRelief capital since recordDay eligible early completed = .taxable ↔
      (∃ share ∈ capital, share < 10) ∨ eligible = some false ∨
      capital.isSome ∧ eligible.isSome ∧ early = false ∧ ∃ start ∈ since, ∃ day ∈ recordDay,
        day.toEpochDay.val < (holdingAnniversary start).toEpochDay.val := by
  cases capital <;> cases since <;> cases recordDay <;> cases eligible <;> cases completed <;> cases early <;>
    simp [parentRelief, minimumParticipation, Id.run, pure] <;> grind

/-- Rok drzby se splni v den vyroci. Do te doby se podil zdani, nebo pri vcasnem uplatneni ceka na dokonceni roku. -/
theorem relief_days :
    let relief (day : PlainDate) := parentRelief (some 10) (some (dayOf 2025 6 30)) (some day) (some true)
    (relief (dayOf 2026 6 30) false none, relief (dayOf 2026 6 29) false none, relief (dayOf 2026 6 29) true none,
      relief (dayOf 2026 6 29) true (some false)) = (.exempt, .taxable, .conditional, .breached) := by decide +kernel

/-- Neuznane naklady na drzbu podilu: prime naklady a k nim 5 % prijatych podilu, nebo prokazana nizsi rezie. -/
theorem holding_costs_share (income direct proven : Int) :
    holdingCosts income direct none = direct + (income : Rat) / 20 ∧
    holdingCosts income direct (some proven) = direct + min ((income : Rat) / 20) proven := by
  simp only [holdingCosts, indirectRate, Option.map, Option.getD]
  constructor <;> grind

/-- Bez zahranicnich prijmu, vynatych vynosu a neuznanych nakladu jde o bezne vymereni firmy. -/
theorem linked_ordinary (period : Dpfo.Period) (profit : Int) (policy : Policy) :
    (linkedAssessment period profit policy 0 0 []).1.tax = (assess profit policy period).tax := by
  have credit : ∀ (x : Int) (b : Int), Dpfo.foreignCredit x b [] = 0 := by intro x b; rfl
  simp [linkedAssessment, credit, Rat.add_zero, Rat.sub_eq_add_neg, assess, Rat.ceil_intCast]

/-- Vynaty vynos snizi vysledek, neuznany naklad ho zvysi. Zahranicni podil 100 000 Kc ma vlastni dan 15 000 Kc,
kterou snizi dan zaplacena v zahranici, nejvyse do smluvni sazby. Nedoplatek se zaokrouhli na korunu nahoru. -/
theorem linked_foreign :
    let result (income paid : Int) (rate : Rat) :=
      let x := linkedAssessment .tax2026 500000 { separate := 20000 } 200000 10000 [⟨income, paid, rate, none⟩]
      (x.1.adjusted, x.1.ordinary, x.1.separate, x.1.tax, x.2)
    result 100000 5000 5 = (310000, 65100, 13000, 78100, 5000) ∧
    result 100000 9000 5 = (310000, 65100, 13000, 78100, 5000) ∧
    result 100000 100000 15 = (310000, 65100, 3000, 68100, 15000) ∧
    result 100010 9000 5 = (310000, 65100, 13000, 78100, 5000.5) := by decide +kernel

/-- Plneni ze sverenskeho fondu jde nejdriv ze zisku. Dan plati jen tato cast. -/
theorem trust_profit_first (balance payment : Nat) :
    (payment ≤ balance → trustProfit balance payment = payment) ∧
    (balance ≤ payment → trustProfit balance payment = balance) ∧
    trustWithholding (trustProfit balance payment) = dividendWithholding (min balance payment : Nat) := by
  simp only [trustProfit, trustWithholding]
  exact ⟨by omega, by omega, trivial⟩

/-- Plneni z majetku fondu je zdanitelne, jen kdyz neplati zadny z duvodu osvobozeni. -/
theorem trust_taxed_iff (owner recipient : String) (parents ofOwner : List String) (death relative household : Bool) :
    trustFree owner recipient parents ofOwner death relative household = false ↔
      death = false ∧ owner ≠ recipient ∧ owner ∉ parents ∧ recipient ∉ ofOwner ∧ relative = false ∧ household = false := by
  simp [trustFree]
  grind

/-- Zakladatel nebo obmysleny muze byt spravcem, jen kdyz jedna spolecne s nekym, kdo neni ani jednim z nich. -/
theorem managers_iff (founder : String) (beneficiaries managers : List String) (joint : Bool) :
    validManagers founder beneficiaries managers joint = true ↔
      (founder ∉ managers ∧ ∀ m ∈ managers, m ∉ beneficiaries) ∨
      (joint = true ∧ ∃ m ∈ managers, m ≠ founder ∧ m ∉ beneficiaries) := by
  simp [validManagers]
  grind

end CzLaw.Zdp.Dppo
