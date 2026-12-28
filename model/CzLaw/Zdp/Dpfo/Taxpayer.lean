import CzLaw.Zdp.Dpfo.Gifts
import CzLaw.Zdp.Dpfo.Losses

/-!
# CzLaw.Zdp.Dpfo.Taxpayer — rocni vstupy jednoho poplatnika
-/

namespace CzLaw.Zdp.Dpfo

/-! ## Prijmy a vydaje -/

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

/-- § 10 odst. 1 a 4: rocni uhrny zdanitelnych soukromych obchodu jednoho druhu. -/
-- MODEL: [derivatives.scope] Vstup potvrzuje samostatny druh, rok, posouzeni osvobozeni a vydaje
-- vztahujici se ke zdanitelnym prijmum. U vypisu toto rozdeleni provadi zvolena hypoteza v CzViews.
structure DerivativeIncome where
  proceeds : Rat := 0
  cost : Rat := 0
  deriving Repr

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

attribute [law_rule] Transition SelfEmployed SelfEmployed.other Rent Transfers.cost Transfers.excludedProceeds
attribute [law_rule] PropertyIncome DerivativeIncome Other Other.occasional

/-! ## Nezdanitelne casti, slevy a zvyhodneni -/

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

attribute [law_rule] Deductions.gifts Deductions.householdMonths Deductions.allocatedInterest Deductions.retirement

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

attribute [law_rule] Child Personal Personal.spouseIncome Personal.invalidity Personal.children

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

end CzLaw.Zdp.Dpfo
