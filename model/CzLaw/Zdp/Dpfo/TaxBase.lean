import CzLaw.Zdp.Dpfo.Taxpayer

/-!
# CzLaw.Zdp.Dpfo.TaxBase — dilci zaklady dane, ztraty a zdanitelne prijmy
-/

namespace CzLaw.Zdp.Dpfo

/-! ## Dilci zaklady dane -/

/-- § 6: prijem vcetne povinneho pojistneho podle odst. 12 ve zneni pro rok 2020.
-- MODEL: [employment.annual] vstup zahrnuje prijmy ze zamestnani v rocnim zakladu dane. U tuzemskych DPP
rozhoduje o zahrnuti modul Agreements (§ 6 odst. 4, § 36 odst. 6). Vypocet pro zahranici
podle § 6 odst. 13 neni zahrnut. -/
def partial6 (t : Taxpayer) : Int := pos (t.employment + t.employerPremium)

/-- § 7 odst. 3: uhrn zahrnutych prijmu pred vydaji. -/
def SelfEmployed.income (s : SelfEmployed) : Rat := s.craft + s.trade + s.bizRent + s.other

/-- § 7 odst. 7: pausalni vydaje, kazde pismeno se svym stropem. -/
-- MODEL: [flat-expenses.precision] cisty model zachova presne vydaje az do § 16 odst. 2. Vychozi vystup
-- zaokrouhli procentni vydaje kazde sazby na cele Kc podle EPO za rok 2025 (doc/otazky.md, otazka 9).
def SelfEmployed.flatExpenses (s : SelfEmployed) : Rat :=
  s.originalFlatExpenses.getD <|
    min (percent flatCraftPct s.craft) flatCraftCap +
    min (percent flatTradePct s.trade) flatTradeCap +
    min (percent flatBizRentPct s.bizRent) flatBizRentCap +
    min (percent flatOtherPct s.other) flatOtherCap

-- MODEL: [business.allocation] rozdeleni podle § 12 prebirame ze vstupu. § 13 pro jedinou spolupracujici osobu resi modul Cooperation.
-- Pausal musi byt podle § 12 pripustny. Autorske prijmy podle § 7 odst. 6 jsou vylouceny.
/-- § 7 odst. 3 a 7: vydaje zvoleneho rezimu. -/
def SelfEmployed.expenses (s : SelfEmployed) : Rat :=
  let own : Rat := match s.mode with
    | .flat => s.flatExpenses
    | .actual => s.actualExpenses
  own + s.sharedExpenses

/-- § 23 odst. 8 pism. b) bod 2 a 3: uprava rozdilu mezi prijmy a vydaji za obdobi pred zmenou. Pri danove
evidenci o pohledavky, dluhy a nespotrebovane zasoby, pri vydajich procentem z prijmu jen o pohledavky. -/
-- MODEL: [transition.direction] pohledavky a zasoby zaklad zvysuji, dluhy ho snizuji. Zakon rika jen, ze se
-- rozdil o tyto hodnoty upravi. Stavy prebirame ze vstupu, rezervy, financni leasing, ucetnictvi (bod 1) a najem
-- podle § 9 nepocitame. Uhradu techto pohledavek v dalsim roce uz poplatnik do prijmu nezahrne (§ 23 odst. 4 pism. d).
def SelfEmployed.transitionAdjustment (s : SelfEmployed) : Int :=
  match s.transition, s.mode with
  | none, _ => 0
  | some t, .actual => t.receivables - t.debts + t.stock
  | some t, .flat => t.receivables

/-- § 7: dilci zaklad dane; muze byt zaporny (ztrata, § 5 odst. 3). -/
-- MODEL: [actual-expenses.eligible] skutecne vydaje jsou jiz danove uznatelne podle § 23 az 33.
-- Bez zadanych stavu podle § 23 odst. 8 predpokladame, ze po tomto roce zpusob uplatnovani vydaju zustava.
def partial7 (t : Taxpayer) : Rat :=
  t.selfEmployed.income - t.selfEmployed.expenses + t.selfEmployed.transitionAdjustment

attribute [law_rule] partial6 SelfEmployed.income SelfEmployed.flatExpenses SelfEmployed.expenses
  SelfEmployed.transitionAdjustment partial7

/-- § 8 odst. 2: prijmem ze splaceni kazdeho cenneho papiru je jen kladny rozdil. -/
def Capital.redemptionIncome (c : Capital) : Int :=
  (c.redemptions.map fun r => pos (r.received - r.deduction)).sum

/-- § 38b a § 7a odst. 1 pism. b) bod 4: zdanitelne prijmy § 8 pred vydaji, vcetne uroku z uctu. -/
def Capital.income (c : Capital) : Int :=
  c.other + c.businessInterest + (c.loans.map (·.received)).sum + c.redemptionIncome + (c.benefits.map (·.received)).sum

/-- § 8 odst. 2, 4 az 6: dilci zaklad z kapitaloveho majetku v obecnem zakladu dane. -/
-- MODEL: [capital.net] vstup je po osvobozeni a bez konecne srazky (§ 8 odst. 3). Kazdou zapujcku zadavame
-- zvlast s financujicim urokem, ktery k ni patri. U zahranicnich plneni cast prispevku nebo
-- pojistneho prirazena k dane vyplate dle § 8 odst. 6 prichazi ze vstupu. Castky jsou v Kc,
-- bez volby § 16a a bez vylouceni dvojiho zdaneni. Prirazeni mezi manzeli podle odst. 7 je vstupem.
def partial8 (t : Taxpayer) : Int :=
  let c := t.capital
  let applied (r : CapitalPayment) := min r.received r.deduction
  c.income - (c.loans.map applied).sum - (c.benefits.map applied).sum

/-- § 9 odst. 3 a 4: skutecne nebo pausalni vydaje. -/
-- MODEL: [flat-rent.precision] cisty model zachova presne procentni vydaje. Vychozi vystup je zaokrouhli
-- na cele Kc podle prilohy c. 2 EPO za rok 2025.
-- MODEL: [rent.marital] prijmy z najmu spolecneho jmeni zahrnuje jediny z manzelu (§ 9 odst. 2).
def Rent.expenses (r : Rent) : Rat :=
  match r.mode with
  | .flat => r.originalFlatExpenses.getD (min (percent flatRentPct r.income) flatRentCap)
  | .actual => r.actualExpenses

/-- § 9: dilci zaklad dane; muze byt zaporny (ztrata, § 5 odst. 3). -/
def partial9 (t : Taxpayer) : Rat := t.rent.income - t.rent.expenses

attribute [law_rule] Capital.redemptionIncome Capital.income partial8 Rent.expenses partial9

/-! ## Ostatni prijmy podle § 10 -/

/-- Jeden druh ostatniho prijmu s osvobozenim "do limitu": pokud uhrn prijmu
nepresahne limit, je osvobozen cely; jinak se zdani cely rozdil prijmu a vydaju.
§ 10 odst. 4: vyssi vydaje nez prijem se nezohlednuji (ztrata se nepreda). -/
def exemptUpTo (limit proceeds cost : Int) : Int :=
  if proceeds ≤ limit then 0 else pos (proceeds - cost)

/-- § 4 odst. 1 pism. t, zj: splneni hodnotoveho testu pro zpusobile prevody. -/
def Transfers.withinLimit (s : Transfers) (limit : Int) : Bool :=
  s.annualTotal.getD s.proceeds ≤ limit

/-- § 4 odst. 1 pism. t, zj a § 10 odst. 4: po prekroceni rocniho limitu
vstoupi do dilciho zakladu jen prevody bez jineho osvobozeni a jejich vydaje. -/
def Transfers.gain (s : Transfers) (limit : Int) : Rat :=
  let ordinary := if s.withinLimit limit then 0 else s.proceeds - s.cost
  max (ordinary + s.excludedProceeds - s.excludedCost) 0

/-- § 10 odst. 4: dalsi zdanitelne prevody tehoz druhu vstupuji pred omezenim vydaju.
Na hodnotovy test § 4 odst. 1 pism. zj) nemaji narok. -/
def Transfers.withTaxable (s : Transfers) (d : DerivativeIncome) : Transfers :=
  { s with excludedProceeds := s.excludedProceeds + d.proceeds, excludedCost := s.excludedCost + d.cost }

theorem Transfers.limit_unchanged (s : Transfers) (d : DerivativeIncome) (limit : Int) :
    (s.withTaxable d).withinLimit limit = s.withinLimit limit := rfl

theorem Transfers.gain_withTaxable (s : Transfers) (d : DerivativeIncome) (limit : Int) :
    (s.withTaxable d).gain limit =
      max ((if s.withinLimit limit then 0 else s.proceeds - s.cost) +
        (s.excludedProceeds + d.proceeds) - (s.excludedCost + d.cost)) 0 := rfl

/-- § 10 odst. 4: k vydajum prevysujicim prijem z prodeje nemovitych veci se neprihlizi. -/
def PropertyIncome.gain (x : PropertyIncome) : Rat := max (x.proceeds - x.cost) 0

/-- § 10 odst. 4: ztratu z derivatu nelze odecist od zisku jineho druhu. -/
def DerivativeIncome.gain (d : DerivativeIncome) : Rat := max (d.proceeds - d.cost) 0

/-- § 10 odst. 3 pism. a): jen pro druh zpusobily k osvobozeni a cely rocni uhrn. -/
def DerivativeIncome.afterExemption (d : DerivativeIncome) (year : Nat) : DerivativeIncome :=
  if year ≥ 2024 && d.proceeds ≤ otherIncomeExemptLimit .tax2024 then {} else d

/-- § 10: dilci zaklad dane z vybranych druhu ostatnich prijmu.
-- MODEL: [aggregate.holding] u souhrnnych vstupu casovy test (§ 4 odst. 1 pism. u, zk) potvrzuje uzivatel.
Modul Crypto prideli zdanitelnou cast kvalifikovanych prevodu podle § 4 odst. 3. Uhrn pro hodnotovy test zahrnuje i prevody
osvobozene dobou drzby.
-- MODEL: [crypto.types] k prevodum podle § 10 odst. 1 pism. b) bodu 3 lze vedle kryptoaktiv pridat
jen zdanitelne prevody prav vyclenene zvolenym vykladem. Samostatne druhy v derivatives se neprekryvaji. -/
def partial10 (t : Taxpayer) (p : Params := p2026) : Rat :=
  t.other.securities.gain securitiesExemptLimit + t.other.crypto.gain cryptoExemptLimit +
  (exemptUpTo (otherIncomeExemptLimit p.period) t.other.occasional t.other.occasionalCost + taxableGifts t.other.gifts p) +
  t.other.property.gain + t.other.interests.gain 0 + (t.other.derivatives.map (·.gain)).sum

attribute [law_rule] exemptUpTo Transfers.withinLimit Transfers.gain Transfers.withTaxable
  PropertyIncome.gain DerivativeIncome.gain DerivativeIncome.afterExemption partial10

theorem derivative_gain_nonneg (d : DerivativeIncome) : 0 ≤ d.gain := by
  unfold DerivativeIncome.gain
  grind

/-- Rozdil v § 10 je stejny pro libovolne portfolio vcetne ztrat z akcii i krypta. -/
theorem derivative_contribution (t : Taxpayer) (ds : List DerivativeIncome) :
    partial10 { t with other.derivatives := ds } - partial10 { t with other.derivatives := [] } =
      (ds.map (·.gain)).sum := by
  simp only [partial10, List.map_nil, List.sum_nil]
  grind

theorem derivative_single (t : Taxpayer) (d : DerivativeIncome) :
    partial10 { t with other.derivatives := [d] } =
      partial10 { t with other.derivatives := [] } + d.gain := by
  simp [partial10, Rat.add_zero]

theorem derivative_empty (t : Taxpayer) :
    partial10 { t with other.derivatives := [{}] } = partial10 { t with other.derivatives := [] } := by
  rw [derivative_single, show ({} : DerivativeIncome).gain = 0 by decide +kernel, Rat.add_zero]

/-! ## Zaklad dane a uplatneni ztrat -/

/-- § 5 odst. 2 a 3: zaklad dane je soucet dilcich zakladu; ztrata z § 7 a § 9
snizuje jen uhrn dilcich zakladu § 7 az § 10, nikoli § 6.
-- MODEL: [ordinary.base] radek 42 pred odectem drivejsi ztraty podle § 34. -/
def taxBase (t : Taxpayer) (p : Params := p2026) : Rat :=
  partial6 t + max (partial7 t + partial8 t + partial9 t + partial10 t p) 0

/-- § 5 odst. 3: letosni ztrata zbyvajici po zapocteni proti § 7 az 10. -/
def unusedLoss (t : Taxpayer) (p : Params := p2026) : Rat := max (-(partial7 t + partial8 t + partial9 t + partial10 t p)) 0

/-- § 34 odst. 1: odepisovani dle poradi zvoleneho poplatnikem, mzda se proti ztrate nezapocte. -/
def lossUses (p : Params) (t : Taxpayer) : List LossUse :=
  applyLosses p.year (taxBase t p - partial6 t) t.priorLosses

/-- § 34 odst. 1: zaklad po uplatneni drivejsich ztrat (radek 45). -/
def baseAfterLoss (t : Taxpayer) (p : Params := p2026) : Rat :=
  match t.priorLosses with
  | [] => taxBase t p
  | _ => taxBase t p - ((lossUses p t).map (·.used)).sum

attribute [law_rule] taxBase unusedLoss lossUses baseAfterLoss

/-! ## Zdanitelne prijmy pred odectenim vydaju -/

/-- Zdanitelne prijmy podle § 8 az 10 pred odectenim vydaju, bez prijmu
osvobozenych podle § 4 a § 10 odst. 3. -/
def otherTaxableIncome (t : Taxpayer) (p : Params := p2026) : Rat :=
  let proceeds (s : Transfers) (limit : Int) :=
    s.excludedProceeds + (if s.withinLimit limit then 0 else s.proceeds)
  t.capital.income + t.rent.income + proceeds t.other.securities securitiesExemptLimit +
    proceeds t.other.crypto cryptoExemptLimit +
    ((if t.other.occasional ≤ otherIncomeExemptLimit p.period then 0 else t.other.occasional) + taxableGifts t.other.gifts p) +
    t.other.property.proceeds + proceeds t.other.interests 0 + (t.other.derivatives.map (·.proceeds)).sum

theorem derivative_proceeds (t : Taxpayer) (ds : List DerivativeIncome) :
    otherTaxableIncome { t with other.derivatives := ds } =
      otherTaxableIncome { t with other.derivatives := [] } + (ds.map (·.proceeds)).sum := by
  simp [otherTaxableIncome, Rat.add_zero]

/-- § 38b: celkove zdanitelne prijmy pred odectenim vydaju. -/
def taxableIncome (t : Taxpayer) (p : Params := p2026) : Rat := pos t.employment + t.selfEmployed.income + otherTaxableIncome t p

attribute [law_rule] otherTaxableIncome taxableIncome

/-! ## Shoda druhu prijmu podle § 10 pred odectenim vydaju a po nem -/

private def Transfers.nonnegWithoutCosts (s : Transfers) : Prop :=
  0 ≤ s.proceeds ∧ 0 ≤ s.excludedProceeds ∧ s.cost = 0 ∧ s.excludedCost = 0

private theorem gain_without_costs {s : Transfers} (h : s.nonnegWithoutCosts) (limit : Int) :
    s.gain limit = s.excludedProceeds + (if s.withinLimit limit then 0 else s.proceeds) := by
  obtain ⟨ordinary, excluded, cost, excludedCost⟩ := h
  simp only [Transfers.gain, cost, excludedCost]
  split <;> grind

/-- U nezapornych prijmu bez vydaju musi dilci zaklad § 10 odpovidat uhrnu zdanitelnych prijmu po odecteni
§ 8 a § 9. Pri pridani druhu prijmu tak zkontrolujeme oba vypocty i jejich osvobozeni. -/
private theorem partial10_matches_income (t : Taxpayer) (p : Params)
    (securities : t.other.securities.nonnegWithoutCosts) (crypto : t.other.crypto.nonnegWithoutCosts)
    (interests : t.other.interests.nonnegWithoutCosts)
    (occasional : 0 ≤ t.other.occasional ∧ t.other.occasionalCost = 0)
    (property : 0 ≤ t.other.property.proceeds ∧ t.other.property.cost = 0)
    (derivatives : ∀ d ∈ t.other.derivatives, 0 ≤ d.proceeds ∧ d.cost = 0) :
    partial10 t p = otherTaxableIncome t p - t.capital.income - t.rent.income := by
  have gains : t.other.derivatives.map (·.gain) = t.other.derivatives.map (·.proceeds) := by
    apply List.map_congr_left
    intro d hd
    obtain ⟨nonneg, cost⟩ := derivatives d hd
    simp only [DerivativeIncome.gain, cost]
    grind
  have sale : t.other.property.gain = t.other.property.proceeds := by
    simp only [PropertyIncome.gain, property.2]
    grind
  have exempt : exemptUpTo (otherIncomeExemptLimit p.period) t.other.occasional t.other.occasionalCost =
      (if t.other.occasional ≤ otherIncomeExemptLimit p.period then 0 else t.other.occasional) := by
    unfold exemptUpTo pos
    split <;> omega
  rw [partial10, otherTaxableIncome, gain_without_costs securities, gain_without_costs crypto,
    gain_without_costs interests, gains, sale, exempt]
  push_cast
  grind

end CzLaw.Zdp.Dpfo
