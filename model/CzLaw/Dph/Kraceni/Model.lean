import CzLaw.Dph.Tuzemsko.Periods

/-!
# CzLaw.Dph.Kraceni — odpocet v castecne vysi

Nakup, ktery slouzi zcasti mimo ekonomickou cinnost, ma odpocet v pomerne vysi podle § 75. Nakup spolecny pro zdanitelna
a osvobozena plneni ma odpocet kraceny koeficientem podle § 76. Behem roku se pocita s odhadem nebo s koeficientem
minuleho roku a v poslednim priznani roku se vsechno prepocte podle skutecnosti.
-/

namespace CzLaw.Dph.Kraceni

open Std.Time DanovyRad.Deadlines Tuzemsko

/-- § 75 odst. 3 a § 76 odst. 3: procentni podil zaokrouhleny na cele procento nahoru. -/
def percent (part whole : Rat) : Int := (100 * part / whole).ceil

/-- § 75 odst. 1 a 3: pomerna cast zakladu a dane na vstupu. Zaklad v priznani i hlaseni nasleduje dan. -/
def proportional (x : Amount) (share : Int) : Amount :=
  if share = 100 then x else ⟨cents (x.base * share / 100), cents (x.tax * share / 100)⟩

/-- § 75 odst. 5: rozdil v procentnich bodech, do ktereho vcetne se odhad neopravuje. -/
def tolerance : Int := 10

/-- § 75 odst. 5 a 8, do konce roku 2024 odst. 4: zda skutecne pouziti meni uplatneny odpocet. U dlouhodobeho majetku
porizeneho od roku 2025 se opravuje kazdy rozdil.
-- MODEL: [vat.share-increase] zvyseni odpoctu je u ostatnich nakupu pravem platce. Kdo skutecny podil zada, ten ho uplatni. -/
def revises (asset : Bool) (year estimate actual : Int) : Bool :=
  if asset && 2025 ≤ year then actual != estimate
  else tolerance < actual - estimate || tolerance < estimate - actual

/-- § 75 odst. 6 a 8 a § 76 odst. 7 a 8: posledni den roku lezi v jeho poslednim zdanovacim obdobi. Pri zruseni registrace
konci vyporadavane obdobi poslednim dnem platcovstvi. -/
def settlementDay (year : Int) (ended : Option PlainDate := none) : PlainDate := ended.getD (dayOf year 12 31)

/-- § 73 odst. 4: castecny odpocet lze uplatnit jen za obdobi roku, ve kterem mohl byt uplatnen nejdrive. -/
def sameYear (earliest : PlainDate) (p : Period) : Bool := p.finish.year.toInt == earliest.year.toInt

/-- § 76 odst. 5: od teto hodnoty se odpocet nekrati. -/
def fullFrom : Int := 95

/-- § 76 odst. 5: koeficient od 95 % se povazuje za 100 %. -/
def lifted (percentage : Int) : Int := if fullFrom ≤ percentage then 100 else percentage

/-- § 76 odst. 3 a 5: podil plneni s narokem na odpocet na vsech zapocitanych plnenich.
-- MODEL: [vat.coefficient-negative] zaporny citatel i jmenovatel zakon vyslovne neresi. Bez osvobozenych plneni nechavame
-- plny odpocet. -/
def coefficient (credit exempt : Rat) : Int :=
  let whole := credit + exempt
  if whole ≤ 0 then 100 else if credit ≤ 0 then 0 else lifted (percent credit whole)

/-- § 76 odst. 3 pism. a) a odst. 4: vlastni plneni s narokem na odpocet vcetne zdanenych uplat predem. -/
def credits (r : Record) : Bool :=
  !r.input && !r.uncounted && !r.scope.selfAssessed && r.scope != .exempt && r.scope != .revision

/-- § 76 odst. 3 pism. b) a odst. 4: vlastni plneni osvobozena bez naroku na odpocet a v rezimu pro male podniky. -/
def exempts (r : Record) : Bool := r.scope == .exempt && !r.uncounted

/-- Soucet zakladu a hodnot vybranych plneni. -/
def volume (kind : Record → Bool) (rs : List Record) : Rat := (sum ((rs.filter kind).map (·.amount))).base

/-- § 76 odst. 7: vyporadaci koeficient ze vsech plneni kalendarniho roku. -/
def yearly (rs : List Record) : Int := coefficient (volume credits rs) (volume exempts rs)

/-- § 76 odst. 7: rozdil mezi celorocnim narokem a soucty radku 52. Polozky jsou radek 46 v kracenem sloupci a radek 52
za jednotliva zdanovaci obdobi. -/
def settlement (final : Int) (filed : List (Int × Int)) : Int :=
  rounded (((filed.map (·.1)).sum : Rat) * final / 100) - (filed.map (·.2)).sum

/-- § 76 odst. 10: odpocet z drivejsich let u majetku porizeneho letos se dorovna na letosni vyporadaci koeficient. -/
def alignment (tax : Rat) (used final : Int) : Rat := tax * (final - used) / 100

/-- § 51 odst. 2 a § 63 odst. 2: plneni osvobozene bez naroku se priznava uz ke dni prijeti urcite uplaty, plneni
s narokem jen ke dni uskutecneni. -/
def exemptPostings (start : Option PlainDate) (credit : Bool) (supply : PlainDate) (total : Rat)
    (payments : List Payment) : List Posting :=
  let paid := if credit then [] else advances start supply (payments.map fun p => { p with rate := 0 })
  paid ++ settle supply 0 false total paid

/-- § 79 odst. 7 a § 50 odst. 1: novy platce uvede i plneni osvobozena bez naroku a plneni v rezimu pro male podniky,
ktera uskutecnil od zacatku roku. Tuzemsky neplatce je v nem od roku 2025.
-- MODEL: [vat.earlier-supplies] do koeficientu podle § 76 tato plneni nevstupuji, zakon to vyslovne neuvadi. Vychazime
-- z informace Financni spravy, podle ktere patri na radek 50 i 51. -/
def earlier (start : PlainDate) (supply : PlainDate) : Bool :=
  2025 ≤ start.year.toInt && supply.year.toInt == start.year.toInt && day supply < day start

private theorem percent_bounds (part whole : Rat) (hp : 0 < part) (hw : 0 < whole) (h : part ≤ whole) :
    0 ≤ percent part whole ∧ percent part whole ≤ 100 := by
  unfold percent
  constructor
  · have : 0 < (100 * part / whole).ceil := by
      rw [Rat.lt_ceil_iff, Rat.intCast_zero, Rat.lt_div_iff hw, Rat.zero_mul]
      grind
    omega
  · rw [Rat.ceil_le_iff, Rat.div_def]
    have hi : 0 ≤ whole⁻¹ := Rat.le_of_lt (Rat.inv_pos.2 hw)
    calc 100 * part * whole⁻¹ ≤ 100 * whole * whole⁻¹ := Rat.mul_le_mul_of_nonneg_right (by grind) hi
      _ = ((100 : Int) : Rat) := by rw [Rat.mul_assoc, Rat.mul_inv_cancel _ (by grind), Rat.mul_one]; rfl

/-- Koeficient je vzdy mezi nulou a stem. -/
theorem coefficient_range (credit exempt : Rat) (h : 0 ≤ exempt) :
    0 ≤ coefficient credit exempt ∧ coefficient credit exempt ≤ 100 := by
  unfold coefficient lifted fullFrom
  by_cases hw : credit + exempt ≤ 0
  · simp [hw]
  by_cases hc : credit ≤ 0
  · simp [hw, hc]
  have := percent_bounds credit (credit + exempt) (by grind) (by grind) (by grind)
  simp only [hw, hc, ite_false]
  split <;> omega

/-- Kdo nema plneni osvobozena bez naroku, odpocet nekrati. -/
theorem no_exempt (credit : Rat) : coefficient credit 0 = 100 := by
  unfold coefficient
  by_cases hw : credit + 0 ≤ 0
  · simp [hw]
  have hc : ¬credit ≤ 0 := by grind
  have : percent credit (credit + 0) = 100 := by
    unfold percent
    have : 100 * credit / (credit + 0) = (100 : Int) := by
      rw [Rat.add_zero, Rat.mul_div_cancel (by grind)]; rfl
    rw [this, Rat.ceil_intCast]
  simp only [hw, hc, ite_false, this]
  decide

/-- Bez kraceneho sloupce na koeficientu nezalezi. -/
theorem unreduced (rs : List Record) (coefficient settled : Int) (h : ∀ r ∈ rs, r.reduced = false) :
    balance rs coefficient settled = balance rs 100 settled := by
  have none : rs.filter (·.reduced == true) = [] := by
    rw [List.filter_eq_nil_iff]; intro r hr; simp [h r hr]
  have zero : deductions rs true = 0 := by
    simp only [deductions, none]; decide +kernel
  have part (k : Int) : rounded (((0 : Int) : Rat) * k / 100) = 0 := by
    rw [Rat.intCast_zero, Rat.zero_mul]; decide +kernel
  simp only [balance, zero, part]

/-- Tytez doklady ve sloupci kraceneho odpoctu. -/
def reduce (r : Record) : Record := { r with reduced := true }

/-- Pri koeficientu 100 % vyjde stejny odpocet, at jsou doklady ve kterem chcete sloupci. -/
theorem full_use (rs : List Record) (settled : Int) (h : ∀ r ∈ rs, r.reduced = false) :
    (balance (rs.map reduce) 100 settled).deducted = (balance rs 100 settled).deducted := by
  have all : rs.filter (·.reduced == false) = rs := by
    rw [List.filter_eq_self]; intro r hr; simp [h r hr]
  have none : rs.filter (·.reduced == true) = [] := by
    rw [List.filter_eq_nil_iff]; intro r hr; simp [h r hr]
  have moved : (rs.map reduce).filter (·.reduced == true) = rs.map reduce := by
    rw [List.filter_eq_self]; intro r hr; obtain ⟨x, _, rfl⟩ := List.mem_map.1 hr; rfl
  have left : (rs.map reduce).filter (·.reduced == false) = [] := by
    rw [List.filter_eq_nil_iff]; intro r hr; obtain ⟨x, _, rfl⟩ := List.mem_map.1 hr; simp [reduce]
  have same (n : Nat) : lineAmount (rs.map reduce) n = lineAmount rs n := by
    have : (rs.map reduce).filter (line · == n) = (rs.filter (line · == n)).map reduce := by
      rw [List.filter_map]; rfl
    simp only [lineAmount, this, List.map_map]; rfl
  have whole (x : Int) : rounded ((x : Rat) * (100 : Int) / 100) = x := by
    rw [show ((100 : Int) : Rat) = 100 from rfl, Rat.mul_div_cancel (by decide)]
    have half (y : Int) : ((y : Rat) + 1/2).floor = y := by
      rw [Rat.add_comm, Rat.floor_add_intCast, show (1/2 : Rat).floor = 0 by decide +kernel, Int.zero_add]
    unfold rounded
    split
    · rw [← Rat.intCast_neg, half, Int.neg_neg]
    · exact half x
  simp only [balance, deductions, all, none, moved, left, same, whole]
  have empty : (inputLines.map fun n => rounded (lineAmount [] n).tax).sum = 0 := by decide +kernel
  omega

/-- Vyporadani doplni soucet radku 52 presne na celorocni narok. Zalohovy koeficient proto meni jen to, kdy platce
odpocet dostane, ne jeho vysi za cely rok. -/
theorem settled_total (final : Int) (filed : List (Int × Int)) :
    (filed.map (·.2)).sum + settlement final filed = rounded (((filed.map (·.1)).sum : Rat) * final / 100) := by
  unfold settlement; omega

/-- Dorovnani drivejsich let znamena totez, jako kdyby se od zacatku pouzil vysledny koeficient. -/
theorem aligned_total (tax : Rat) (used final : Int) :
    tax * used / 100 + alignment tax used final = tax * final / 100 := by
  unfold alignment; grind

/-- Presne 94 % se krati, setina procenta navic uz ne. Bez plneni, jen s osvobozenymi plnenimi a s cistym dobropisem. -/
theorem coefficient_examples :
    [(9400, 600), (940001, 59999), (1, 2), (0, 0), (0, 50), (-100, 500), (100, 0)].map
      (fun ((c : Rat), e) => coefficient c e) = [94, 100, 34, 100, 0, 0, 100] := by decide +kernel

/-- Odhad 80 %: skutecnych 70 a 90 % se u bezneho nakupu neopravuje, 69 a 91 % ano. U majetku od roku 2025 se opravi
kazdy rozdil, do konce roku 2024 mel stejnou toleranci. -/
theorem revision_examples :
    [70, 90, 69, 91].map (revises false 2026 80) = [false, false, true, true] ∧
      [2024, 2025].map (revises true · 50 45) = [false, true] := by decide +kernel

/-- Najem za 3 miliony a zdanitelne sluzby za milion: s odhadem 40 % se za rok uplatni 40 000 Kc ze 100 000 Kc, na 25 %
se v prosinci vrati 15 000 Kc. -/
theorem settlement_example :
    coefficient 1000000 3000000 = 25 ∧ settlement 25 [(60000, 24000), (40000, 16000)] = -15000 := by decide +kernel

attribute [law_rule] percent proportional tolerance revises settlementDay sameYear fullFrom lifted coefficient credits
  exempts yearly settlement alignment exemptPostings earlier

end CzLaw.Dph.Kraceni
