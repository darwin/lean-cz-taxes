import CzLaw.Zdp.Dpfo.ForeignCredit
import CzLaw.Zdp.Dpfo.Theorems

/-! Srovnani volby podle § 8 odst. 8 pro jednu zahranicni dividendu a mzdu.
Obe vetve volaji stejny rocni vypocet vcetne zapoctu a zaokrouhleni. -/

namespace CzLaw.Zdp.Dpfo.DividendChoice

/-- Jediny zpusobily prijem, zadne odpocty ani deti. Priznak pro § 38b je v obou vetvich stejny. -/
structure Case where
  wage : Int
  dividend : ForeignIncome
  withheld : Bool := false

variable (p : Params) (c : Case)

def Case.taxpayer (x : Case) (dividend : Int) : Taxpayer :=
  { employment := x.wage, capital := { other := dividend }, withheld := x.withheld }

def general := computeCredited p (c.taxpayer c.dividend.income) none [c.dividend] []
def separate := computeCredited p (c.taxpayer 0) (some c.dividend.income) [] [c.dividend]

/-- V obou variantach se predepise cela dan, § 38b ji nezrusi. -/
def Assessed : Prop :=
  (general p c).result.taxDue = (general p c).result.taxComputed ∧
  (separate p c).result.taxDue = (separate p c).result.taxComputed

def difference := (separate p c).result.annualNet - (general p c).result.annualNet

/-- Skutecna uspora po zaokrouhleni dane nahoru (§ 146 odst. 1 danoveho radu). -/
def applied (tax : Int) (credit : Rat) : Int := tax - ((tax : Rat) - credit).ceil

def wageTax := (separate p c).result.tax16
def combinedTax := (general p c).result.tax16
def increment := combinedTax p c - wageTax p c
def generalSaving := applied (combinedTax p c) (general p c).generalCredit
def separateSaving := applied (separateTax c.dividend.income) (separate p c).separateCredit
def unusedWage := pos ((taxpayerCredit p) - wageTax p c)
def unusedCombined := pos ((taxpayerCredit p) - (combinedTax p c - generalSaving p c))

private theorem noChildren (valid : p.superGross = false) (t : Taxpayer) (s : Option Int) (g z : List ForeignIncome)
    (h : t.personal = {}) (assessed : (computeCredited p t s g z).result.taxDue =
      (computeCredited p t s g z).result.taxComputed) :
    (computeCredited p t s g z).result.annualNet =
      pos ((((incomeTax p t) : Rat) - foreignCredit (incomeTax p t) (taxBase t p) g).ceil -
        (taxpayerCredit p)) +
      (match s with
       | none => 0
       | some d => ((separateTax d : Rat) - foreignCredit (separateTax d) (d : Rat) z).ceil) := by
  change (computeCredited p t s g z).result.taxDue - (computeCredited p t s g z).result.annualBonus = _
  rw [assessed]
  have zero : childBenefit {} p.superGross = 0 := rfl
  have basic : credits35ba {} p = (taxpayerCredit p) := by
    obtain ⟨y, a⟩ := p; cases y <;> rfl
  cases s <;> simp only [computeCredited, beforeCredit_later p t valid, h, zero, basic, offsetSeparate] <;>
    split <;> simp only [pos, bonusMin, cappedBonus, annualBonusMaximum] at * <;> omega

/-- Rozdil v rocni dani, kladne znamena drazsi samostatny zaklad. -/
theorem difference_eq [p.Enacted] (ha : Assessed p c) (valid : p.superGross = false) :
    difference p c = separateTax c.dividend.income - increment p c +
      generalSaving p c - separateSaving p c + unusedWage p c - unusedCombined p c := by
  have g := noChildren p valid (c.taxpayer c.dividend.income) none [c.dividend] [] rfl ha.1
  have s := noChildren p valid (c.taxpayer 0) (some c.dividend.income) [] [c.dividend] rfl ha.2
  have whole : ∀ i : Int, ((i : Rat) - foreignCredit i (taxBase (c.taxpayer 0) p) []).ceil = i := by
    intro i
    rw [foreignCredit, show (i : Rat) - 0 = i by grind, Rat.ceil_intCast]
  simp only [whole] at s
  unfold difference
  rw [show (general p c).result.annualNet = _ from g, show (separate p c).result.annualNet = _ from s]
  simp only [increment, unusedWage, unusedCombined, generalSaving, separateSaving, wageTax, combinedTax,
    general, separate, computeCredited, beforeCredit_later p _ valid, applied, pos]
  omega

/-- Celkovy dopad sazeb a zapoctu proti nevyuzite sleve. -/
theorem comparison [p.Enacted] (ha : Assessed p c) (valid : p.superGross = false) :
    let benefit := increment p c - separateTax c.dividend.income + separateSaving p c - generalSaving p c
    let loss := unusedWage p c - unusedCombined p c
    (difference p c < 0 ↔ loss < benefit) ∧ (difference p c = 0 ↔ loss = benefit) ∧
    (0 < difference p c ↔ benefit < loss) := by
  rw [difference_eq p c ha valid]
  omega

private theorem base (d : Int) (hd : 0 ≤ d) :
    reducedBase (c.taxpayer d) p = roundDown100 (pos c.wage + d) := by
  let t := c.taxpayer d
  have hb : taxBase t p = ((pos c.wage + d : Int) : Rat) := by
    have h7 : partial7 t = 0 := by change partial7 {} = 0; decide +kernel
    have h9 : partial9 t = 0 := by change partial9 {} = 0; decide +kernel
    have h10 : partial10 t p = 0 := by
      change partial10 {} p = 0
      obtain ⟨y, a⟩ := p
      change partial10 {} { period := y } = 0
      cases y <;> decide +kernel
    rw [taxBase, h7, h9, h10, show partial8 t = d by
      simp [t, Case.taxpayer, partial8, Capital.income, Capital.redemptionIncome], Rat.intCast_add]
    rw [show partial6 t = pos c.wage by simp [t, Case.taxpayer, partial6]]
    change (pos c.wage : Rat) + max (0 + (d : Rat) + 0 + 0) 0 = _
    have := Rat.intCast_nonneg.mpr hd
    grind
  have nz := Rat.intCast_nonneg.mpr (Int.add_nonneg (pos_nonneg c.wage) hd)
  have noDed : deductions t p = 0 := by
    have ns : t.deductions.savings p = 0 := by unfold Deductions.savings; split <;> rfl
    rw [deductions, ns]
    change min (taxBase t p) (giftDeduction (taxBase t p) 0 p + 0 + 0) = 0
    rw [hb]
    have ded : giftDeduction ((pos c.wage + d : Int) : Rat) 0 p = 0 := by
      unfold giftDeduction
      split
      · simp only [giftMinPct, giftMinAmount] at *
        grind
      · rfl
    rw [ded]
    grind
  change roundDown100 (taxBase t p - deductions t p).floor = _
  rw [noDed, show taxBase t p - 0 = taxBase t p by grind, hb, Rat.floor_intCast]

private theorem taxSteps (valid : p.superGross = false) {n : Int} (hn : 0 ≤ n) (hd : c.dividend.income = 100 * n) :
    wageTax p c = tax16 p (roundDown100 (pos c.wage)) ∧
    combinedTax p c = tax16 p (roundDown100 (pos c.wage) + 100 * n) ∧
    separateTax c.dividend.income = 15 * n := by
  change incomeTax p (c.taxpayer 0) = _ ∧ incomeTax p (c.taxpayer c.dividend.income) = _ ∧ _
  simp only [incomeTax, solidarity, valid, Bool.false_eq_true, ite_false, show (0 : Rat).ceil = 0 by decide, Int.add_zero]
  rw [base p c 0 (by decide), base p c c.dividend.income (by omega), hd]
  refine ⟨?_, ?_, ?_⟩
  · simp
  · congr 1
    unfold roundDown100
    omega
  · unfold separateTax roundDown100 separateRate pos
    omega

/-- Cele stokoruny v hornim pasmu, stejny ucinny zapocet a vyuzita sleva. -/
theorem high [p.Enacted] (ha : Assessed p c) (valid : p.superGross = false) {n : Int} (hn : 0 ≤ n) (hd : c.dividend.income = 100 * n)
    (above : rateThreshold p ≤ roundDown100 (pos c.wage))
    (same : generalSaving p c = separateSaving p c)
    (u : unusedWage p c = 0) (v : unusedCombined p c = 0) :
    difference p c = -(8 * n) := by
  obtain ⟨w, d, z⟩ := taxSteps p c valid hn hd
  rw [difference_eq p c ha valid, u, v, same, increment, w, d, z]
  simp only [tax16, tax16Halere, valid, Bool.false_eq_true, ite_false, rateBasic, rateHigh, pos, DanovyRad.Rounding.roundUpFromHalere]
  unfold pos at above
  omega

/-- V dolnim pasmu je rozdilem prave zmena nevyuzite slevy. -/
theorem low [p.Enacted] (ha : Assessed p c) (valid : p.superGross = false) {n : Int} (hn : 0 ≤ n) (hd : c.dividend.income = 100 * n)
    (below : roundDown100 (pos c.wage) + 100 * n ≤ rateThreshold p)
    (same : generalSaving p c = separateSaving p c) :
    difference p c = unusedWage p c - unusedCombined p c := by
  obtain ⟨w, d, z⟩ := taxSteps p c valid hn hd
  rw [difference_eq p c ha valid, same, increment, w, d, z, tax16_below p below,
    tax16_below p (b := roundDown100 (pos c.wage)) (by omega)]
  omega

/-- Pri dostatecne mzde v nizsim pasmu se sazbami i zapocty vyrovnaji obe volby. -/
theorem equal_example :
    let x : Case := { wage := 600000, dividend := ⟨100000, 15000, 15, none⟩ }
    (general p2026 x).result.annualNet = 59160 ∧ difference p2026 x = 0 := by decide +kernel

/-- § 38b muze zrusit malou dan ze samostatneho zakladu. -/
theorem unassessed_example :
    let x : Case := { wage := 0, dividend := ⟨100, 0, 15, none⟩ }
    (separate p2026 x).result.taxComputed = 15 ∧ (separate p2026 x).result.annualNet = 0 := by decide +kernel

end CzLaw.Zdp.Dpfo.DividendChoice
