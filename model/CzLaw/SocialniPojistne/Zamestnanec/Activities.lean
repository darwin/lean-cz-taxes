import CzLaw.SocialniPojistne.Zamestnanec.Model

/-!
# CzLaw.SocialniPojistne.Zamestnanec.Activities — zvysene sazby zamestnavatele (§ 5a a § 7 odst. 1 zakona c. 589/1992 Sb.)

Za zdravotnicke zachranare a podnikove hasice plati zamestnavatel vyssi pojistne od roku 2023, za praci zarazenou do
ctvrte kategorie od roku 2025. Pojistne zamestnance se nemeni. Kdo v mesici delal i jinou praci, tomu se zaklad rozdeli
podle odpracovanych hodin.
-/

namespace CzLaw.SocialniPojistne.Zamestnanec

/-- § 5a odst. 1 pism. b) a c): cinnosti se zvysenou sazbou.
-- MODEL: [activity.category] zarazeni prace do ctvrte kategorie (§ 37d odst. 2 zakona c. 155/1995 Sb.) ani cinnost
-- zachranare nebo podnikoveho hasice model neposuzuje, potvrzuje je uzivatel. -/
inductive Activity where
  | rescue | hazardous
  deriving BEq, DecidableEq

/-- § 7 odst. 1 pism. b) a c): sazba v prvnim az tretim roce a sazba konecna. Zvyseni plati jen na duchodove pojisteni. -/
def raisedRateFirst : Rat := 26.8
def raisedRateSecond : Rat := 27.8
def raisedRateThird : Rat := 28.8
def raisedRateFinal : Rat := 29.8
def raisedPensionFirst : Rat := 23.5
def raisedPensionSecond : Rat := 24.5
def raisedPensionThird : Rat := 25.5
def raisedPensionFinal : Rat := 26.5

/-- Rok, od ktereho plati zvysena sazba dane cinnosti. Dokladaji ho citace jednotlivych sazeb (§ 7 odst. 1 pism. b) a c)). -/
def Activity.since : Activity → Int
  | .rescue => 2023
  | .hazardous => 2025

/-- § 7 odst. 1 pism. b) a c): sazba z casti zakladu pripadajici na cinnost. Pred zavedenim plati bezna sazba. -/
def raisedRate (year : Nat) (a : Activity) : Rat :=
  if year < a.since then employerRate else if year == a.since then raisedRateFirst
  else if year == a.since + 1 then raisedRateSecond else if year == a.since + 2 then raisedRateThird else raisedRateFinal

/-- § 7 odst. 1 pism. b) a c): cast sazby na duchodove pojisteni. -/
def raisedPension (year : Nat) (a : Activity) : Rat :=
  if year < a.since then employerPensionRate else if year == a.since then raisedPensionFirst
  else if year == a.since + 1 then raisedPensionSecond else if year == a.since + 2 then raisedPensionThird else raisedPensionFinal

/-- § 5a odst. 1: zaklady zamestnavatele podle pism. a), b) a c). -/
structure Bases where
  ordinary : Int
  rescue : Int := 0
  hazardous : Int := 0
  deriving DecidableEq

def Bases.total (b : Bases) : Int := pos b.ordinary + pos b.rescue + pos b.hazardous

/-- Prevede cast bezneho zakladu do zakladu zvlastni cinnosti, nejvys to, co v nem zbyva. -/
def Bases.move (b : Bases) (a : Activity) (amount : Int) : Bases :=
  let part := min (pos amount) b.ordinary
  match a with
  | .rescue => ⟨b.ordinary - part, b.rescue + part, b.hazardous⟩
  | .hazardous => ⟨b.ordinary - part, b.rescue, b.hazardous + part⟩

theorem Bases.move_total (b : Bases) (a : Activity) (amount : Int) :
    (b.move a amount).ordinary + (b.move a amount).rescue + (b.move a amount).hazardous =
      b.ordinary + b.rescue + b.hazardous := by
  cases a <;> simp only [Bases.move] <;> omega

/-- Hodiny jednoho zamestnani v mesici: ve zvlastni cinnosti a celkem. -/
structure ActivityHours where
  special : Rat
  worked : Rat

/-- § 5a odst. 2: cast zakladu pripadajici na zvlastni cinnost, zaokrouhlena na cele koruny nahoru. -/
def raisedPart (base : Rat) (h : ActivityHours) : Int := (base * h.special / h.worked).ceil

/-- § 5a odst. 2: hodiny, podle kterych se zaklad deli. Mesic bez odpracovane hodiny prebira pomer z nejblizsiho
predchoziho mesice. Vstup nese mesice tehoz zamestnani od posuzovaneho mesice zpet.
-- MODEL: [activity.previous] stejne postupujeme i v letech 2023 a 2024, kdy zakon mesic bez odpracovane hodiny neresil. -/
def governing {α : Type} (hours : α → Option ActivityHours) (months : List α) : Option α :=
  months.find? fun m => (hours m).all (·.worked > 0)

/-- § 5a odst. 1 a § 7 odst. 1 a 3: pojistne z uhrnu za vsechny zamestnance, zaokrouhlene u kazde sazby zvlast.
-- MODEL: [activity.rounding] zakon zaokrouhluje pojistne. U vice sazeb se ridime tiskopisem CSSZ (Prehled o vysi pojistneho,
-- body 2, 4 a 6), ktery nahoru zaokrouhluje kazdou dilci castku. -/
def employerPremium (year : Nat) (rows : List Bases) : Int :=
  employerMonth (rows.map (·.ordinary)) + (percent (raisedRate year .rescue) (rows.map (pos ·.rescue)).sum).ceil
    + (percent (raisedRate year .hazardous) (rows.map (pos ·.hazardous)).sum).ceil

attribute [law_rule] raisedRateFirst raisedRateSecond raisedRateThird raisedRateFinal raisedPensionFirst raisedPensionSecond
  raisedPensionThird raisedPensionFinal raisedRate raisedPension raisedPart governing employerPremium

/-! ## Vlastnosti -/

/-- Vsechny sazby se lisi jen duchodovym pojistenim. -/
theorem raised_rate_split (year : Nat) (a : Activity) :
    employerSicknessRate + raisedPension year a + employmentPolicyRate = raisedRate year a := by
  unfold raisedRate raisedPension
  repeat' split
  all_goals decide +kernel

/-- Zvysena sazba nikdy neni nizsi nez bezna. -/
theorem raised_rate_ge (year : Nat) (a : Activity) : employerRate ≤ raisedRate year a := by
  unfold raisedRate
  repeat' split
  all_goals decide +kernel

/-- Pred ucinnosti se cinnost do pojistneho nepromitne. -/
theorem raised_rate_before (year : Nat) (a : Activity) (h : year < a.since) : raisedRate year a = employerRate := by
  simp [raisedRate, h]

/-- § 5a odst. 2: zbytek zakladu po odecteni zvlastni casti je pomerna cast na jine cinnosti zaokrouhlena dolu. -/
theorem ordinary_part_floor (base : Int) (h : ActivityHours) (worked : 0 < h.worked) :
    base - raisedPart base h = ((base : Rat) * (h.worked - h.special) / h.worked).floor := by
  have split : (base : Rat) * (h.worked - h.special) / h.worked = (base : Rat) - base * h.special / h.worked := by
    have : h.worked ≠ 0 := by grind
    grind
  rw [split, raisedPart, Rat.ceil_eq_neg_floor_neg]
  generalize (base : Rat) * h.special / h.worked = x
  rw [Rat.sub_eq_add_neg, Rat.add_comm, Rat.floor_add_intCast]
  omega

private theorem ceil_add_le (a b : Rat) : (a + b).ceil ≤ a.ceil + b.ceil := by
  rw [Rat.ceil_le_iff]
  have ha := Rat.le_ceil (x := a)
  have hb := Rat.le_ceil (x := b)
  rw [Rat.intCast_add]
  grind

private theorem percent_mono {a b : Rat} (h : a ≤ b) (n : Int) (hn : 0 ≤ n) : percent a n ≤ percent b n := by
  have hq : (0 : Rat) ≤ n := by exact_mod_cast hn
  have := Rat.mul_le_mul_of_nonneg_left h hq
  unfold percent
  grind

/-- Rozdeleni zakladu mezi sazby pojistne nikdy nesnizi, proti bezne sazbe z celeho zakladu ho muze jen zvysit. -/
theorem raised_premium_ge (year : Nat) (b : Bases) : employerMonth [b.total] ≤ employerPremium year [b] := by
  have nonneg (n : Int) : 0 ≤ pos n := by unfold pos; omega
  have total : pos b.total = pos b.ordinary + pos b.rescue + pos b.hazardous := by unfold Bases.total pos; omega
  have parts : percent employerRate ((pos b.ordinary + pos b.rescue + pos b.hazardous : Int) : Rat) =
      percent employerRate (pos b.ordinary) + percent employerRate (pos b.rescue) + percent employerRate (pos b.hazardous) := by
    unfold percent
    push_cast
    grind
  have rescue := ceil_mono (percent_mono (raised_rate_ge year .rescue) _ (nonneg b.rescue))
  have hazardous := ceil_mono (percent_mono (raised_rate_ge year .hazardous) _ (nonneg b.hazardous))
  have first := ceil_add_le (percent employerRate (pos b.ordinary) + percent employerRate (pos b.rescue))
    (percent employerRate (pos b.hazardous))
  have second := ceil_add_le (percent employerRate (pos b.ordinary)) (percent employerRate (pos b.rescue))
  simp only [employerMonth, employerPremium, List.map_cons, List.map_nil, List.sum_cons, List.sum_nil, Int.add_zero, total, parts]
  omega

/-- Bez zvlastnich cinnosti zustava jedna bezna sazba z uhrnu. -/
theorem ordinary_premium (year : Nat) (bases : List Int) :
    employerPremium year (bases.map (⟨·, 0, 0⟩)) = employerMonth bases := by
  have zero (xs : List Int) : (xs.map fun _ => (0 : Int)).sum = 0 := by induction xs <;> simp_all
  have none (rate : Rat) : (percent rate 0).ceil = 0 := by simp [percent]; decide +kernel
  have pos_zero : pos 0 = 0 := rfl
  simp [employerPremium, Function.comp_def, zero, none, pos_zero]

/-- § 5a odst. 2: mesic bez odpracovane hodiny prebira pomer z nejblizsiho predchoziho mesice, pulhodina uz staci. -/
theorem governing_month :
    let hours (n : Rat) := some (⟨1, n⟩ : ActivityHours)
    [governing id [hours 0, hours 0.5, hours 160], governing id [hours 0, none], governing id [hours 0]].map (·.map (·.map (·.worked))) =
      [some (some 0.5), some none, none] := by decide +kernel

end CzLaw.SocialniPojistne.Zamestnanec
