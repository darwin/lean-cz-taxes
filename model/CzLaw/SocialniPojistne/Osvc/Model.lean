import CzLaw.Zdp.Dpfo.TaxBase
import CzLaw.Zdp.PausalniRezim.Band

/-!
# CzLaw.SocialniPojistne.Osvc — duchodove pojistne OSVC (zakon c. 589/1992 Sb.)

Rocni pojistne na duchodove pojisteni a prispevek na statni politiku zamestnanosti osoby
samostatne vydelecne cinne. Ucast na pojisteni urcuje § 10 zakona c. 155/1995 Sb.: hlavni cinnost
ji zaklada vzdy, vedlejsi az od rozhodne castky. Vymerovacim zakladem je do konce roku 2023 50 %, pote 55 % dilciho zakladu § 7
z modelu DPFO, nejmene minimalni a nejvyse maximalni vymerovaci zaklad. Podle § 5d se zaklad
zaokrouhluje na cele koruny nahoru pred vypoctem pojistneho.

Zakon c. 90/2026 Sb. snizil od 1. 7. 2026 nejnizsi mesicni vymerovaci zaklad pri hlavni cinnosti
ze 40 % na 35 % prumerne mzdy. Pro rocni pojistne za rok 2026 plati podle jeho prechodneho
ustanoveni nizsi zaklad ve vsech mesicich. Zalohy za mesice pred 1. 7. 2026 se ale stanovi podle
dosavadniho zneni, proto se minimalni zalohy a rocni pojistne lisi. Rozdil vyrovnava vratka na zadost
a vyporadani po skonceni roku.

OSVC, jejiz dan z prijmu je rovna pausalni dani, plati pojistne z mesicniho vymerovaciho zakladu
pasma pausalniho rezimu (§ 5b odst. 3 a § 14 odst. 3). U poplatniku v pausalnim rezimu plati nizsi
nejnizsi zaklad podle prechodnych ustanoveni uz od 1. 1. 2026, a to pro zalohy i rocni pojistne.
-/

namespace CzLaw.SocialniPojistne.Osvc

open CzLaw.Zdp.Dpfo (Params WageYear Taxpayer partial7)
open CzLaw.Zdp.PausalniRezim (Band)

/-! ## Castky ze zakona -/

/-- § 7 odst. 1 pism. e) bod 1: 29,2 % z vymerovaciho zakladu, z toho 28 % na duchodove pojisteni
a 1,2 % na statni politiku zamestnanosti. -/
def ratePct : Rat := 29.2

/-- § 5b odst. 1: vymerovaci zaklad cini od roku 2024 nejmene 55 % danoveho zakladu. -/
def baseSharePct : WageYear → Nat
  | .y2020 | .y2021 | .y2022 | .y2023 => 50
  | _ => 55

/-- § 14 odst. 5 a cl. II bod 5 zakona c. 90/2026 Sb.: minimum pro rocni pojistne
pri hlavni cinnosti. Zalohy v prvni polovine roku 2026 resi advanceMinimumBase. -/
def mainMinimumPct : WageYear → Nat
  | .y2020 | .y2021 | .y2022 | .y2023 => 25
  | .y2024 => 30
  | .y2025 | .y2026 | .y2027 => 35

/-- § 14 odst. 5 veta druha: nejnizsi mesicni zaklad pri zahajeni hlavni cinnosti. -/
def starterMinimumPct : Nat := 25

structure StartHistory where
  startYear : Nat
  previousYear : Option Nat := none
  deriving Repr

/-- § 14 odst. 5: rok zahajeni a dva nasledujici roky po dvaceti letech bez SVC. -/
def StartHistory.reducedMinimum (h : StartHistory) (p : Params) : Bool :=
  p.period.year ≥ 2024 && h.startYear ≤ p.year && p.year ≤ h.startYear + 2 && h.previousYear.all (fun y => y + 20 < h.startYear)

/-- § 14 odst. 9: zprosteni zaloh v roce zahajeni a nasledujicim roce po petilete prestavce. -/
def StartHistory.advanceExempt (h : StartHistory) (p : Params) (flat : Bool) : Bool :=
  p.period.year ≥ 2025 && !flat && 2025 ≤ h.startYear && h.startYear ≤ p.year && p.year ≤ h.startYear + 1 &&
    h.previousYear.all (fun y => y + 5 < h.startYear)

/-- § 14 odst. 5 veta treti: pri vedlejsi cinnosti do konce roku 2023 10 %, pote 11 % prumerne mzdy. -/
def secondaryMinimumPct : WageYear → Nat
  | .y2020 | .y2021 | .y2022 | .y2023 => 10
  | _ => 11

/-- § 15a odst. 5: maximalni vymerovaci zaklad je 48nasobek prumerne mzdy. -/
def maximumMultiple : Nat := 48

/-- § 10 odst. 2 zakona c. 155/1995 Sb.: rozhodna castka je 2,4nasobek soucinu vseobecneho
vymerovaciho zakladu a prepocitaciho koeficientu. -/
def decisiveMultiple : Rat := 2.4

/-- § 10 odst. 3 zakona c. 155/1995 Sb.: rozhodna castka se snizuje po dvanactinach. -/
def decisiveParts : Nat := 12

/-! ## Druh cinnosti a ucast na pojisteni -/

/-- § 9 odst. 6 az 9 zakona c. 155/1995 Sb.: druh cinnosti v kalendarnim mesici. -/
-- MODEL: [pension.activity] zarazeni kazdeho mesice prebira model ze vstupu.
inductive Activity where
  | main
  | secondary
  deriving Repr, DecidableEq

/-- § 9 odst. 7 a § 10 odst. 2 a 3 zakona c. 155/1995 Sb. a § 5b odst. 1 a 2 zakona
c. 589/1992 Sb.: mesice vykonu, mesice po vylouceni pro vymerovaci zaklad a pro ucast. -/
structure ActivityMonths where
  worked : Nat
  forBase : Nat := worked
  forParticipation : Nat := forBase
  deriving Repr

def ActivityMonths.coversCounts (m : ActivityMonths) : Bool :=
  m.forBase ≤ m.worked && m.forParticipation ≤ m.worked

inductive ActivityYear where
  | single (activity : Activity) (months : ActivityMonths)
  | mixed (main secondary : ActivityMonths)
  deriving Repr

/-- § 10 odst. 2 zakona c. 155/1995 Sb.: rozhodna castka za cely rok vedlejsi cinnosti,
zaokrouhlena na cele Kc nahoru. Na rozdil od prumerne mzdy se soucin predem nezaokrouhluje. -/
-- MODEL: [estimate.decisive] rozhodnou castku vedlejsi cinnosti odhadneme z predpokladane prumerne mzdy. Kdyz se mzda
-- od vyhlasene nelisi, zustava nezaokrouhleny soucin.
def annualDecisiveAmount (p : Params) : Int :=
  let product : Rat := p.assessmentBase * p.conversionCoefficient
  let product := match p.assumed with
    | some a => if a.averageWage == product.ceil then product else a.averageWage
    | none => product
  (decisiveMultiple * product).ceil

/-- § 10 odst. 3 zakona c. 155/1995 Sb.: dvanactina rozhodne castky, zaokrouhlena na cele Kc
nahoru. -/
def decisiveTwelfth (p : Params) : Int := ((annualDecisiveAmount p : Rat) / decisiveParts).ceil

/-- § 10 odst. 3 zakona c. 155/1995 Sb.: rozhodna castka snizena o dvanactinu za kazdy kalendarni
mesic, ktery se do vedlejsi cinnosti nepocita. Dvanact zaokrouhlenych dvanactin muze celou castku
prevysit, bez jedineho zapocteneho mesice pak vyjde rozhodna castka zaporna. -/
-- MODEL: [secondary.months] pocet mesicu prebira model ze vstupu. Mesic se pocita, pokud v nem cinnost trvala aspon
-- po cast mesice a OSVC nemela po cely mesic narok na nemocenske, penezitou pomoc v materstvi nebo
-- dlouhodobe osetrovne z pojisteni OSVC. § 10 odst. 3 pocita k naroku na nemocenske take prvnich
-- 14 dnu docasne pracovni neschopnosti. Pocet se muze lisit od mesicu pro minimum podle § 5b odst. 2.
def decisiveAmount (p : Params) (months : Nat) : Int :=
  annualDecisiveAmount p - (decisiveParts - min months decisiveParts : Nat) * decisiveTwelfth p

/-- § 10 odst. 1 az 3 zakona c. 155/1995 Sb.: ucast na duchodovem pojisteni v kalendarnim roce.
Hlavni cinnost ji zaklada vzdy, vedlejsi jen kdyz danovy zaklad dosahne aspon rozhodne castky. -/
-- MODEL: [secondary.voluntary] mimo pausalni rezim (§ 10 odst. 7). Prihlasku k ucasti podle § 10 odst. 4 prebira
-- `Result.withChoices` ze vstupu, bez ni ucast pod rozhodnou castkou nevznika.
def participates (p : Params) (a : Activity) (months : Nat) (taxBase : Rat) : Bool :=
  match a with
  | .main => true
  | .secondary => decide ((decisiveAmount p months : Rat) ≤ taxBase)

/-! ## Vymerovaci zaklad -/

/-- § 14 odst. 5 a 13: nejnizsi mesicni vymerovaci zaklad, zaokrouhleny na cele Kc nahoru. -/
def monthlyMinimumBase (p : Params) (a : Activity) (reduced : Bool := false) : Int :=
  match a with
  | .main => (percent (if reduced then starterMinimumPct else mainMinimumPct p.wageYear) p.averageWage).ceil
  | .secondary => (percent (secondaryMinimumPct p.wageYear) p.averageWage).ceil

/-- § 5b odst. 2 pism. a) a b): minimalni vymerovaci zaklad je soucin nejnizsiho mesicniho
vymerovaciho zakladu a poctu mesicu cinnosti. Cl. II bod 5 zakona c. 90/2026 Sb.: za rok 2026 se
pri hlavni cinnosti pouzije ve vsech mesicich zaklad podle zneni od 1. 7. 2026. -/
def minimumBase (p : Params) (a : Activity) (months : Nat) (reduced : Bool := false) : Int :=
  (min months 12 : Nat) * monthlyMinimumBase p a reduced

/-- § 15a odst. 5: maximalni vymerovaci zaklad OSVC. -/
def maximumBase (p : Params) : Int := maximumMultiple * p.averageWage

/-- § 5b odst. 1: nejmene 50 % danoveho zakladu do konce roku 2023, pote 55 %. -/
def assessmentBase (p : Params) (taxBase : Rat) : Rat := percent (baseSharePct p.wageYear) taxBase

/-- § 5b odst. 1 a 2, § 5d a § 15a odst. 5: vymerovaci zaklad zaokrouhleny na cele koruny nahoru,
omezeny celokorunovym minimem a maximem. Bez ucasti na pojisteni je nulovy. -/
-- MODEL: [pension.base] bez udaje ve vstupu si OSVC neurci vyssi vymerovaci zaklad, nez zakon vyzaduje. Urceny zaklad
-- prebira `Result.withChoices`.
-- Spolecne maximum se zaklady ze zamestnani uplatni computeYear podle § 15a odst. 6.
def premiumBase (p : Params) (a : Activity) (months : Nat) (taxBase : Rat)
    (decisiveMonths : Nat := months) (reduced : Bool := false) : Rat :=
  if participates p a decisiveMonths taxBase then
    min (max ((assessmentBase p taxBase).ceil : Rat) (minimumBase p a months reduced)) (maximumBase p)
  else 0

/-! ## Pojistne -/

/-- § 4, § 7 odst. 1 pism. e) bod 1 a odst. 3: pojistne za kalendarni rok z daneho danoveho
zakladu, zaokrouhlene na cele Kc nahoru. -/
-- MODEL: [pension-before-discount.discount] bez slevy pro OSVC se starobnim duchodem (§ 14bb) a bez nemocenskeho pojisteni OSVC.
def premiumFor (p : Params) (a : Activity) (months : Nat) (taxBase : Rat)
    (decisiveMonths : Nat := months) (reduced : Bool := false) : Int :=
  (percent ratePct (premiumBase p a months taxBase decisiveMonths reduced)).ceil

/-- § 5b odst. 1 a § 6 odst. 2: pojistne za kalendarni rok. Danovym zakladem je dilci zaklad dane
z prijmu ze samostatne cinnosti. -/
-- MODEL: [pension.regime] OSVC, jejiz dan je rovna pausalni dani, pocita `flatPremium`.
-- MODEL: [pension.precision] dilci zaklad § 7 prebirame presny, priznani ho uvadi v celych Kc (otazka 9).
-- MODEL: [pension.year] pojistne se priradi roku, za ktery se plati. Zalohy a jejich vyporadani pocita zvlast
-- oddil Zalohy a vyporadani roku 2026.
def premium (p : Params) (a : Activity) (months : Nat) (t : Taxpayer)
    (decisiveMonths : Nat := months) (reduced : Bool := false) : Int :=
  premiumFor p a months (partial7 t) decisiveMonths reduced

/-! ## Zalohy a vyporadani roku 2026 -/

/-- § 14 odst. 5 veta prvni ve zneni ucinnem do 30. 6. 2026: nejnizsi mesicni vymerovaci zaklad pri
hlavni cinnosti cinil od roku 2026 40 % prumerne mzdy. -/
def mainMinimumPctBeforeAmendment : Nat := 40

/-- Cl. III zakona c. 90/2026 Sb.: zakon nabyva ucinnosti prvnim dnem kalendarniho mesice po svem
vyhlaseni. Podle manifestu je jeho zneni ucinne od 1. 7. 2026 (`sb-2026-90_2026-07-01`), prvnim
mesicem noveho zneni je tedy cervenec. Poradove cislo mesice neni castkou ze zakona, proto
deklarace nenese `law_rule` a kontrola hodnot se na ni nevztahuje. -/
def amendmentMonth : Nat := 7

/-- § 14 odst. 5 veta prvni ve zneni ucinnem do 30. 6. 2026 a odst. 13: nejnizsi mesicni
vymerovaci zaklad pri hlavni cinnosti podle dosavadniho zneni, zaokrouhleny na cele Kc nahoru. -/
def mainMinimumBaseBeforeAmendment (p : Params) : Int :=
  (percent mainMinimumPctBeforeAmendment p.averageWage).ceil

/-- § 14 odst. 5 a 13: nejnizsi mesicni vymerovaci zaklad pro zalohu za kalendarni mesic roku 2026,
zaokrouhleny na cele Kc nahoru. Cl. II bod 1 zakona c. 90/2026 Sb.: zalohy pri hlavni cinnosti za
mesice pred ucinnosti zakona se stanovi podle dosavadniho zneni. -/
def advanceMinimumBase (p : Params) (a : Activity) (month : Nat) : Int :=
  match a with
  | .main =>
    if p.is .tax2026 && month < amendmentMonth then mainMinimumBaseBeforeAmendment p
    else monthlyMinimumBase p .main
  | .secondary => monthlyMinimumBase p .secondary

/-- § 14 odst. 1: zaloha cini 29,2 % z mesicniho vymerovaciho zakladu. -/
-- MODEL: [pension-advance.rounding] zalohu zaokrouhlujeme na cele Kc nahoru stejne jako pojistne (§ 7 odst. 3). Minimalni
-- zalohy zverejnene CSSZ (5 720, 5 005 a 1 574 Kc) tomu odpovidaji.
def advanceFor (monthlyBase : Int) : Int := (percent ratePct monthlyBase).ceil

/-- § 13a odst. 1 a § 14 odst. 1 a 5: minimalni zaloha za kalendarni mesic roku 2026. -/
-- MODEL: [pension-advance.report] zalohu podle prehledu za predchozi rok pocita `scheduledAdvance`. Zda OSVC za dany
-- mesic zalohu plati, prebira model ze vstupu, u vedlejsi cinnosti tedy i ucast zalozenou prijmem
-- predchoziho roku (§ 13a odst. 1 pism. b).
def minimumAdvance (p : Params) (a : Activity) (month : Nat) : Int :=
  advanceFor (advanceMinimumBase p a month)

/-- Cl. II bod 2 zakona c. 90/2026 Sb.: za kalendarni mesic pred ucinnosti zakona vrati sprava na
zadost podanou do 31. 12. 2026 rozdil mezi zaplacenou zalohou z dosavadniho minima a zalohou podle
noveho zneni. -/
-- MODEL: [pension-refund.minimum] jen pro OSVC s hlavni cinnosti, ktera by i podle noveho zneni platila minimalni zalohu.
-- Zalohu podle § 14 odst. 2 mezi obema minimy model nepocita.
def refundOnRequest (p : Params) (month : Nat) : Int :=
  if p.is .tax2026 && month < amendmentMonth then minimumAdvance p .main month - advanceFor (monthlyMinimumBase p .main)
  else 0

/-- § 14 odst. 11 a 12: doplatek (kladny) nebo preplatek (zaporny) po vyporadani rocniho pojistneho
se zalohami zaplacenymi za rok. Cl. II bod 5 veta druha zakona c. 90/2026 Sb.: do uhrnu zaloh se
nezahrne castka vracena na zadost podle bodu 2. -/
def settlement (premium advancesPaid refunded : Int) : Int := premium - (advancesPaid - refunded)

/-! ## Pausalni rezim -/

/-- § 14 odst. 3 pism. a): mesicni vymerovaci zaklad prvniho pasma je nejnizsi mesicni vymerovaci
zaklad pri hlavni cinnosti zvyseny o 15 %. -/
def firstBandIncreasePct : Nat := 15
/-- § 14 odst. 3 pism. b): mesicni vymerovaci zaklad druheho pasma. -/
def secondBandMonthlyBase2023 : Int := 25500
/-- § 14 odst. 3: od roku 2024. -/
def secondBandMonthlyBaseLater : Int := 28050
/-- § 14 odst. 3: pouze pri volbe prislusneho pasma od roku 2023. -/
def secondBandMonthlyBase (y : WageYear) : Int :=
  if y == .y2023 then secondBandMonthlyBase2023 else secondBandMonthlyBaseLater
/-- § 14 odst. 3 pism. c): mesicni vymerovaci zaklad tretiho pasma. -/
def thirdBandMonthlyBase2023 : Int := 39000
/-- § 14 odst. 3: od roku 2024. -/
def thirdBandMonthlyBaseLater : Int := 42900
/-- § 14 odst. 3: pouze pri volbe prislusneho pasma od roku 2023. -/
def thirdBandMonthlyBase (y : WageYear) : Int :=
  if y == .y2023 then thirdBandMonthlyBase2023 else thirdBandMonthlyBaseLater

/-- § 14 odst. 3 pism. a) a odst. 13: mesicni vymerovaci zaklad prvniho pasma z daneho nejnizsiho
mesicniho vymerovaciho zakladu podle § 14 odst. 5 vety prvni, zaokrouhleny na cele Kc nahoru. -/
def firstBandMonthlyBase (minimum : Int) : Int := (minimum + percent firstBandIncreasePct minimum).ceil

/-- § 14 odst. 3: mesicni vymerovaci zaklad poplatnika v pausalnim rezimu. Cl. II body 4 a 5
zakona c. 90/2026 Sb.: zalohy od 1. 1. 2026 i vymerovaci zaklad za rok 2026 vychazeji ze zneni
od 1. 7. 2026, prvni pasmo tedy z nejnizsiho zakladu 35 % prumerne mzdy. -/
def flatMonthlyBase (p : Params) : Band → Int
  | .first => firstBandMonthlyBase (monthlyMinimumBase p .main)
  | .second => secondBandMonthlyBase p.wageYear
  | .third => thirdBandMonthlyBase p.wageYear

/-- § 14 odst. 1 a 3: mesicni zaloha poplatnika v pausalnim rezimu pro zvolene pasmo. -/
def flatAdvance (p : Params) (b : Band) : Int := advanceFor (flatMonthlyBase p b)

/-- § 5b odst. 3: vymerovaci zaklad OSVC, jejiz dan z prijmu je rovna pausalni dani. Je to soucin
mesicniho vymerovaciho zakladu pasma, podle ktereho je urcena pausalni dan, a poctu mesicu
v pausalnim rezimu. -/
def flatPremiumBase (p : Params) (b : Band) (months : Nat) : Int := (min months 12 : Nat) * flatMonthlyBase p b

/-- § 7 odst. 1 pism. e) bod 1 a odst. 3: pojistne OSVC, jejiz dan z prijmu je rovna pausalni dani.
Podle § 10 odst. 7 zakona c. 155/1995 Sb. je po dobu pausalniho rezimu ucastna pojisteni bez ohledu
na druh cinnosti. -/
-- MODEL: [flat-pension.discount] bez slevy pro OSVC se starobnim duchodem (§ 14bb).
def flatPremium (p : Params) (b : Band) (months : Nat) : Int :=
  (percent ratePct (flatPremiumBase p b months)).ceil

/-- Cl. II bod 4 zakona c. 90/2026 Sb.: zaloha prvniho pasma podle zneni do 30. 6. 2026 prevysovala
zalohu podle noveho zneni, ktere pro poplatniky v pausalnim rezimu plati od 1. 1. 2026, o tento
rozdil. -/
def flatAdvanceOverpaid (p : Params) : Int :=
  let minimum := if p.is .tax2026 then mainMinimumBaseBeforeAmendment p else monthlyMinimumBase p .main
  advanceFor (firstBandMonthlyBase minimum) - flatAdvance p .first

/-- Pri zmene druhu cinnosti se prijem pro ucast (§ 10 odst. 2) a danove zaklady pro pojistne
(§ 5b odst. 1 a 2) mohou delit v jinem pomeru. -/
structure MixedResult where
  secondaryIncome : Rat
  secondaryInsured : Bool
  mainTaxBase : Rat
  secondaryTaxBase : Rat
  deriving Repr, DecidableEq

/-- § 14bb odst. 1: sleva za cele mesice naroku starobniho duchodce. -/
def retirementDiscountPct : Rat := 6.5

/-- § 14bb odst. 1: pomerna cast z konecneho zakladu podle mesicu vykonu cinnosti. -/
def retirementBase (base : Rat) (worked eligible : Nat) : Rat :=
  if worked = 0 then 0 else base * (min worked eligible : Nat) / (worked : Nat)

/-- § 14bb odst. 1: sleva se zaokrouhluje na cele Kc nahoru. -/
def retirementDiscount (base : Rat) (worked eligible : Nat) : Int :=
  (percent retirementDiscountPct (retirementBase base worked eligible)).ceil

attribute [law_rule] retirementDiscountPct retirementBase retirementDiscount

theorem retirement_example :
    retirementBase 198000 12 9 = 148500 ∧ retirementDiscount 198000 12 9 = 9653 ∧
    retirementDiscount 198000 12 0 = 0 := by decide +kernel

def ActivityYear.worked : ActivityYear → Nat
  | .single _ m => m.worked
  | .mixed a b => a.worked + b.worked

/-- Mezivysledky pro vypis: rozhodna castka (jen u vedlejsi cinnosti), ucast na pojisteni,
podil danoveho zakladu, minimalni a vysledny vymerovaci zaklad a pojistne. -/
structure Result where
  decisiveAmount : Option Int
  participates : Bool
  assessmentBase : Rat
  minimumBase : Int
  premiumBase : Rat
  premium : Int
  mixed : Option MixedResult := none
  retirementBasis : Rat := 0
  discount : Int := 0
  relief : Int := 0
  deriving Repr, DecidableEq

-- MODEL: [pension-counts.participation] pokud se zada jen pocet mesicu pro minimum, pouzije se i pro rozhodnou castku.
def compute (p : Params) (a : Activity) (months : Nat) (t : Taxpayer)
    (decisiveMonths : Nat := months) (reduced : Bool := false) : Result :=
  { decisiveAmount := match a with
      | .main => none
      | .secondary => some (decisiveAmount p decisiveMonths)
    participates := participates p a decisiveMonths (partial7 t)
    assessmentBase := assessmentBase p (partial7 t)
    minimumBase := minimumBase p a months reduced
    premiumBase := premiumBase p a months (partial7 t) decisiveMonths reduced
    premium := premium p a months t decisiveMonths reduced }

/-- § 10 odst. 2 zakona c. 155/1995 Sb. a § 5b odst. 1 a odst. 2 pism. c) zakona
c. 589/1992 Sb.: rozdeleni rocniho zakladu v pomeru zapoctenych mesicu hlavni a vedlejsi cinnosti. -/
-- MODEL: [mixed.zero] bez zapocteneho mesice lze rozdelit jen nulovy zaklad. Nenulovy nema urceny pomer.
def splitTaxBase (taxBase : Rat) (main secondary : Nat) : Option (Rat × Rat) :=
  if main + secondary = 0 then
    if taxBase = 0 then some (0, 0) else none
  else
    let monthly := taxBase / (main + secondary : Nat)
    some (monthly * main, monthly * secondary)

/-- § 5b odst. 1 a odst. 2 pism. c): minimum za hlavni mesice a pri ucasti take vyssi
z minima za vedlejsi mesice a pomerne casti vymerovaciho zakladu z vedlejsi cinnosti. -/
def mixedMinimumBase (p : Params) (main secondary : Nat) (secondaryInsured : Bool)
    (secondaryAssessment : Int) (reduced : Bool := false) : Int :=
  minimumBase p .main main reduced +
    if secondaryInsured then max (minimumBase p .secondary secondary) secondaryAssessment else 0

/-- § 10 odst. 1 az 3 zakona c. 155/1995 Sb. a § 5b odst. 1 a 2, § 5d, § 7 a § 15a odst. 5
zakona c. 589/1992 Sb.: ucast za obe casti roku, spolecny vymerovaci zaklad a rocni pojistne. -/
-- MODEL: [mixed.rounding] podle pokynu CSSZ k radkum 25 az 27 zaokrouhlujeme podil zakladu za kazdy druh cinnosti
-- zvlast. Pro vedlejsi cinnost bez ucasti se do zakladu ani do minima jeji cast nezahrne.
def computeMixed (p : Params) (main secondary : ActivityMonths) (taxBase : Rat)
    (reduced : Bool := false) : Option Result := do
  guard (main.worked > 0 && secondary.worked > 0 && main.worked + secondary.worked ≤ 12 &&
    main.coversCounts && secondary.coversCounts)
  let (_, income) ← splitTaxBase taxBase main.forParticipation secondary.forParticipation
  let insured := participates p .secondary secondary.forParticipation income
  let (mainBase, secondaryBase) ← splitTaxBase taxBase main.forBase secondary.forBase
  let mainAssessment := assessmentBase p mainBase
  let secondaryAssessment := if insured then assessmentBase p secondaryBase else 0
  let minimum := mixedMinimumBase p main.forBase secondary.forBase insured secondaryAssessment.ceil reduced
  let base := min (max (mainAssessment.ceil + secondaryAssessment.ceil) minimum) (maximumBase p)
  return {
    decisiveAmount := some (decisiveAmount p secondary.forParticipation), participates := true
    assessmentBase := mainAssessment + secondaryAssessment, minimumBase := minimum, premiumBase := base
    premium := (percent ratePct base).ceil, mixed := some ⟨income, insured, mainBase, secondaryBase⟩ }

/-- Dobrovolne volby OSVC: prihlaska k ucasti pri vedlejsi cinnosti (§ 10 odst. 4 zakona c. 155/1995 Sb.)
a vymerovaci zaklad urceny nad zakonne minimum (§ 5b odst. 1 zakona c. 589/1992 Sb.). -/
structure Choices where
  enrolled : Bool := false
  chosenBase : Option Int := none
  deriving Repr, BEq

/-- § 10 odst. 4 zakona c. 155/1995 Sb. a § 5b odst. 1 a 2 a § 15a odst. 5 zakona c. 589/1992 Sb.:
prihlaska zalozi ucast i pod rozhodnou castkou a urceny zaklad nahradi povinny. Urceny zaklad musi
dosahnout povinneho zakladu, nesmi prekrocit rocni maximum a vyzaduje ucast. -/
-- MODEL: [pension-choices.scope] volby prebirame ze vstupu jen pro rok s jedinym druhem cinnosti. Lhutu prihlasky,
-- dopad na vysi duchodu a nemocenske pojisteni OSVC neposuzujeme.
def Result.withChoices (r : Result) (p : Params) (c : Choices) : Option Result := do
  let insured := r.participates || c.enrolled
  let required : Rat :=
    if insured then min (max (r.assessmentBase.ceil : Rat) r.minimumBase) (maximumBase p) else 0
  let base ← match c.chosenBase with
    | some chosen =>
      if insured ∧ required ≤ chosen ∧ chosen ≤ maximumBase p then some (chosen : Rat) else none
    | none => some required
  return { r with participates := insured, premiumBase := base, premium := (percent ratePct base).ceil }

/-- § 15a odst. 5 a 6: po odecteni potvrzenych zakladu ze zamestnani zbude pro OSVC
nejvyse rozdil do rocniho maxima. -/
def Result.withEmploymentBase (r : Result) (p : Params) (employeeBase : Nat) : Result :=
  let base := min r.premiumBase (pos (maximumBase p - employeeBase) : Rat)
  { r with premiumBase := base, premium := (percent ratePct base).ceil }

/-- Vypocet z dilciho zakladu § 7 pro jeden nebo oba druhy cinnosti za rok. -/
def computeYear (p : Params) (year : ActivityYear) (t : Taxpayer)
    (history : Option StartHistory := none) (employeeBase : Nat := 0) (eligibleMonths : Nat := 0)
    (choices : Option Choices := none) : Option Result := do
  let reduced := history.any (·.reducedMinimum p)
  let r ← match year, choices with
    | .single a m, none => some (compute p a m.forBase t m.forParticipation reduced)
    | .single a m, some c => (compute p a m.forBase t m.forParticipation reduced).withChoices p c
    | .mixed main secondary, none => computeMixed p main secondary (partial7 t) reduced
    | .mixed .., some _ => none
  let capped := if employeeBase = 0 then r else r.withEmploymentBase p employeeBase
  if eligibleMonths = 0 then return capped
  guard (p.period.year ≥ 2025 && eligibleMonths ≤ year.worked)
  let discount := retirementDiscount capped.premiumBase year.worked eligibleMonths
  return { capped with retirementBasis := retirementBase capped.premiumBase year.worked eligibleMonths,
                       discount, premium := capped.premium - discount }

-- `Activity` je udaj ze vstupu, `Result` a `compute` jen skladaji vysledky, proto bez `law_rule`.
attribute [law_rule]
  ratePct baseSharePct mainMinimumPct secondaryMinimumPct maximumMultiple decisiveMultiple
  decisiveParts annualDecisiveAmount decisiveTwelfth decisiveAmount participates
  monthlyMinimumBase minimumBase maximumBase assessmentBase premiumBase premiumFor premium
  mainMinimumPctBeforeAmendment mainMinimumBaseBeforeAmendment advanceMinimumBase advanceFor minimumAdvance
  refundOnRequest settlement firstBandIncreasePct secondBandMonthlyBase thirdBandMonthlyBase
  secondBandMonthlyBase2023 secondBandMonthlyBaseLater thirdBandMonthlyBase2023 thirdBandMonthlyBaseLater
  firstBandMonthlyBase flatMonthlyBase flatAdvance flatPremiumBase flatPremium flatAdvanceOverpaid
  splitTaxBase mixedMinimumBase computeMixed starterMinimumPct StartHistory.reducedMinimum StartHistory.advanceExempt
  Result.withEmploymentBase Choices Result.withChoices

end CzLaw.SocialniPojistne.Osvc
