import CzLaw.Zdp.Dpfo.Model

/-!
# CzLaw.Zdp.Dpfo.ForeignCredit — prosty zapocet dane zaplacene v zahranici (§ 38f)

Zapocet se pocita zvlast za kazdy stat a zvlast v obecnem a v samostatnem zakladu dane. Smluvni sazbu
statu zdroje potvrzuje vstup, text smluv model nenese.
-/

namespace CzLaw.Zdp.Dpfo

/-- § 38f odst. 3, 5 a 8: prijmy ze zdroju v jednom state po souvisejicich vydajich, dan tam zaplacena
a nejvyssi sazba, kterou smlouva statu zdroje dovoluje. Smlouvy omezuji dan procentem z hrube castky, proto lze
k prijmu po vydajich doplnit i prijem pred jejich odectenim. -/
structure ForeignIncome where
  income : Int
  taxPaid : Int
  treatyRatePct : Rat
  gross : Option Int := none
  deriving Repr

/-- Prijem, ze ktereho smlouva pocita nejvyssi dan statu zdroje. Bez vydaju je to primo prijem. -/
def ForeignIncome.treatyBase (f : ForeignIncome) : Int := f.gross.getD f.income

/-- § 38f odst. 3: zapocitatelna je jen dan, ktere prijem podleha v zahranici v souladu se smlouvou. -/
def ForeignIncome.eligibleTax (f : ForeignIncome) : Rat :=
  min (f.taxPaid : Rat) (percent f.treatyRatePct (f.treatyBase : Rat))

/-- § 38f odst. 2: prosty zapocet za jeden stat. Strop je soucin danove povinnosti a podilu prijmu ze zdroju
v zahranici na zakladu dane. -/
def simpleCredit (liability : Rat) (base : Rat) (f : ForeignIncome) (cap : Rat → Rat → Rat := (· * ·)) : Rat :=
  if base ≤ 0 then 0 else min f.eligibleTax (cap liability ((f.income : Rat) / base))

/-- § 38f odst. 2 a 8: zapocet se provede samostatne za kazdy stat a nejvyse do vzniklé danove povinnosti. -/
def foreignCredit (liability : Rat) (base : Rat) (sources : List ForeignIncome) (cap : Rat → Rat → Rat := (· * ·)) : Rat :=
  match sources with
  | [] => 0
  | fs => min (liability : Rat) (fs.map fun f => simpleCredit liability base f cap).sum

/-- Rocni vypocet se zapoctem a jeho casti: zapocet v obecnem a v samostatnem zakladu a dan zaplacena
v zahranici, kterou zapocist nelze. -/
structure CreditedResult where
  result : Result
  generalCredit : Rat
  separateCredit : Rat
  unclaimed : Rat
  deriving Repr, DecidableEq

/-- § 16, § 16a a § 38f odst. 2: pred zapoctem ponechame halere vyssi sazby i solidarniho zvyseni. Na cele Kc
zaokrouhlime jen jednou, az dan po zapoctu (§ 146 odst. 3 danoveho radu). -/
def beforeCredit (p : Params) (t : Taxpayer) : Rat :=
  solidarity p t + (tax16Halere p (reducedBase t p) : Rat) / 100

/-- Od roku 2021 v dani pred zapoctem neni solidarni zvyseni, halere v ni ma jen vyssi sazba. -/
theorem beforeCredit_later (p : Params) (t : Taxpayer) (valid : p.superGross = false) :
    beforeCredit p t = (tax16Halere p (reducedBase t p) : Rat) / 100 := by
  simp [beforeCredit, solidarity, valid, show ∀ v : Rat, 0 + v = v by grind]

theorem beforeCredit_ceil (p : Params) (t : Taxpayer) :
    (beforeCredit p t).ceil = incomeTax p t := by
  have whole : ∀ h : Int, ((h : Rat) / 100).ceil = DanovyRad.Rounding.roundUpFromHalere h := by
    intro h
    have up := Rat.le_ceil (x := (h : Rat) / 100)
    have down := Rat.ceil_lt (x := (h : Rat) / 100)
    have a : (h : Rat) ≤ ((100 * ((h : Rat) / 100).ceil : Int) : Rat) := by rw [Rat.intCast_mul]; grind
    have b : ((100 * ((h : Rat) / 100).ceil : Int) : Rat) < ((h + 100 : Int) : Rat) := by
      rw [Rat.intCast_mul, Rat.intCast_add]; grind
    have a := Rat.intCast_le_intCast.mp a
    have b := Rat.intCast_lt_intCast.mp b
    unfold DanovyRad.Rounding.roundUpFromHalere
    omega
  cases valid : p.superGross with
  | false => simp [beforeCredit_later p t valid, incomeTax, tax16, solidarity, valid, whole, show (0 : Rat).ceil = 0 by decide]
  | true =>
    have exact : ((tax16Halere p (reducedBase t p) : Int) : Rat) / 100 =
        (DanovyRad.Rounding.roundUpFromHalere (tax16Halere p (reducedBase t p)) : Rat) := by
      simp only [tax16Halere, valid, ite_true, rateBasic, reducedBase, roundDown100, DanovyRad.Rounding.roundUpFromHalere]
      rw [show ∀ q : Int, (15 * (q * 100) + 99) / 100 = 15 * q by omega]
      simp only [Rat.intCast_mul]
      grind
    rw [beforeCredit, exact, Rat.ceil_add_intCast, Int.add_comm, incomeTax, tax16]

/-- § 16ab, § 35ba, § 35c, § 38b a § 38f: rocni vypocet se zapoctem dane zaplacene v zahranici. Zapocet snizuje
dan podle § 16 pred slevami a od roku 2021 i dan ze samostatneho zakladu pred odectem nevycerpaneho bonusu. -/
-- MODEL: [foreign-credit.base] danovou povinnosti pro strop je dan podle § 16 pred slevami s presnosti na halere,
-- v roce 2020 vcetne solidarniho zvyseni. U samostatneho zakladu od roku 2021 je to dan podle § 16a.
-- Cisty model pocita podil i strop presne. Vychozi vystup zaokrouhli v obecnem zakladu procentni podil na dve
-- desetinna mista a strop na halere podle EPO za roky 2020 az 2026. V samostatnem zakladu od roku 2021 omezi zapocet
-- 15 % zahranicniho prijmu. Na cele koruny nahoru zaokrouhli oba az dan po zapoctu (§ 146 odst. 1 a 3 danoveho radu).
-- MODEL: [foreign-credit.scope] prijem po souvisejicich vydajich, zaplacenou dan a smluvni sazbu prebirame ze vstupu.
-- Metodu vyneti, staty bez smlouvy, zahranicni prijmy ze zamestnani (§ 38f odst. 4) a pozdejsi uplatneni
-- nezapoctene dane jako vydaje nepocitame.
def computeCredited (p : Params) (t : Taxpayer) (separateIncome : Option Int)
    (general separate : List ForeignIncome) (generalCap separateCap : Rat → Rat → Rat := (· * ·)) : CreditedResult :=
  let rb := reducedBase t p
  let d16 := incomeTax p t
  let generalCredit := foreignCredit (beforeCredit p t) (taxBase t p) general generalCap
  let c := credits35ba p t
  let before := (beforeCredit p t - generalCredit).ceil
  let applied := min c before
  let after := pos (before - c)
  let cb := childBenefit t.personal p.superGross
  let cc := min cb after
  let raw := cb - cc
  let bonus := if bonusIncomeThreshold p ≤ bonusIncome t ∧ bonusMin ≤ raw then cappedBonus p raw else 0
  let separateCredit := match separateIncome with
    | none => 0
    | some amount => foreignCredit (separateTax amount) (amount : Rat) separate separateCap
  let (calculated, bonus) := match separateIncome with
    | none => (after - cc, bonus)
    | some amount => offsetSeparate (after - cc) bonus (((separateTax amount : Rat) - separateCredit).ceil)
  let due := dueTax p t separateIncome calculated
  { result := {
      partial6 := partial6 t, partial7 := partial7 t, partial8 := partial8 t, partial9 := partial9 t,
      partial10 := partial10 t p, unusedLoss := unusedLoss t p, taxBase := taxBase t p, deductions := deductions t p,
      reducedBase := rb, tax16 := d16, credits35ba := c, creditsApplied := applied, taxAfterCredits := after,
      childBenefit := cb, childCredit := cc, annualBonus := bonus, taxComputed := calculated, taxDue := due,
      annualNet := due - bonus }
    generalCredit, separateCredit
    unclaimed := (((general ++ separate).map (·.taxPaid)).sum : Rat) - generalCredit - separateCredit }

/-- Bez zahranicnich prijmu dava vypocet se zapoctem stejny vysledek jako bezny rocni vypocet. -/
theorem computeCredited_nil (p : Params) (t : Taxpayer) (s : Option Int) :
    (computeCredited p t s [] []).result = compute p t s := by
  have whole : ∀ x : Int, ((x : Rat) - 0).ceil = x := by
    intro x
    have h : (x : Rat) - 0 = (x : Rat) := by grind
    rw [h]
    exact Rat.ceil_intCast x
  cases s <;> simp [computeCredited, compute, foreignCredit, whole, show beforeCredit p t - 0 = beforeCredit p t by grind, beforeCredit_ceil]

/-- § 38f odst. 2 a 3: za jeden stat nelze zapocist vice nez skutecne zaplacenou dan.
Pro tuto mez nezalezi na zpusobu zaokrouhleni stropu. -/
theorem simpleCredit_le_paid (liability : Rat) (base : Rat) (f : ForeignIncome) (cap : Rat → Rat → Rat)
    (ht : 0 ≤ f.taxPaid) : simpleCredit liability base f cap ≤ (f.taxPaid : Rat) := by
  have := Rat.intCast_nonneg.mpr ht
  unfold simpleCredit ForeignIncome.eligibleTax
  split <;> grind

/-- § 38f odst. 2 a 3: zapocet za stat je nezaporny a neprevysi zaplacenou dan ani cesky strop.
Pri nekladnem zakladu je cesky strop nulovy. Strop muze byt i zaokrouhleny, zachova-li nezapornost. -/
theorem simpleCredit_bounds (liability : Rat) (base : Rat) (f : ForeignIncome)
    (hl : 0 ≤ liability) (hi : 0 ≤ f.income) (hg : 0 ≤ f.treatyBase) (ht : 0 ≤ f.taxPaid) (hr : 0 ≤ f.treatyRatePct)
    (cap : Rat → Rat → Rat := (· * ·)) (h : ∀ l x, 0 ≤ l → 0 ≤ x → 0 ≤ cap l x := by exact fun _ _ => Rat.mul_nonneg) :
    let limit := if base ≤ 0 then 0 else cap liability ((f.income : Rat) / base)
    0 ≤ simpleCredit liability base f cap ∧
      simpleCredit liability base f cap ≤ min (f.taxPaid : Rat) limit := by
  have paid := Rat.intCast_nonneg.mpr ht
  have income := Rat.intCast_nonneg.mpr hi
  have treaty : 0 ≤ percent f.treatyRatePct (f.treatyBase : Rat) := by
    rw [percent, Rat.div_def]
    exact Rat.mul_nonneg (Rat.mul_nonneg (Rat.intCast_nonneg.mpr hg) hr) (by decide +kernel)
  unfold simpleCredit ForeignIncome.eligibleTax
  split
  · grind
  · next hb =>
    have share : 0 ≤ (f.income : Rat) / base := by
      rw [Rat.div_def]
      exact Rat.mul_nonneg income (Rat.le_of_lt (Rat.inv_pos.mpr (Rat.not_le.mp hb)))
    have := h _ _ hl share
    grind

/-- § 38f odst. 2 a 8: soucet po omezeni ceskou dani neprevysi dan zaplacenou ve vsech statech. -/
theorem foreignCredit_le_paid (liability : Rat) (base : Rat) (fs : List ForeignIncome)
    (cap : Rat → Rat → Rat) (ht : ∀ f ∈ fs, 0 ≤ f.taxPaid) :
    foreignCredit liability base fs cap ≤ ((fs.map (·.taxPaid)).sum : Rat) := by
  have upper : (fs.map fun f => simpleCredit liability base f cap).sum ≤
      ((fs.map (·.taxPaid)).sum : Rat) := by
    induction fs with
    | nil => simp
    | cons f fs ih =>
      have first := simpleCredit_le_paid liability base f cap (ht f (by simp))
      have rest := ih fun g hg => ht g (by simp [hg])
      simp only [List.map_cons, List.sum_cons]
      grind
  cases fs <;> simp only [foreignCredit] <;> grind

/-- Nezapoctena cast za oba zaklady dohromady neni zaporna ani pri korekci stropu. -/
theorem computeCredited_unclaimed_nonneg (p : Params) (t : Taxpayer) (s : Option Int)
    (general separate : List ForeignIncome) (generalCap separateCap : Rat → Rat → Rat)
    (hg : ∀ f ∈ general, 0 ≤ f.taxPaid) (hs : ∀ f ∈ separate, 0 ≤ f.taxPaid) :
    0 ≤ (computeCredited p t s general separate generalCap separateCap).unclaimed := by
  have g := foreignCredit_le_paid (beforeCredit p t) (taxBase t p) general generalCap hg
  simp only [computeCredited, List.map_append, List.sum_append]
  cases s with
  | none =>
    have z : 0 ≤ ((separate.map (·.taxPaid)).sum : Rat) := by
      induction separate with
      | nil => simp
      | cons f fs ih =>
        rw [List.map_cons, List.sum_cons]
        have first := Rat.intCast_nonneg.mpr (hs f (by simp))
        have rest := ih fun a ha => hs a (by simp [ha])
        grind
    grind
  | some amount =>
    have := foreignCredit_le_paid (separateTax amount) (amount : Rat) separate separateCap hs
    grind

/-- § 16a a § 38f: presun teze dividendy muze rocni dan snizit i zvysit. -/
theorem dividend_choice_2026 :
    let f : ForeignIncome := { income := 200000, taxPaid := 30000, treatyRatePct := 15 }
    let withWage : Taxpayer := { employment := 2400000 }
    let dividend : Capital := { other := 200000 }
    let a := computeCredited p2026 { withWage with capital := dividend } none [f] []
    let b := computeCredited p2026 withWage (some 200000) [] [f]
    let c := computeCredited p2026 { capital := dividend } none [] []
    let d := computeCredited p2026 {} (some 200000) [] []
    b.result.annualNet - a.result.annualNet = -16000 ∧
    d.result.annualNet - c.result.annualNet = 30000 := by decide +kernel

/-- § 38f odst. 2: dividenda 100 000 Kc v samostatnem zakladu se srazenou dani 15 000 Kc ma ceskou dan po
zapoctu nulovou. Ze srazenych 30 000 Kc se pri smluvni sazbe 15 % zapocte 15 000 Kc a zbytek zustane. -/
theorem separate_credit_example :
    let a := computeCredited p2026 {} (some 100000) [] [⟨100000, 15000, 15, none⟩]
    let b := computeCredited p2026 {} (some 100000) [] [⟨100000, 30000, 15, none⟩]
    (a.separateCredit, a.result.taxComputed, a.unclaimed) = (15000, 0, 0) ∧
    (b.separateCredit, b.result.taxComputed, b.unclaimed) = (15000, 0, 15000) := by decide +kernel

/-- § 38f odst. 2: v obecnem zakladu urci strop podil zahranicniho prijmu na zakladu dane. Mzda 600 000 Kc
a zahranicni dividenda 100 000 Kc davaji dan 105 000 Kc, na dividendu z ni pripada 15 000 Kc. -/
theorem general_credit_example :
    let t : Taxpayer := { employment := 600000, capital := { other := 100000 } }
    let r := computeCredited p2026 t none [⟨100000, 20000, 25, none⟩] []
    (r.result.tax16, r.generalCredit, r.unclaimed, r.result.taxAfterCredits) = (105000, 15000, 5000, 59160) := by
  decide +kernel

/-- § 38f odst. 2, 3 a 8: z prvniho statu omezi zapocet podil prijmu na zakladu (6 000 Kc), z druheho zaplacena dan.
Soucet neprevysi celou danovou povinnost 10 000 Kc. Bez kladneho zakladu neni k cemu zapocitat. -/
theorem foreign_credit_examples :
    let a : ForeignIncome := ⟨60000, 12000, 15, none⟩
    let b : ForeignIncome := ⟨50000, 5000, 15, none⟩
    [a.eligibleTax, b.eligibleTax] = [9000, 5000] ∧
    [foreignCredit 10000 100000 [a], foreignCredit 10000 100000 [b], foreignCredit 10000 100000 [a, b]] = [6000, 5000, 10000] ∧
    [simpleCredit 10000 0 a, simpleCredit 10000 (-1) a, simpleCredit 10000 1 ⟨1, 5, 100, none⟩, foreignCredit 10000 100000 []] =
      [0, 0, 1, 0] := by decide +kernel

/-- § 38f odst. 3: urok 100 000 Kc snizily vydaje 60 000 Kc a stat zdroje z nej srazil 10 000 Kc. Smlouva s limitem 10 %
z hrube castky celou srazku dovoluje, takze ji omezi az cesky strop 15 % ze 40 000 Kc. Pri nizsi srazce 5 000 Kc se
zapocte cela, z prijmu po vydajich by smluvni strop byl jen 4 000 Kc. -/
theorem treaty_gross_examples :
    let credit (paid : Int) (gross : Option Int) := simpleCredit 15000 100000 ⟨40000, paid, 10, gross⟩
    [credit 10000 (some 100000), credit 5000 (some 100000), credit 5000 none] = [6000, 5000, 4000] := by decide +kernel

/-- § 16ab odst. 1 az 3 a § 38f: bonus 15 204 Kc na dite se odecte od dane ze samostatneho zakladu po zapoctu. Kdyz je
bonus vyssi, zbytek se vyplati. -/
theorem separate_bonus_examples :
    let result (dividend paid : Int) :=
      let r := computeCredited p2026 { employment := 134400, personal := { children := kids [false] } } (some dividend) []
        [⟨dividend, paid, 15, none⟩]
      [r.result.taxComputed, r.result.annualBonus, r.result.annualNet]
    [result 200000 10000, result 50000 0] = [[4796, 0, 4796], [0, 7704, -7704]] := by decide +kernel

/-- § 16a v roce 2020 a § 146 odst. 1 danoveho radu: halere solidarniho zvyseni i zapoctu se scitaji presne, na cele Kc
se zaokrouhli az vysledna dan. -/
theorem credit_2020_example :
    let t : Taxpayer := { employment := 2100000, employerPremium := 603676, capital := { other := 100003 } }
    let r := computeCredited p2020 t none [⟨100003, 20000, 15, none⟩] []
    (beforeCredit p2020 t, r.generalCredit) = (4504944 / 10, 1500045 / 100) ∧
    (r.result.tax16, r.result.taxAfterCredits) = (450495, 410654) := by decide +kernel

/-- § 16 odst. 1 pism. b) a § 146 odst. 3 danoveho radu: halere vyssi sazby zustanou v dani az do odecteni zapoctu.
Dan zaokrouhlena uz pred zapoctem by byla o korunu vyssi. -/
theorem credit_high_rate_example :
    let t : Taxpayer := { employment := 1900000, capital := { other := 308000 } }
    let r := computeCredited p2026 t none [⟨308000, 100000, 35, none⟩] []
    (beforeCredit p2026 t, r.result.tax16) = (36681504 / 100, 366816) ∧
    ((beforeCredit p2026 t - r.generalCredit).ceil, ((r.result.tax16 : Rat) - r.generalCredit).ceil) = (315647, 315648) := by
  decide +kernel

attribute [law_rule] beforeCredit ForeignIncome ForeignIncome.eligibleTax simpleCredit foreignCredit computeCredited

end CzLaw.Zdp.Dpfo
