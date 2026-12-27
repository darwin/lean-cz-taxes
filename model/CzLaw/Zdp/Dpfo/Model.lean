import CzLaw.Basic
import CzLaw.DanovyRad.Rounding.Model
import CzLaw.Zdp.Dpfo.Params
import CzLaw.Zdp.Dpfo.Gifts
import CzLaw.Zdp.Dpfo.Losses

/-!
# CzLaw.Zdp.Dpfo.Model — vypocet dane z prijmu fyzickych osob za rok

Model rocniho vypoctu podle casti prvni zakona c. 586/1992 Sb. (a casti treti pro
slevy a zvyhodneni) pro danoveho rezidenta CR. Poradi vypoctu sleduje radky danoveho
priznani:

1. dilci zaklady dane § 6 az § 10,
2. zaklad dane § 5 (ztrata z § 7 a § 9 snizuje jen uhrn § 7 az § 10),
3. nezdanitelne casti § 15, zaokrouhleni na sta Kc dolu § 16 odst. 2,
4. dan § 16 (15 % / 23 %), zaokrouhleni nahoru na cele Kc,
5. slevy § 35ba, danove zvyhodneni a bonus § 35c, dan poplatnika § 16ab,
6. predepsana dan podle § 38b a jeji rocni rozdil proti naroku na bonus.

Co model zamerne vynechava, je oznaceno `-- MODEL:` a shrnuto v `doc/hranice-modelu.md`.
-/

namespace CzLaw.Zdp.Dpfo

/-- Zpusob uplatneni vydaju u § 7 a § 9. -/
inductive ExpenseMode where
  | actual
  | flat
  deriving Repr, DecidableEq

/-- § 23 odst. 8 pism. b) bod 2 a 3: stavy ke konci zdanovaciho obdobi, po kterem poplatnik zmeni zpusob
uplatnovani vydaju nebo prejde do obdobi s dani rovnou pausalni dani. -/
structure Transition where
  /-- Pohledavky, ktere by pri uhrade byly zdanitelnym prijmem. -/
  receivables : Int := 0
  /-- Dluhy, ktere by pri uhrade byly danovym vydajem, bez prijatych a zaplacenych zaloh. -/
  debts : Int := 0
  /-- Cena nespotrebovanych zasob. -/
  stock : Int := 0
  deriving Repr

/-- Prijmy ze samostatne cinnosti § 7, rozdelene podle pism. § 7 odst. 7. -/
structure SelfEmployed where
  /-- pism. a): zemedelska vyroba a remeslna zivnost (80 %). -/
  craft : Rat := 0
  /-- pism. b): ostatni zivnost (60 %). -/
  trade : Rat := 0
  /-- pism. c): najem majetku v obchodnim majetku (30 %). -/
  bizRent : Rat := 0
  /-- pism. d): jine prijmy ze samostatne cinnosti, napr. autorske (40 %). -/
  other : Rat := 0
  mode : ExpenseMode := .flat
  /-- Skutecne vydaje, pokud `mode = .actual`. -/
  actualExpenses : Int := 0
  /-- § 13: vlastni pausalni vydaje pred rozdelenim a pridelena zmena vydaju. -/
  originalFlatExpenses : Option Rat := none
  sharedExpenses : Rat := 0
  /-- § 23 odst. 8: stavy pro upravu zakladu pred zmenou zpusobu uplatnovani vydaju. -/
  transition : Option Transition := none
  /-- § 35be odst. 2: v tomto roce poplatnik poprve zaevidoval trzbu, kterou ma povinnost evidovat. -/
  -- MODEL: [sales-registration.first] prvni evidenci potvrzuje vstup. Trzby evidovane podle zakona c. 112/2016 Sb. se nepocitaji.
  firstRegisteredSale : Bool := false
  deriving Repr

/-- Jedna zapujcka, splaceny cenny papir nebo zdanitelne zahranicni plneni podle § 8 odst. 2, 5 a 6. -/
structure CapitalPayment where
  received : Int
  deduction : Int := 0
  deriving Repr

/-- § 8 odst. 1 az 6: prijmy v obecnem zakladu ceskeho rezidenta. -/
structure Capital where
  /-- § 8 odst. 4 a 5: ostatni zdanitelne vynosy bez vydaju. -/
  other : Int := 0
  /-- § 8 odst. 1 pism. g): uroky z uctu urceneho bankou k podnikani. -/
  businessInterest : Int := 0
  /-- § 8 odst. 5: prijaty urok z uveru nebo zapujcky a skutecne zaplaceny financujici urok. -/
  loans : List CapitalPayment := []
  /-- § 8 odst. 2: splaceni dluhopisu nebo vkladniho listu a jeho nabyvaci cena. -/
  redemptions : List CapitalPayment := []
  /-- § 8 odst. 4 a 6: zahranicni penzijni a pojistna plneni, vcetne odpovidajiciho snizeni. -/
  benefits : List CapitalPayment := []
  deriving Repr

/-- § 8 odst. 2: prijmem ze splaceni kazdeho cenneho papiru je jen kladny rozdil. -/
def Capital.redemptionIncome (c : Capital) : Int :=
  (c.redemptions.map fun r => pos (r.received - r.deduction)).sum

/-- § 38b a § 7a odst. 1 pism. b) bod 4: zdanitelne prijmy § 8 pred vydaji, vcetne uroku z uctu. -/
def Capital.income (c : Capital) : Int :=
  c.other + c.businessInterest + (c.loans.map (·.received)).sum + c.redemptionIncome + (c.benefits.map (·.received)).sum

/-- Prijmy z najmu § 9. -/
structure Rent where
  income : Int := 0
  mode : ExpenseMode := .flat
  actualExpenses : Int := 0
  /-- Volitelne predane vydaje procentem, stejne jako u samostatne cinnosti. -/
  originalFlatExpenses : Option Rat := none
  deriving Repr

/-- § 4 odst. 1 pism. t a zj: hodnotovy test pred posouzenim doby drzby. -/
-- MODEL: [securities.redemption] jen uplatne prevody. Prijem z podilu na podilove listy pri zruseni podiloveho fondu ma
-- v pism. t) vlastni limit 100 000 Kc, model ho nepocita a do techto poli nepatri.
structure Transfers where
  /-- Prijmy, ktere zbydou k posouzeni po casovem testu. -/
  proceeds : Rat := 0
  cost : Rat := 0
  /-- Uhrn pro hodnotovy test vcetne dlouhodobych prevodu. Pri vynechani se
  predpoklada, ze vsechny prevody reprezentuje pole proceeds. -/
  annualTotal : Option Rat := none
  /-- Zdanitelne prevody tehoz druhu bez naroku na hodnotove osvobozeni. -/
  excludedProceeds : Rat := 0
  excludedCost : Rat := 0
  /-- Z toho pripada na dlouhodobe prevody po pomernem kraceni podle § 4 odst. 3. -/
  heldTaxable : Rat := 0
  heldExpense : Rat := 0
  deriving Repr

/-- Oddelene castky po hodnotovem a casovem testu, pred uplatnenim rocniho stropu § 4 odst. 3. -/
structure HoldingGroup where
  ordinary : Transfers := {}
  heldProceeds : Rat := 0
  heldCost : Rat := 0
  deriving Repr

/-- § 10 odst. 1 pism. b) bod 1: zdanitelne prijmy z prodeje nemovitych veci po posouzeni osvobozeni
a vydaje podle § 10 odst. 5. Castky sklada modul RealEstate. -/
structure PropertyIncome where
  proceeds : Rat := 0
  cost : Rat := 0
  deriving Repr

/-- § 10 odst. 4: k vydajum prevysujicim prijem z prodeje nemovitych veci se neprihlizi. -/
def PropertyIncome.gain (x : PropertyIncome) : Rat := max (x.proceeds - x.cost) 0

/-- § 10 odst. 1 a 4: rocni uhrny zdanitelnych soukromych obchodu jednoho druhu. -/
-- MODEL: [derivatives.scope] Vstup potvrzuje samostatny druh, rok, posouzeni osvobozeni a vydaje
-- vztahujici se ke zdanitelnym prijmum. U vypisu toto rozdeleni provadi zvolena hypoteza v CzViews.
structure DerivativeIncome where
  proceeds : Rat := 0
  cost : Rat := 0
  deriving Repr

/-- § 10 odst. 4: ztratu z derivatu nelze odecist od zisku jineho druhu. -/
def DerivativeIncome.gain (d : DerivativeIncome) : Rat := max (d.proceeds - d.cost) 0

/-- Ostatni prijmy § 10 (vybrane druhy). -/
structure Other where
  securities : Transfers := {}
  crypto : Transfers := {}
  interests : Transfers := {}
  /-- § 10 odst. 1 pism. a): prilezitostne cinnosti a prilezitostny najem movitych veci. -/
  -- MODEL: [occasional.agriculture] bez zvlastniho vypoctu prijmu vcelare a vydaju zemedelske vyroby.
  occasional : Int := 0
  occasionalCost : Int := 0
  gifts : List ReceivedGift := []
  property : PropertyIncome := {}
  derivatives : List DerivativeIncome := []
  deriving Repr

/-- Nezdanitelne casti zakladu dane § 15. -/
structure Deductions where
  /-- § 15 odst. 1: hodnota bezuplatnych plneni (daru). -/
  gifts : Int := 0
  /-- § 15 odst. 3: uznatelne uroky z novych uveru cele domacnosti. -/
  mortgageInterest : Int := 0
  /-- § 15 odst. 4: pocet mesicu placeni uroku (limit se krati na dvanactiny). -/
  mortgageMonths : Nat := 12
  /-- Cl. IV body 3 a 4 zakona c. 386/2020 Sb.: vcetne prislusneho refinancovani. -/
  legacyInterest : Int := 0
  legacyMonths : Nat := 12
  /-- § 15 odst. 4 ve zneni do konce roku 2020: pocet mesicu, ve kterych domacnost platila uroky
  z kterehokoli uveru. Krati spolecny strop pri soubehu obou rezimu. -/
  householdMonths : Option Nat := none
  /-- § 15 odst. 4 a 5: podil poplatnika po uplatneni limitu cele domacnosti. -/
  allocatedInterest : Option Int := none
  /-- § 15 odst. 6 a 7: dolozene zpusobile prispevky vcetne pojisteni dlouhodobe pece. -/
  -- MODEL: [retirement.certificate] uzivatel zada zpusobilou cast z potvrzeni. Navraceni podpory podle § 15b je mimo model.
  retirement : Int := 0
  /-- § 15 odst. 5 a 6 do konce roku 2023: uznatelne castky z potvrzeni pred uplatnenim stropu. -/
  pensionSaving : Int := 0
  lifeInsurance : Int := 0
  deriving Repr

inductive Invalidity where
  | none
  | firstOrSecond
  | third
  deriving Repr, DecidableEq

/-- Kladne poradi v domacnosti podle § 35c odst. 1. -/
abbrev ChildOrder := { n : Nat // 0 < n }

/-- Poradi lze zapsat cislem, stejne jako ho Lean vypisuje. -/
instance (n : Nat) : OfNat ChildOrder (n + 1) := ⟨⟨n + 1, n.succ_pos⟩⟩

/-- Mesice naroku, leden ma index nula. Bez vyctu jde o cely rok. -/
abbrev ClaimMonths := Option (List (Fin 12))

/-- § 35ba odst. 3 a § 35c odst. 10: za kazdy mesic naroku prislusi jedna dvanactina. -/
def prorate (amount : Int) (months : ClaimMonths) : Int :=
  match months with
  | none => amount
  | some ms => amount / 12 * (ms.eraseDups.length : Int)

/-- Dite, na ktere poplatnik uplatnuje danove zvyhodneni. -/
structure Child where
  /-- Poradi ditete mezi vyzivovanymi detmi ve spolecne domacnosti (1 = prvni).
  Rozhoduje o castce (§ 35c odst. 1: deti v domacnosti se posuzuji dohromady), i kdyz
  si rodice deti rozdeli. -/
  order : ChildOrder
  /-- Diteti je priznan narok na prukaz ZTP/P (§ 35c odst. 7: dvojnasobek). -/
  ztpp : Bool := false
  months : ClaimMonths := none
  deriving Repr

/-- Deti v poradi 1, 2, 3, … podle seznamu priznaku ZTP/P (vsechny uplatnuje jeden poplatnik). -/
def kidsFrom (i : Nat) : List Bool → List Child
  | [] => []
  | k :: ks => { order := ⟨i + 1, by omega⟩, ztpp := k } :: kidsFrom (i + 1) ks

def kids (ks : List Bool) : List Child := kidsFrom 0 ks

/-- § 35bd, do konce roku 2023 § 35bb: vydaje poplatnika za umisteni jednoho ditete a udaje pro jeho nejvyssi slevu. -/
-- MODEL: [preschool.eligibility] ze jde o uznane zarizeni a vyzivovane dite a ze za domacnost uplatnuje slevu jediny
-- poplatnik, potvrzuje vstup.
structure PreschoolPlacement where
  expenses : Int
  /-- § 35bd odst. 2 veta prvni: pocet spolecne hospodaricich domacnosti, ve kterych dite zije. -/
  households : Nat := 1
  /-- § 35bd odst. 2 veta druha: nejvyssi sleva poplatnika podle pisemne dohody. -/
  agreedMaximum : Option Nat := none
  deriving Repr

/-- Udaje pro slevy a zvyhodneni podle § 35ba az 35c. -/
-- MODEL: [personal.entitlement] vztah, bydliste a splneni podminek v zadanych mesicich potvrzuje vstup.
structure Personal where
  /-- § 35ba odst. 1 pism. b): spolecna domacnost s manzelem, od roku 2024 i s ditetem do 3 let. -/
  claimSpouse : Bool := false
  /-- Vlastni prijem manzela za rok (§ 35bb odst. 2 pism. b, odst. 4). -/
  spouseIncome : Int := 0
  spouseZtpp : Bool := false
  spouseMonths : ClaimMonths := none
  /-- § 35bc odst. 2 od roku 2027, § 35ba odst. 1 pism. f) do konce roku 2023: mesice, na jejichz pocatku trvalo studium. -/
  studentMonths : ClaimMonths := some []
  preschool : List PreschoolPlacement := []
  invalidity : Invalidity := .none
  invalidityMonths : ClaimMonths := none
  ztpp : Bool := false
  ztppMonths : ClaimMonths := none
  /-- Deti, na ktere poplatnik uplatnuje zvyhodneni. -/
  children : List Child := []
  deriving Repr

/-- Rocni vstupy jednoho ceskeho danoveho rezidenta.
-- MODEL: [annual.residence] tuzemske prijmy a zahranicni kapitalove prijmy v obecnem zakladu, mimo ucast
spolecniku v. o. s. a komplementaru k. s. Castky jsou v Kc. -/
structure Taxpayer where
  /-- § 6: prijmy ze zavisle cinnosti zahrnovane do zakladu dane. -/
  employment : Int := 0
  /-- § 6 odst. 12 do konce roku 2020: povinne pojistne zamestnavatele podle potvrzeni. Pote nula. -/
  employerPremium : Int := 0
  /-- § 38b: z techto prijmu byla skutecne vybrana dan nebo zaloha srazkou. -/
  withheld : Bool := false
  selfEmployed : SelfEmployed := {}
  capital : Capital := {}
  rent : Rent := {}
  other : Other := {}
  deductions : Deductions := {}
  priorLosses : List PriorLoss := []
  personal : Personal := {}
  deriving Repr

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

/-! ## Nezdanitelne casti zakladu dane § 15 -/

/-- § 15 odst. 1: dary jen nad 2 % zakladu dane nebo od 1 000 Kc, nejvyse 15 %, v letech 2020 az 2026
nejvyse 30 % (zakon c. 39/2021 Sb. a § 1 zakona c. 128/2022 Sb.). -/
-- MODEL: [gift.eligibility] prijemce, ucel, oceneni a podil na daru jiz byly overeny.
-- MODEL: [gift.precision] procentni strop ponechavame presny az do zaokrouhleni snizeneho zakladu (§ 16 odst. 2),
-- radek 46 priznani prebira cele Kc zadane poplatnikem (doc/otazky.md, otazka 9).
def giftDeduction (base : Rat) (gifts : Int) (p : Params := p2026) : Rat :=
  if base * giftMinPct < (gifts : Rat) * 100 ∨ giftMinAmount ≤ gifts then
    min gifts (percent p.giftMaxPct base)
  else 0

/-- § 15 odst. 4: limit uroku 150 000 Kc, pri placeni jen po cast roku 1/12 za kazdy mesic. -/
def mortgageCap (months : Nat) (annual : Int := mortgageInterestCap) : Int := annual * (min months 12 : Nat) / 12

/-- § 15 odst. 4 a cl. IV zakona c. 386/2020 Sb.: mesicni limity se urci pro kazdy rezim zvlast,
soucet obou rezimu omezuje strop dosavadniho rezimu. -/
-- MODEL: [mortgage-mixed.limit] soubeh obou rezimu prechodne ustanoveni vyslovne neresi. Podle metodiky Financni spravy
-- se nove uvery uplatni do 150 000 Kc a soucet vsech uveru do 300 000 Kc.
-- MODEL: [mortgage-mixed.months] spolecny strop kratime podle poctu mesicu, ve kterych domacnost platila jakekoli uroky.
-- Bez tohoto udaje predpokladame uplny prekryv obou obdobi, tedy delsi z nich.
-- MODEL: [mortgage.eligibility] vstup jiz splnuje podminky bydleni, vlastnictvi a pripadneho pomerneho uziti podle § 15 odst. 3 az 5.
def Deductions.interest (d : Deductions) : Int :=
  let recent := min (pos d.mortgageInterest) (mortgageCap d.mortgageMonths)
  let legacy := min (pos d.legacyInterest) (mortgageCap d.legacyMonths legacyMortgageCap)
  let months := d.householdMonths.getD (max d.mortgageMonths d.legacyMonths)
  let household := min (recent + legacy) (mortgageCap months legacyMortgageCap)
  min household (pos (d.allocatedInterest.getD household))

/-- § 15 odst. 5 a 6: do konce roku 2023 dva samostatne stropy, od roku 2024 spolecny. -/
def Deductions.savings (d : Deductions) (p : Params) : Int :=
  if p.period.year ≤ 2023 then
    min (pos d.pensionSaving) individualSavingsCap + min (pos d.lifeInsurance) individualSavingsCap
  else min (pos d.retirement) retirementCap

/-- Uhrn nezdanitelnych casti, nejvyse do vyse zakladu dane.
-- MODEL: [mortgage.allocation] vstup je uhrn uznatelnych uroku domacnosti. Jediny uplatnujici
pouzije cely odpocet; pri rozdeleni uzivatel zada svuj podil po omezeni. -/
def deductions (t : Taxpayer) (p : Params := p2026) : Rat :=
  let b := taxBase t p
  min (baseAfterLoss t p) (giftDeduction b (pos t.deductions.gifts) p +
    t.deductions.interest +
    t.deductions.savings p)

/-- § 16 odst. 2: zaklad snizeny o nezdanitelne casti, zaokrouhleny na sta Kc dolu. -/
def reducedBase (t : Taxpayer) (p : Params := p2026) : Int := roundDown100 (baseAfterLoss t p - deductions t p).floor

/-! ## Dan § 16 -/

/-- § 16 odst. 1: dan v halerich pred zaokrouhlenim, pro radek 57 priznani. -/
def tax16Halere (p : Params) (b : Int) : Int :=
  if p.superGross then rateBasic * b else rateBasic * min b (rateThreshold p) + rateHigh * pos (b - rateThreshold p)

attribute [law_rule] tax16Halere

/-- § 16: vysledek zaokrouhlen na cele Kc nahoru (§ 146 odst. 1 danoveho radu). -/
def tax16 (p : Params) (b : Int) : Int :=
  DanovyRad.Rounding.roundUpFromHalere (tax16Halere p b)

/-- § 16a odst. 2 a 3 do konce roku 2020: hrube prijmy § 6 a vysledek § 7, pred nezdanitelnymi castmi a slevami. -/
-- MODEL: [ordinary.solidarity] letosni ztratu ze samostatne cinnosti uplatnime i pro solidarni zvyseni.
-- MODEL: [ordinary.solidarity-loss] uplatnenou ztratu z minulych let odecteme podle rozsudku NSS 9 Afs 386/2018, nejvyse
-- vsak do vysledku § 7. Od prijmu § 6 ji odecist nelze (§ 5 odst. 3). Pokyny k priznani ji pomijeji (doc/otazky.md, otazka 34).
def solidarity (p : Params) (t : Taxpayer) : Rat :=
  if p.superGross then
    let earlier := min ((lossUses p t).map (·.used)).sum (max (partial7 t) 0)
    percent solidarityRate (max ((t.employment : Rat) + partial7 t - earlier - rateThreshold p) 0)
  else 0

/-- § 16 a § 16a ve zneni pro rok 2020: nejprve pricteme zvyseni, pote zaokrouhlime na cele Kc nahoru.
Bezna dan ze zakladu v celych stokorunach je v roce 2020 celociselna. -/
def incomeTax (p : Params) (t : Taxpayer) : Int :=
  tax16 p (reducedBase t p) + (solidarity p t).ceil

/-- § 16a odst. 1: samostatna sazba pro volbu podle § 8 odst. 8. -/
def separateRate : Int := 15

/-- § 16a odst. 2: samostatny zaklad zaokrouhleny na cela sta dolu. -/
def separateTax (income : Int) : Int := roundDown100 (pos income) * separateRate / 100

/-- § 16ab odst. 1 az 3: sleva na dani patri k § 16, nevycerpany bonus snizuje dan podle § 16a. -/
def offsetSeparate (general bonus separate : Int) : Int × Int :=
  (general + pos (separate - bonus), pos (bonus - separate))

attribute [law_rule] separateRate separateTax offsetSeparate

/-! ## Slevy § 35ba a zvyhodneni § 35c -/

/-- § 35ba odst. 1 pism. b), od roku 2024 § 35bb odst. 1 a 2: narok a vyse slevy na manzela. -/
def spouseCredit (x : Personal) : Int :=
  if x.claimSpouse ∧ x.spouseIncome ≤ spouseIncomeLimit then
    prorate (if x.spouseZtpp then 2 * creditSpouse else creditSpouse) x.spouseMonths
  else 0

/-- § 35ba odst. 1 pism. f) a odst. 3, od roku 2027 i § 35bc: sleva na studenta za mesice studia. -/
def studentCredit (p : Params) (x : Personal) : Int :=
  if p.period.studyAndPreschool then prorate creditStudent x.studentMonths else 0

/-- § 35bd odst. 1 a 2: nejvyssi sleva poplatnika na jedno dite. Zije-li dite ve vice domacnostech, vydeli se minimalni
mzda jejich poctem a zaokrouhli na cele Kc dolu, nebo plati pisemna dohoda. Do konce roku 2023 podle § 35bb odst. 4 vzdy
cela minimalni mzda. -/
-- MODEL: [preschool.agreement] ze dohodnute castky vsech poplatniku daji dohromady minimalni mzdu, potvrzuje vstup.
def preschoolMaximum (p : Params) (x : PreschoolPlacement) : Int :=
  if p.period.from2027 then
    match x.agreedMaximum with
    | some amount => min amount p.minimumWage
    | none => p.minimumWage / x.households
  else p.minimumWage

/-- § 35ba odst. 1 pism. g), § 35bd od roku 2027 a § 35bb do konce roku 2023: sleva se omezi za kazde dite zvlast. -/
def preschoolCredit (p : Params) (x : Personal) : Int :=
  if p.period.studyAndPreschool then (x.preschool.map fun c => min (pos c.expenses) (preschoolMaximum p c)).sum else 0

/-- § 35ba odst. 1 pism. c) a d) a odst. 3: sleva na invaliditu za mesice, na jejichz pocatku byl duchod priznan.
-- MODEL: [personal.invalidity] za jeden rok pocitame jediny stupen. Pri zmene mezi druhym a tretim stupnem behem roku by
-- kazda cast roku mela vlastni castku. -/
def invalidityCredit (x : Personal) : Int :=
  match x.invalidity with
  | .none => 0
  | .firstOrSecond => prorate creditInvalidity12 x.invalidityMonths
  | .third => prorate creditInvalidity3 x.invalidityMonths

/-- § 35ba odst. 1 pism. e) a odst. 3: sleva na drzitele prukazu ZTP/P. -/
def ztppCredit (x : Personal) : Int := if x.ztpp then prorate creditZtpp x.ztppMonths else 0

/-- § 35ba odst. 1 pism. a) az g): slevy podle osobnich pomeru. Na prijmech poplatnika nezavisi. -/
def personalCredits (x : Personal) (p : Params := p2026) : Int :=
  taxpayerCredit p + spouseCredit x + invalidityCredit x + ztppCredit x + studentCredit p x + preschoolCredit p x

/-- § 35ba odst. 1 pism. h) a § 35be od roku 2027: o co 15 % dilciho zakladu § 7 presahuje zakladni slevu na poplatnika,
nejvyse 5 000 Kc. -/
-- MODEL: [sales-registration.rounding] zaokrouhleni slevy zakon neurcuje. Cele Kc dolu daji stejnou dan jako presna sleva
-- a dan zaokrouhlena az nakonec nahoru podle § 146 danoveho radu, viz `sales_registration_rounding`.
def salesRegistrationCredit (p : Params) (t : Taxpayer) : Int :=
  if p.period.from2027 && t.selfEmployed.firstRegisteredSale then
    min creditSalesRegistration (pos (percent salesRegistrationPct (partial7 t) - taxpayerCredit p).floor)
  else 0

/-- § 35ba odst. 1: soucet slev na dani. -/
def credits35ba (p : Params) (t : Taxpayer) : Int := personalCredits t.personal p + salesRegistrationCredit p t

/-- § 35c odst. 1 a 7: castka zvyhodneni na dite podle poradi v domacnosti (1 = prvni). -/
def childAmount (c : Child) (earlier : Bool := false) : Int :=
  let a := if c.order.val = 1 then childFirst else
    if c.order.val = 2 then (if earlier then earlierSecond else childSecond)
    else (if earlier then earlierThird else childThird)
  if c.ztpp then 2 * a else a

/-- § 35c odst. 1 a 7: soucet naroku podle poradi a ZTP/P. -/
def childrenBenefit (children : List Child) (earlier : Bool := false) : Int :=
  (children.map fun c => prorate (childAmount c earlier) c.months).sum

/-- § 35c odst. 1: celkove zvyhodneni poplatnika. -/
def childBenefit (x : Personal) (earlier : Bool := false) : Int := childrenBenefit x.children earlier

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

/-- § 38b: mala dan se nepredepise, s vyjimkou dane nebo zalohy vybrane srazkou. -/
def assessedTax (withheld : Bool) (income : Rat) (tax : Int) (p : Params := p2026) : Int :=
  let limit := if p.period.year < 2023 then earlierIncomeLimit else unassessedIncomeLimit
  if withheld then tax else if tax ≤ unassessedTaxLimit ∨ income ≤ limit then 0 else tax

/-! ## Vysledek -/

/-- Mezivysledky a vysledek, v poradi radku priznani. -/
structure Result where
  partial6 : Int
  partial7 : Rat
  partial8 : Int
  partial9 : Rat
  partial10 : Rat
  unusedLoss : Rat
  taxBase : Rat
  deductions : Rat
  reducedBase : Int
  tax16 : Int
  credits35ba : Int
  /-- Cast slev § 35ba, ktera skutecne snizila dan. Dan pred slevami uz snizil zapocet zahranicni dane. -/
  creditsApplied : Int
  /-- Dan po slevach § 35ba (nejvyse do nuly). -/
  taxAfterCredits : Int
  childBenefit : Int
  /-- Sleva na dani podle § 35c odst. 2. -/
  childCredit : Int
  /-- Danovy bonus podle § 35c odst. 3 a 4 (rocni narok). -/
  annualBonus : Int
  /-- Dan poplatnika (§ 16ab odst. 1, bez § 16a). -/
  taxComputed : Int
  /-- § 38b: predepsana rocni dan pred zohlednenim plateb. -/
  taxDue : Int
  /-- Konstrukce modelu: rocni predepsana dan minus rocni narok na bonus.
  -- MODEL: [ordinary.net] bez zapoctu zaloh, vyplacenych mesicnich bonusu a jejich zuctovani (§ 35c odst. 12, § 35d). -/
  annualNet : Int
  deriving Repr, DecidableEq

/-- Prijmy rozhodne pro narok na danovy bonus (§ 35c odst. 4).
-- MODEL: [children.income] "prijem podle § 6 nebo 7" chapeme jako soucet prijmu z obou paragrafu.
Vstup je po vylouceni osvobozenych, vyjmutych a konecne srazkove zdanenych prijmu. -/
def bonusIncome (t : Taxpayer) : Rat := (pos t.employment : Rat) + max t.selfEmployed.income 0

/-- § 35c odst. 3: rocni omezeni se naposledy pouzilo za rok 2020. -/
def cappedBonus (p : Params) (raw : Int) : Int :=
  if p.superGross then min raw annualBonusMaximum else raw

attribute [law_rule] solidarity incomeTax cappedBonus

/-- § 38b: predepsana dan. Mez prijmu se posuzuje vcetne prijmu v samostatnem zakladu. -/
def dueTax (p : Params) (t : Taxpayer) (separateIncome : Option Int) (tax : Int) : Int :=
  let income := match separateIncome with | none => taxableIncome t p | some amount => taxableIncome t p + amount
  assessedTax t.withheld income tax p

/-- § 16ab, § 35ba, § 35c a § 38b: rocni vypocet a predepsana dan. -/
def compute (p : Params) (t : Taxpayer) (separateIncome : Option Int := none) : Result :=
  -- MODEL: [ordinary.separate] samostatny zaklad tvori uhrn zvolenych zpusobilych zahranicnich dividend. Zapocet zahranicni dane pocita `computeCredited` jen ze zadanych polozek. Srazku z DPP pro § 36 odst. 6 predava modul Agreements.
  -- MODEL: [ordinary.deductions] bez odpoctu na vyzkum ci vzdelavani (§ 34 odst. 4) a bez slev § 35, 35a a 35b.
  let rb := reducedBase t p
  let d16 := incomeTax p t
  let c := credits35ba p t
  -- MODEL: [ordinary.credits] slevy § 35ba snizuji dan nejvyse na nulu (§ 35c odst. 2 a 3, pokyny k radku 71)
  let applied := min c d16
  let after := pos (d16 - c)
  let cb := childBenefit t.personal p.superGross
  let cc := min cb after
  let raw := cb - cc
  let bonus := if bonusIncomeThreshold p ≤ bonusIncome t ∧ bonusMin ≤ raw then cappedBonus p raw else 0
  let (calculated, bonus) := match separateIncome with
    | none => (after - cc, bonus)
    | some amount => offsetSeparate (after - cc) bonus (separateTax amount)
  let due := dueTax p t separateIncome calculated
  { partial6 := partial6 t, partial7 := partial7 t, partial8 := partial8 t, partial9 := partial9 t,
    partial10 := partial10 t p, unusedLoss := unusedLoss t p, taxBase := taxBase t p, deductions := deductions t p,
    reducedBase := rb, tax16 := d16, credits35ba := c, creditsApplied := applied, taxAfterCredits := after,
    childBenefit := cb, childCredit := cc, annualBonus := bonus, taxComputed := calculated, taxDue := due,
    annualNet := due - bonus }

/-- § 38a odst. 1 a § 35c odst. 12: skutecne platby k vyporadani v priznani. -/
structure TaxPayments where
  withheld : Int := 0
  refunded : Int := 0
  other : Int := 0
  bonuses : Int := 0
  deriving Repr

/-- § 38a odst. 1, § 35c odst. 12 a § 38ch odst. 5: radek 91 po zohledneni vracenych preplatku. -/
def TaxPayments.balance (a : TaxPayments) (annualNet : Int) : Int :=
  annualNet + a.bonuses - (a.withheld - a.refunded) - a.other

/-- Cl. IV body 3 a 4 zakona c. 386/2020 Sb., § 15 odst. 3 a 4 pred zmenou. -/
def legacyHousing (year : Int) : Bool := year < 2021

attribute [law_rule] legacyHousing TaxPayments.balance prorate baseAfterLoss lossUses

/-- Skutecne prijate a zaplacene penize za rok, pred modelovanou DPFO. -/
structure CashFlow where
  receipts : Int
  payments : Int
  deriving Repr

/-- Konstrukce modelu: penezni tok po rocni DPFO. Prijem podle § 3 odst. 2 zahrnuje i nepenezni plneni.
-- MODEL: [ordinary-flow.year] penezni vstupy jsou samostatne, dan a bonus se priradi roku naroku.
Pojistne zde nepocitame, odecita ho `cashAfterPremiums`. -/
def CashFlow.afterTax (flow : CashFlow) (r : Result) : Int :=
  flow.receipts - flow.payments - r.annualNet

def cash (p : Params) (t : Taxpayer) (flow : CashFlow) : Int := flow.afterTax (compute p t)

/-- Konstrukce modelu: penezni tok po rocni DPFO a po rocnich pojistnych OSVC, ktera pocitaji
navazujici modely.
-- MODEL: [premium-flow.year] pojistne priradime roku, za ktery se plati. Zalohy, doplatek a preplatek nepocitame
a `flow.payments` je nesmi obsahovat. -/
def cashAfterPremiums (p : Params) (t : Taxpayer) (flow : CashFlow) (premiums : List Int) : Int :=
  cash p t flow - premiums.sum

-- `Result.annualNet`, `CashFlow.afterTax` a `cashAfterPremiums` jsou konstrukce modelu bez opory
-- v predpisu, proto bez `law_rule`.
attribute [law_rule]
  Child Deductions.allocatedInterest Deductions.householdMonths Deductions.interest
  Deductions.retirement
  DerivativeIncome DerivativeIncome.gain DerivativeIncome.afterExemption Transfers.withTaxable Other Other.occasional Personal Personal.children Personal.invalidity Personal.spouseIncome
  Rent Rent.expenses Result.annualBonus SelfEmployed SelfEmployed.expenses
  SelfEmployed.flatExpenses SelfEmployed.other Transfers.cost Transfers.excludedProceeds
  Transfers.gain assessedTax dueTax bonusIncome childAmount childBenefit compute credits35ba personalCredits exemptUpTo
  giftDeduction mortgageCap otherTaxableIncome partial10 reducedBase spouseCredit tax16 taxBase unusedLoss

attribute [law_rule] Transition SelfEmployed.transitionAdjustment PropertyIncome PropertyIncome.gain
attribute [law_rule] invalidityCredit ztppCredit studentCredit preschoolMaximum preschoolCredit salesRegistrationCredit Deductions.savings

attribute [law_rule] Capital.redemptionIncome Capital.income partial6 partial7 partial8 partial9 deductions Deductions.gifts taxableIncome Result.taxComputed
  Result.taxDue Transfers.withinLimit SelfEmployed.income childrenBenefit

end CzLaw.Zdp.Dpfo
