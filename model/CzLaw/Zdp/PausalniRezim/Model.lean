import CzLaw.Zdp.Dpfo.Advances
import CzLaw.ZdravotniPojistne.Osvc.Model
import CzLaw.SocialniPojistne.Osvc.Model

/-!
# CzLaw.Zdp.PausalniRezim.Model — pausalni dan a pausalni zalohy

Poplatnik v pausalnim rezimu plati kazdy mesic pausalni zalohu. Ta zahrnuje zalohu na dan a zalohy
na duchodove a zdravotni pojisteni (§ 38lk ZDP). Je-li jeho dan rovna pausalni dani (§ 7a), nepodava
danove priznani ani prehledy pro pojistne. Dan cini pocet mesicu v pausalnim rezimu krat zaloha na
dan pasma. Pojistne se urci z vymerovacich zakladu pasma a pocita ho model pojistneho. Tento model
pocita:

1. rozhodne prijmy kazdeho pasma podle skladby prijmu ze samostatne cinnosti (§ 2a odst. 5),
2. pasma, jejichz rozhodne prijmy poplatnik nepresahl (§ 2a odst. 1 pism. b) a § 7a odst. 1),
3. zda je dan rovna pausalni dani a ktere pasmo urcuje jeji vysi (§ 7a odst. 1 a 6),
4. pausalni dan, obe pausalni pojistna a jejich soucet za rok,
5. mesicni pausalni zalohu zvoleneho pasma a uhrn zaloh za rok (§ 38lk).

Co model zamerne vynechava, je oznaceno `-- MODEL:` a shrnuto v `doc/hranice-modelu.md`.
-/

namespace CzLaw.Zdp.PausalniRezim

open CzLaw.Zdp.Dpfo (Params Taxpayer SelfEmployed CashFlow otherTaxableIncome)

/-! ## Castky ze zakona -/

/-- § 2a odst. 5 pism. a) bod 1: rozhodne prijmy prvniho pasma bez ohledu na druh samostatne
cinnosti. -/
def firstBandLimit : Int := 1000000
/-- § 2a odst. 5 pism. a) bod 2: rozhodne prijmy prvniho pasma, tvori-li aspon 75 % prijmu prijmy
s vydaji 80 % nebo 60 %. -/
def firstBandFlatRateLimit : Int := 1500000
/-- § 2a odst. 5 pism. a) bod 3: rozhodne prijmy prvniho pasma, tvori-li aspon 75 % prijmu prijmy
s vydaji 80 %. -/
def firstBandCraftLimit : Int := 2000000
/-- § 2a odst. 5 pism. b) bod 1: rozhodne prijmy druheho pasma bez ohledu na druh samostatne
cinnosti. -/
def secondBandLimit : Int := 1500000
/-- § 2a odst. 5 pism. b) bod 2: rozhodne prijmy druheho pasma, tvori-li aspon 75 % prijmu prijmy
s vydaji 80 % nebo 60 %. -/
def secondBandFlatRateLimit : Int := 2000000
/-- § 2a odst. 5 pism. c): rozhodne prijmy tretiho pasma. -/
def thirdBandLimit : Int := 2000000
/-- § 2a odst. 5: podil prijmu s danou vyse vydaju, od ktereho plati vyssi rozhodne prijmy. -/
def qualifyingSharePct : Nat := 75
/-- § 7a odst. 1 pism. b) bod 4: nejvyssi celkova vyse prijmu z kapitaloveho majetku, z najmu
a ostatnich prijmu vedle rozhodnych prijmu. -/
def otherIncomeLimit : Int := 50000

/-- § 7a odst. 1 pism. a) bod 5 v letech 2021 a 2022. -/
def earlierOtherLimit : Int := 15000

def minorLimit (p : Params) : Int := if p.period.year < 2023 then earlierOtherLimit else otherIncomeLimit

/-- § 38lk odst. 7 pism. a): mesicni zaloha na dan v prvnim pasmu. -/
def firstBandTaxAdvance : Int := 100
/-- § 38lk odst. 7 pism. b): mesicni zaloha na dan ve druhem pasmu. -/
def secondBandTaxAdvance : Int := 4963
/-- § 38lk odst. 7 pism. c): mesicni zaloha na dan ve tretim pasmu. -/
def thirdBandTaxAdvance : Int := 9320

/-- § 38lk odst. 7: zaloha poplatnika v pausalnim rezimu na dan z prijmu. -/
def taxAdvance : Band → Int
  | .first => firstBandTaxAdvance
  | .second => secondBandTaxAdvance
  | .third => thirdBandTaxAdvance

/-! ## Rozhodne prijmy a pasma -/

/-- § 2a odst. 7 pism. b): pro pasma se k samostatne cinnosti pricte urok z podnikatelskeho uctu.
Urok nezvysuje prijmy, k nimz lze uplatnit vydaje ve vysi 60 % nebo 80 %. -/
def activityForBands (t : Taxpayer) : SelfEmployed :=
  { t.selfEmployed with other := t.selfEmployed.other + t.capital.businessInterest }

/-- § 2a odst. 5: aspon 75 % prijmu ze samostatne cinnosti tvori dana cast prijmu. -/
def mostly (s : SelfEmployed) (part : Rat) : Bool :=
  decide (percent qualifyingSharePct s.income ≤ part)

/-- § 2a odst. 5: rozhodne prijmy pasma, tedy hranice prijmu ze samostatne cinnosti. Vyssi hranice
plati, tvori-li aspon 75 % prijmu prijmy s vydaji 80 % (§ 7 odst. 7 pism. a), pripadne s vydaji
80 % nebo 60 % (pism. a) a b). -/
-- MODEL: [flat.single] do roku 2022 je jedina pausalni dan oznacena cislem 1.
-- MODEL: [flat.income] prijmy ze samostatne cinnosti jsou zdanitelne prijmy § 7 ze vstupu, bez prijmu osvobozenych
-- a srazkove zdanenych (§ 2a odst. 6), doplnene o urok podle § 2a odst. 7 pism. b). Patri mezi ne i uhrada faktur,
-- ktere zvysily zaklad uz za rok pred vstupem (doc/otazky.md, otazka 47).
def incomeLimit (s : SelfEmployed) (b : Band) (p : Params := Dpfo.p2026) : Int :=
  if p.period.year < 2023 then firstBandLimit else match b with
  | .first =>
    if mostly s s.craft then firstBandCraftLimit
    else if mostly s (s.craft + s.trade) then firstBandFlatRateLimit
    else firstBandLimit
  | .second => if mostly s (s.craft + s.trade) then secondBandFlatRateLimit else secondBandLimit
  | .third => thirdBandLimit

/-- § 2a odst. 1 pism. b), odst. 4 a § 7a odst. 1 pism. a) bod 1: poplatnik nepresahl rozhodne
prijmy pasma. -/
def withinBand (s : SelfEmployed) (b : Band) (p : Params := Dpfo.p2026) : Bool :=
  if p.period.year < 2021 || (p.period.year < 2023 && b != .first) then false else decide (s.income ≤ incomeLimit s b p)

/-- Pasma, jejichz rozhodne prijmy poplatnik nepresahl. Pro prijmy predchoziho roku jsou to pasma,
ktera muze zvolit pri vstupu do pausalniho rezimu nebo pri zmene pasma (§ 2a odst. 1 pism. b)
a odst. 4). Pro prijmy beziciho roku pasma, podle kterych muze byt jeho dan rovna pausalni dani. -/
def admissibleBands (s : SelfEmployed) (p : Params := Dpfo.p2026) : List Band := Band.all.filter (withinBand s · p)

/-! ## Pausalni dan -/

/-- § 7a odst. 1 pism. b): vedle rozhodnych prijmu ma poplatnik jen prijmy osvobozene, prijmy, ktere
nejsou predmetem dane, prijmy zdanene srazkou a zdanitelne prijmy § 8 az 10 do 50 000 Kc. -/
-- MODEL: [flat.employment] prijmy § 6 ve vstupu jsou prijmy zahrnovane do zakladu dane, ne prijmy zdanene srazkou
-- podle zvlastni sazby. Urok z podnikatelskeho uctu uz patri mezi rozhodne prijmy pasma.
def onlyMinorOtherIncome (t : Taxpayer) (p : Params := Dpfo.p2026) : Bool :=
  decide (pos t.employment = 0 ∧ otherTaxableIncome t p - t.capital.businessInterest ≤ minorLimit p)

/-- § 7a odst. 1 pism. a) a odst. 6: volba pasma po samotnem prijmovem testu. -/
def incomeBand (t : Taxpayer) (chosen : Band) (notified : Option Band) (p : Params := Dpfo.p2026) : Option Band :=
  (notified.toList ++ [chosen]).find? (withinBand (activityForBands t) · p)

inductive FailedCondition where
  | bandIncome | employment | otherIncome
  deriving Repr, DecidableEq

/-- § 7a odst. 1 pism. a) a b): vsechny rozhodnutelne duvody, bez predcasneho ukonceni testu. -/
def failedConditions (t : Taxpayer) (chosen : Band) (notified : Option Band) (p : Params := Dpfo.p2026) : List FailedCondition :=
  (if (incomeBand t chosen notified p).isNone then [.bandIncome] else []) ++
  (if 0 < pos t.employment then [.employment] else []) ++
  (if minorLimit p < otherTaxableIncome t p - t.capital.businessInterest then [.otherIncome] else [])

/-- § 7a odst. 1 a 6: pasmo urcujici pausalni dan. Prednost ma pasmo z oznameni o jine vysi dane,
pokud jeho limit poplatnik splnuje. Jinak se posoudi zvolene pasmo. -/
-- MODEL: [flat.entry] poplatnik byl v pausalnim rezimu ke konci roku a splnil podminky vstupu (§ 2a odst. 1
-- pism. a, c a d). Neni platcem DPH ani spolecnikem (§ 7a odst. 1 pism. c a d) a nevylucuje dvoji
-- zdaneni (§ 7a odst. 5).
-- MODEL: [flat.notice] vstupem je pasmo z vcasne podaneho oznameni (§ 38ldb odst. 1 az 3). Bez takoveho
-- oznameni lze pouzit jen zvolene pasmo. Lhutu uvadi kalendar, skutecne podani neoveruje.
def flatTaxBand (t : Taxpayer) (chosen : Band) (notified : Option Band := none) (p : Params := Dpfo.p2026) : Option Band :=
  if onlyMinorOtherIncome t p then incomeBand t chosen notified p else none

/-- § 7a odst. 6: pausalni dan je soucin poctu mesicu v pausalnim rezimu a zalohy na dan pasma. -/
def flatTax (b : Band) (months : Nat) : Int := (min months 12 : Nat) * taxAdvance b

/-- § 2b odst. 1 a 2: mez rozhodnych prijmu predchoziho roku pro prirazku. -/
def surchargeIncomeLimit : Int := 1000000

/-- § 38lk odst. 8 ve zneni od ledna 2027: mesicni prirazka EET OFF. -/
def surchargeAmount : Int := 1400

/-- § 7a odst. 7, § 16ab odst. 4 a § 38lk odst. 7 pism. a): prirazka za kalendarni mesice prihlaseni.
Pausalni dan zvysi i tehdy, kdyz ji po oznameni urcuje jine nez prvni pasmo. -/
-- MODEL: [flat-surcharge.registration] prihlaseni k prirazce po vsechny mesice rezimu prebira model ze vstupu, podminky § 2b neoveruje.
def surchargeTotal (months : Nat) : Int := (min months 12 : Nat) * surchargeAmount

/-- § 16ab odst. 4 az 6: dan se zvysi o prirazku, danovy bonus se o ni nejdriv snizi. § 38b se posoudi az u zvysene
dane. `r` je rocni vypocet pro tehoz poplatnika a stejny samostatny zaklad. -/
def withSurcharge (p : Params) (t : Taxpayer) (separateIncome : Option Int) (r : Dpfo.Result) (surcharge : Int) : Dpfo.Result :=
  let rest := max (surcharge - r.annualBonus) 0
  let bonus := max (r.annualBonus - surcharge) 0
  let due := Dpfo.dueTax p t separateIncome (r.taxComputed + rest)
  { r with annualBonus := bonus, taxComputed := r.taxComputed + rest, taxDue := due, annualNet := due - bonus }

/-- § 38a odst. 1 a § 16ab odst. 4 az 6: po nesplneni § 7a se prirazka uplatni i pri vypoctu zaloh. -/
-- MODEL: [surcharged-advances.liability] § 38a prirazku nevylucuje. Po vylouceni § 10 a samostatneho zakladu
-- nejdriv snizi bonus a jen zbytkem zvysi posledni znamou dan. Formular za rok 2027 zatim neni overeny.
def liabilityWithSurcharge (p : Params) (t : Taxpayer) (surcharge : Int) : Int :=
  (withSurcharge p t none (Dpfo.taxForAdvances p t) surcharge).taxComputed

/-- § 38la odst. 3 a § 38lj odst. 1: dan rovna pausalni dani a pausalni pojistne na duchodove
a zdravotni pojisteni za rok. Vsechna tri se povazuji za vymerena uplynutim lhuty pro podani
danoveho priznani. -/
-- MODEL: [flat-tax.rounding] pojistne v kazdem systemu zaokrouhlujeme jednou z rocniho zakladu pasma.
-- Pri stejnem pasmu a radne uhrazenych zalohach FS uvadi nulove vyporadani (doc/otazky.md, otazka 10).
def annualAmount (p : Params) (b : Band) (months : Nat) : Int :=
  flatTax b months + SocialniPojistne.Osvc.flatPremium p b months +
    ZdravotniPojistne.Osvc.flatPremium p b months

/-! ## Pausalni zalohy -/

/-- § 38lk odst. 2: pausalni zaloha zahrnuje zalohu na dan a zalohy na duchodove a zdravotni
pojisteni. Zalohy plati poplatnik pro zvolene pasmo. -/
def flatAdvance (p : Params) (b : Band) : Int :=
  taxAdvance b + SocialniPojistne.Osvc.flatAdvance p b + ZdravotniPojistne.Osvc.flatAdvance p b

/-- § 38lk odst. 1 a 4: uhrn pausalnich zaloh za kalendarni mesice v pausalnim rezimu. -/
-- MODEL: [flat.advance] zaloha za mesic zahajeni cinnosti je splatna az v nasledujicim mesici (§ 38lk odst. 5),
-- model ji priradi mesici, za ktery se plati.
def advancesTotal (p : Params) (b : Band) (months : Nat) : Int := (min months 12 : Nat) * flatAdvance p b

/-- Rozdil rocni castky a uhrnu zaloh. Podle § 38ll odst. 1 se dan, pausalni pojistna i zalohy
eviduji na spolecnem osobnim danovem uctu. -/
-- MODEL: [flat-tax.settlement] compute dosazuje predepsane zalohy. Platby, stav uctu ani vraceni preplatku (§ 38lm) nezjistuje.
def settlement (amount advances : Int) : Int := amount - advances

/-! ## Priznani a prehledy, pokud dan neni rovna pausalni dani -/

/-- § 38lk odst. 2 a § 38lm odst. 2: skutecne zaplacena danova cast a castky pripsane obema
pojistovnam za dany rok. Dalsi zalohy jsou uz po odecteni drive vracenych castek. -/
structure PaidAdvances where
  flatTax : Int
  flatPension : Int
  flatHealth : Int
  withheldTax : Int := 0
  otherTax : Int := 0
  paidBonuses : Int := 0
  otherPension : Int := 0
  otherHealth : Int := 0
  refundedTax : Int := 0
  deriving Repr

/-- Doplatek (kladny) nebo preplatek (zaporny) u kazdeho prijemce. -/
structure Balances where
  tax : Int
  pension : Int
  health : Int
  deriving Repr

/-- § 38a odst. 1 a § 35c odst. 12 ZDP, § 13a odst. 10 zakona c. 589/1992 Sb. a § 8 odst. 7
zakona c. 592/1992 Sb.: pripsane castky a jiz vyplacene bonusy se vyporadaji s rocni povinnosti. -/
def PaidAdvances.balances (a : PaidAdvances) (netTax pension health : Int) : Balances :=
  { tax := (Dpfo.TaxPayments.balance ⟨a.withheldTax, a.refundedTax, a.otherTax + a.flatTax, a.paidBonuses⟩ netTax),
    pension := pension - a.otherPension - a.flatPension, health := health - a.otherHealth - a.flatHealth }

structure OrdinaryReturn where
  tax : Dpfo.Result
  pension : SocialniPojistne.Osvc.Result
  health : ZdravotniPojistne.Osvc.Result
  balances : Option Balances
  deriving Repr

/-- § 38g odst. 7 ZDP: bezne priznani a oba prehledy po nesplneni § 7a.
§ 3a odst. 7 zakona c. 592/1992 Sb. vylucuje kraceni minima.
Zdravotni minimum je celorocni i pri ucasti v rezimu jen po cast roku. -/
-- MODEL: [failed-flat.secondary] podle pokynu CSSZ pro vyporadani prehledu se priznana vedlejsi cinnost posoudi podle
-- § 10 odst. 2 a 3 zakona c. 155/1995 Sb. Dobrovolnou ucast model nepocita.
def settleAfterFlat (p : Params) (t : Taxpayer) (pension : SocialniPojistne.Osvc.Result)
    (paid : Option PaidAdvances := none) (separateIncome : Option Int := none) (surcharge : Int := 0) : OrdinaryReturn :=
  let own := { t with withheld := t.withheld || paid.any (fun a => a.withheldTax > 0) }
  let tax := withSurcharge p own separateIncome (Dpfo.compute p own separateIncome) surcharge
  let health := ZdravotniPojistne.Osvc.compute p ZdravotniPojistne.Osvc.minimumMultiple t
  { tax, pension, health, balances := paid.map (·.balances tax.annualNet pension.premium health.premium) }

/-- § 38g odst. 7 ZDP: bezne priznani po nesplneni § 7a pri jedinem druhu cinnosti. -/
def ordinaryAfterFlat (p : Params) (t : Taxpayer) (activity : SocialniPojistne.Osvc.Activity)
    (minimumMonths decisiveMonths : Nat) (paid : Option PaidAdvances := none) : OrdinaryReturn :=
  settleAfterFlat p t (SocialniPojistne.Osvc.compute p activity minimumMonths t decisiveMonths) paid

/-! ## Vysledek -/

/-- Dan rovna pausalni dani a pausalni pojistna za rok. -/
structure Amounts where
  /-- Pasmo, podle ktereho se urcuje pausalni dan. -/
  band : Band
  tax : Int
  pension : Int
  health : Int
  /-- Soucet dane a obou pojistnych. -/
  total : Int
  deriving Repr, DecidableEq

/-- Mezivysledky pausalniho rezimu: rozhodne prijmy, pripustna pasma, zalohy zvoleneho pasma a, je-li
dan rovna pausalni dani, rocni castky a vyporadani se zalohami. -/
structure Result where
  income : Rat
  admissible : List Band
  considered : List Band
  failures : List FailedCondition
  /-- § 7a odst. 1 pism. b): vedle rozhodnych prijmu jen drobne ostatni prijmy. -/
  onlyMinorOtherIncome : Bool
  monthlyAdvance : Int
  advances : Int
  amounts : Option Amounts
  /-- Rocni castka modelu po odecteni predepsanych zaloh zvoleneho pasma. -/
  settlement : Option Int
  deriving Repr, DecidableEq

def compute (p : Params) (chosen : Band) (months : Nat) (t : Taxpayer) (notified : Option Band := none)
    (surcharge : Bool := false) : Result :=
  let extra := if surcharge then surchargeTotal months else 0
  let advances := advancesTotal p chosen months + extra
  let amounts := (flatTaxBand t chosen notified p).map fun b =>
    { band := b, tax := flatTax b months + extra, pension := SocialniPojistne.Osvc.flatPremium p b months,
      health := ZdravotniPojistne.Osvc.flatPremium p b months, total := annualAmount p b months + extra }
  { income := (activityForBands t).income, admissible := admissibleBands (activityForBands t) p,
    considered := (notified.toList ++ [chosen]).eraseDups, failures := failedConditions t chosen notified p,
    onlyMinorOtherIncome := onlyMinorOtherIncome t p,
    monthlyAdvance := flatAdvance p chosen + (if surcharge then surchargeAmount else 0), advances,
    amounts, settlement := amounts.map fun a => settlement a.total advances }

/-- Vydaj poplatnika pri radne uhrade vsech zaloh a dani odpovidajici zvolenemu pasmu.
-- MODEL: [flat-paid.balance] podle pokynu FS pro tento pripad neni treba na konci roku doplacet a nevznika preplatek.
Jde o scenar plne uhrady, stav osobniho uctu neni vstupem. -/
def Result.costIfPaidInFull (r : Result) (chosen : Band) : Option Int := do
  let a ← r.amounts
  guard (a.band = chosen)
  return r.advances

/-- Konstrukce modelu: penezni tok po dani rovne pausalni dani. -/
-- MODEL: [flat-flow.year] dan a pojistne priradime roku, za ktery se plati. Zalohy a preplatek nepocitame
-- a `flow.payments` je nesmi obsahovat.
def cashAfterTax (flow : CashFlow) (a : Amounts) : Int := flow.receipts - flow.payments - a.tax

/-- Konstrukce modelu: penezni tok po dani rovne pausalni dani a po pausalnich pojistnych. -/
def cash (flow : CashFlow) (a : Amounts) : Int := cashAfterTax flow a - a.pension - a.health

-- `Band`, `Amounts`, `Result`, `compute`, `cashAfterTax` a `cash` jen nesou udaje a skladaji
-- vysledky, proto bez `law_rule`.
attribute [law_rule]
  firstBandLimit firstBandFlatRateLimit firstBandCraftLimit secondBandLimit secondBandFlatRateLimit
  thirdBandLimit qualifyingSharePct otherIncomeLimit earlierOtherLimit firstBandTaxAdvance secondBandTaxAdvance
  thirdBandTaxAdvance taxAdvance activityForBands mostly incomeLimit withinBand
  admissibleBands onlyMinorOtherIncome incomeBand failedConditions flatTaxBand flatTax annualAmount flatAdvance advancesTotal
  surchargeIncomeLimit surchargeAmount surchargeTotal withSurcharge liabilityWithSurcharge
  settlement PaidAdvances.balances settleAfterFlat ordinaryAfterFlat

end CzLaw.Zdp.PausalniRezim
