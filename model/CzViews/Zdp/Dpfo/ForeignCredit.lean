import CzViews.Basic
import CzLaw.Zdp.Dpfo.ForeignCredit

/-! Otevrena otazka 16. Jeden postup pro vsechny nepotvrzene rocni uhrny. -/

namespace CzViews.Zdp.Dpfo.ForeignCredit
open CzLaw CzLaw.Zdp.Dpfo

inductive Direction where
  | down | up | half
  deriving DecidableEq

structure Policy where
  direction : Direction
  totals : Bool := false
  deriving DecidableEq

def policies : List Policy :=
  [⟨.down, false⟩, ⟨.up, false⟩, ⟨.half, false⟩, ⟨.down, true⟩, ⟨.up, true⟩, ⟨.half, true⟩]

def Policy.spec (p : Policy) : ViewSpec :=
  let (slug, title) := match p.direction with
    | .down => ("down", "Dolů")
    | .up => ("up", "Nahoru")
    | .half => ("half", "Matematicky")
  { id := "foreignCredit.rounding." ++ (if p.totals then "totals." else "") ++ slug
    question := "foreignCredit.rounding"
    title := title ++ if p.totals then " po úhrnech" else ""
    revision := 1
    years := CzLaw.Zdp.Dpfo.Params.all.map (·.year)
    premise := (if p.totals then "Příjmy a výdaje zaokrouhlíme před odečtením."
      else "Příjem zaokrouhlíme až po odečtení výdajů.") ++
      " Stejný směr použijeme pro daň ve všech státech. Potvrzené částky zachováme." ++
      (if p.direction == .half then " Půl koruny zaokrouhlíme nahoru." else "")
    support := "hypoteza"
    sources := [
      ⟨"doc/otazky.md#16-celé-koruny-u-zahraničního-zápočtu", "2026-12-20",
        "Otevřená otázka 16. Směr převodu na celé Kč není doložený."⟩,
      ⟨"sources/esbirka/sb-1992-586/2026-08-01.md#-38", "2026-12-20", "§ 38 ZDP upravuje použití kurzu."⟩,
      ⟨"sources/esbirka/sb-2009-280/2026-01-01.md#-146", "2026-12-20",
        "§ 146 odst. 3 daňového řádu stanoví přesnost přepočtu měny."⟩,
      ⟨"sources/esbirka/sb-1992-586/2026-08-01.md#-38f", "2026-12-20",
        "§ 38f odst. 3 ZDP vymezuje příjmy po souvisejících výdajích."⟩]
    rules := [``ForeignIncome.eligibleTax, ``simpleCredit] }

/-- Uhrny za stat a zaklad. Potvrzene polozky vstupuji uz jako cela cisla. -/
structure Facts where
  income : Rat
  expenses : Rat
  paid : Rat

def Direction.round (d : Direction) (x : Rat) : Int :=
  match d with
  | .down => x.floor
  | .up => x.ceil
  | .half => (x + 1/2).floor

-- MODEL: [foreignCredit.rounding.down] Rozdil prijmu a vydaju i zaplacenou dan zaokrouhlime dolu.
-- MODEL: [foreignCredit.rounding.up] Rozdil prijmu a vydaju i zaplacenou dan zaokrouhlime nahoru.
-- MODEL: [foreignCredit.rounding.half] Rozdil a dan zaokrouhlime na nejblizsi Kc, polovinu nahoru.
-- MODEL: [foreignCredit.rounding.totals.down] Prijmy, vydaje a dan zaokrouhlime dolu pred odectenim vydaju.
-- MODEL: [foreignCredit.rounding.totals.up] Prijmy, vydaje a dan zaokrouhlime nahoru pred odectenim vydaju.
-- MODEL: [foreignCredit.rounding.totals.half] Prijmy, vydaje a dan zaokrouhlime na nejblizsi Kc pred odectenim.
def Policy.amounts (p : Policy) (f : Facts) : Int × Int :=
  let net := if p.totals then p.direction.round f.income - p.direction.round f.expenses
    else p.direction.round (f.income - f.expenses)
  (net, p.direction.round f.paid)

/-- Prijem pred vydaji, ze ktereho se pocita smluvni strop. -/
def Policy.gross (p : Policy) (f : Facts) : Int := p.direction.round f.income

def Policy.source (p : Policy) (f : Facts) (rate : Rat) : ForeignIncome :=
  ⟨(p.amounts f).1, (p.amounts f).2, rate, some (p.gross f)⟩

structure Branch where
  policy : Policy
  equivalent : List Policy

/-- Srovnavame cele seznamy pred vypoctem dane. Shodna dan sama ke slouceni nestaci. -/
def branches (rows : List Facts) : List Branch := Id.run do
  let candidates := policies.filter fun p => !p.totals || rows.any (·.expenses > 0)
  let mut seen := []
  let mut result := []
  for p in candidates do
    let amounts := rows.map fun f => (p.amounts f, p.gross f)
    if seen.contains amounts then continue
    seen := amounts :: seen
    let same := candidates.filter fun q => p != q && (rows.map fun f => (q.amounts f, q.gross f)) == amounts
    result := (⟨p, same⟩ : Branch) :: result
  return result.reverse

private theorem close_neighbor {x : Rat} {n : Int} (h : x - 1 < (n : Rat) ∧ (n : Rat) < x + 1) :
    n = x.floor ∨ n = x.ceil := by
  have a : x.floor < n + 1 := Rat.floor_lt_iff.mpr (by rw [Rat.intCast_add, Rat.intCast_one]; grind)
  have b : n - 1 < x.ceil := Rat.lt_ceil_iff.mpr (by rw [Rat.intCast_sub, Rat.intCast_one]; grind)
  have c : x.ceil ≤ x.floor + 1 := Rat.ceil_le_iff.mpr (by
    rw [Rat.intCast_add, Rat.intCast_one]
    have := Rat.lt_floor (x := x)
    grind)
  omega

private theorem rounded (d : Direction) (x : Rat) :
    x - 1 < (d.round x : Rat) ∧ (d.round x : Rat) < x + 1 := by
  have := Rat.floor_le (a := x)
  have := Rat.lt_floor (x := x)
  have := Rat.le_ceil (x := x)
  have := Rat.ceil_lt (x := x)
  have := Rat.floor_le (a := x + 1/2)
  have := Rat.lt_floor (x := x + 1/2)
  cases d <;> simp only [Direction.round] <;> grind

private theorem difference (d : Direction) (x y : Rat) :
    x - y - 1 < ((d.round x - d.round y : Int) : Rat) ∧ ((d.round x - d.round y : Int) : Rat) < x - y + 1 := by
  rw [Rat.intCast_sub]
  cases d
  · have := Rat.floor_le (a := x)
    have := Rat.floor_le (a := y)
    have := Rat.lt_floor (x := x)
    have := Rat.lt_floor (x := y)
    simp only [Direction.round]
    grind
  · have := Rat.le_ceil (x := x)
    have := Rat.le_ceil (x := y)
    have := Rat.ceil_lt (x := x)
    have := Rat.ceil_lt (x := y)
    simp only [Direction.round]
    grind
  · have := Rat.floor_le (a := x + 1/2)
    have := Rat.floor_le (a := y + 1/2)
    have := Rat.lt_floor (x := x + 1/2)
    have := Rat.lt_floor (x := y + 1/2)
    simp only [Direction.round]
    grind

theorem neighbors (p : Policy) (f : Facts) :
    let net := f.income - f.expenses
    ((p.amounts f).1 = net.floor ∨ (p.amounts f).1 = net.ceil) ∧
    ((p.amounts f).2 = f.paid.floor ∨ (p.amounts f).2 = f.paid.ceil) := by
  refine ⟨close_neighbor ?_, close_neighbor (rounded p.direction f.paid)⟩
  simp only [Policy.amounts]
  split
  · exact difference _ _ _
  · exact rounded _ _

theorem whole_income (p : Policy) (f : Facts) (n : Int) (h : f.income - f.expenses = (n : Rat)) :
    (p.amounts f).1 = n := by
  simpa [h, Rat.floor_intCast, Rat.ceil_intCast] using (neighbors p f).1

theorem whole_tax (p : Policy) (f : Facts) (n : Int) (h : f.paid = (n : Rat)) :
    (p.amounts f).2 = n := by
  simpa [h, Rat.floor_intCast, Rat.ceil_intCast] using (neighbors p f).2

private theorem gap {x : Rat} {a b : Int}
    (ha : a = x.floor ∨ a = x.ceil) (hb : b = x.floor ∨ b = x.ceil) : (a : Rat) ≤ (b : Rat) + 1 := by
  have hc : x.ceil ≤ x.floor + 1 := Rat.ceil_le_iff.mpr (by
    rw [Rat.intCast_add, Rat.intCast_one]
    have := Rat.lt_floor (x := x)
    grind)
  have he : x.floor ≤ x.ceil := Rat.intCast_le_intCast.mp (Rat.le_trans (Rat.floor_le x) Rat.le_ceil)
  have h : (a : Rat) ≤ ((b + 1 : Int) : Rat) := Rat.intCast_le_intCast.mpr (by omega)
  simpa only [Rat.intCast_add, Rat.intCast_one] using h

/-- Smluvni strop i zaplacena dan se pri stejne sazbe meni nejvyse o korunu. -/
theorem eligible_gap (p q : Policy) (f : Facts) (rate : Rat) (h0 : 0 ≤ rate) (h1 : rate ≤ 100) :
    (p.source f rate).eligibleTax - (q.source f rate).eligibleTax ≤ 1 := by
  have hi := gap (close_neighbor (rounded p.direction f.income)) (close_neighbor (rounded q.direction f.income))
  have ht := gap (neighbors p f).2 (neighbors q f).2
  have hm := Rat.mul_le_mul_of_nonneg_right hi h0
  rw [Rat.add_mul, Rat.one_mul] at hm
  have cap : percent rate (p.gross f) ≤ percent rate (q.gross f) + 1 := by
    apply Rat.le_of_mul_le_mul_right (c := 100) _ (by decide)
    simp only [Policy.gross, percent, Rat.add_mul, Rat.div_mul_cancel (by decide : (100 : Rat) ≠ 0), Rat.one_mul]
    grind
  simp only [ForeignIncome.eligibleTax, ForeignIncome.treatyBase, Policy.source, Option.getD_some]
  grind

/-- Cesky strop pred souctem za vsechny staty. Pri nekladnem zakladu se nezapocte nic. -/
def cap (liability : Rat) (base : Rat) (income : Int) (ratio : Rat → Rat) : Rat :=
  if base ≤ 0 then 0 else (liability : Rat) * ratio ((income : Rat) / base)

private theorem capped (l : Int) (b : Rat) (r : Rat → Rat) (f : ForeignIncome)
    (hi : 0 ≤ f.treatyBase) (ht : 0 ≤ f.taxPaid) (hr : 0 ≤ f.treatyRatePct) :
    simpleCredit l b f r = min f.eligibleTax (cap l b f.income r) := by
  have := Rat.intCast_nonneg.mpr ht
  have hp : 0 ≤ percent f.treatyRatePct f.treatyBase := by
    rw [percent, Rat.div_def]
    exact Rat.mul_nonneg (Rat.mul_nonneg (Rat.intCast_nonneg.mpr hi) hr) (by decide +kernel)
  unfold simpleCredit cap ForeignIncome.eligibleTax
  split <;> grind

/-- Jednostranna mez za stat pred souhrnnym omezenim. Pro opacny smer staci vymenit vetve.
Zaklad, dan pred zapoctem i zpusob urceni koeficientu se mohou mezi vetvemi menit. -/
theorem simpleCredit_gap (p q : Policy) (f : Facts) (rate : Rat) (h0 : 0 ≤ rate) (h1 : rate ≤ 100)
    (he : 0 ≤ f.expenses) (hi : f.expenses ≤ f.income) (ht : 0 ≤ f.paid)
    (l k : Int) (b c : Rat) (r s : Rat → Rat) :
    simpleCredit l b (p.source f rate) r - simpleCredit k c (q.source f rate) s ≤
      max 1 (cap l b (p.source f rate).income r - cap k c (q.source f rate).income s) := by
  have nonneg (d : Policy) : 0 ≤ (d.source f rate).treatyBase ∧ 0 ≤ (d.source f rate).taxPaid := by
    have a : 0 ≤ f.income.floor := Rat.le_floor_iff.mpr (by simp; grind)
    have b : 0 ≤ f.paid.floor := Rat.le_floor_iff.mpr (by simpa)
    have hc (x : Rat) : x.floor ≤ x.ceil :=
      Rat.intCast_le_intCast.mp (Rat.le_trans (Rat.floor_le x) Rat.le_ceil)
    have := hc f.income
    have := hc f.paid
    have h := (neighbors d f).2
    have g : d.gross f = _ ∨ d.gross f = _ := close_neighbor (rounded d.direction f.income)
    simp only [Policy.source, ForeignIncome.treatyBase, Option.getD_some]
    omega
  rw [capped l b r _ (nonneg p).1 (nonneg p).2 h0, capped k c s _ (nonneg q).1 (nonneg q).2 h0]
  have := eligible_gap p q f rate h0 h1
  grind

end CzViews.Zdp.Dpfo.ForeignCredit
